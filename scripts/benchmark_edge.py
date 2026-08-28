"""Edge deployability proof: per-sample latency + ONNX export & parity.

    uv run scripts/benchmark_edge.py

Times the twin's real per-sample cost on a single CPU thread, exports the
observer recurrence (the stateful hot path) to ONNX, checks bit-parity against
the NumPy reference, and reports model size + real-time factor. The nonlinear
steady-state physics is a cheap precompute driven by the mission inputs, so the
recurrence is the only thing that must run every sample.

Writes ui/public/latency.json + reports/figures/latency.png.
"""

from __future__ import annotations

import json
import pathlib
import sys
import time

import numpy as np
import torch

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from aerodelta.mission import cruise_climb_18000ft  # noqa: E402
from aerodelta.plant import EngineParams, simulate  # noqa: E402
from aerodelta.twin import CHANNELS, DualPathTwin, TwinConfig, measured_channels  # noqa: E402


class TwinKalman(torch.nn.Module):
    """The twin's per-sample observer recurrence — the only stateful hot path."""

    def __init__(self, a, q, r):
        super().__init__()
        self.register_buffer("a", torch.tensor(a, dtype=torch.float32))
        self.register_buffer("q", torch.tensor(q, dtype=torch.float32))
        self.register_buffer("r", torch.tensor(r, dtype=torch.float32))

    def forward(self, x_mir, x_hat, P, ss, y):
        a = self.a
        x_mir_n = a * x_mir + (1 - a) * ss           # open-loop healthy mirror
        resid = y - x_mir_n
        x_pred = a * x_hat + (1 - a) * ss            # observer predict
        P_pred = a * a * P + self.q
        innov = y - x_pred
        S = P_pred + self.r
        K = P_pred / S                               # noise-sized Kalman gain
        x_hat_n = x_pred + K * innov
        P_n = (1.0 - K) * P_pred
        z = innov / torch.sqrt(S)                    # whitened innovation
        return x_mir_n, x_hat_n, P_n, resid, z


def numpy_step(a, q, r, x_mir, x_hat, P, ss, y):
    x_mir_n = a * x_mir + (1 - a) * ss
    resid = y - x_mir_n
    x_pred = a * x_hat + (1 - a) * ss
    P_pred = a * a * P + q
    innov = y - x_pred
    S = P_pred + r
    K = P_pred / S
    x_hat_n = x_pred + K * innov
    P_n = (1.0 - K) * P_pred
    z = innov / np.sqrt(S)
    return x_mir_n, x_hat_n, P_n, resid, z


def main() -> int:
    torch.set_num_threads(1)
    p = EngineParams()
    cfg = TwinConfig()
    a = np.array([np.exp(-1.0 / p.tau[s]) for s in CHANNELS], dtype=np.float64)
    q = np.array([cfg.q[s] for s in CHANNELS], dtype=np.float64)
    r = np.array([cfg.r[s] for s in CHANNELS], dtype=np.float64)

    mission = cruise_climb_18000ft(duration_s=1800.0)
    sim = simulate(mission, p, fault="cooling_degradation", seed=7)
    tele = sim["telemetry"]
    dt = float(sim["dt"])
    n = len(sim["t"])

    def u_at(k):
        return {"throttle": mission["throttle"][k], "altitude": mission["altitude"][k],
                "airspeed": mission["airspeed"][k], "dT_amb": mission["dT_amb"][k], "dt": dt}

    # ---- headline: full twin.step() latency (physics + recurrence) ----
    print("timing full twin.step()…")
    twin = DualPathTwin(p)
    twin.step(u_at(0), measured_channels(tele, 0))  # init + warm
    times = np.empty(n)
    for k in range(n):
        u, y = u_at(k), measured_channels(tele, k)
        t0 = time.perf_counter_ns()
        twin.step(u, y)
        times[k] = time.perf_counter_ns() - t0
    step_us = times[1:] / 1e3
    full = {"median": round(float(np.median(step_us)), 3),
            "p99": round(float(np.percentile(step_us, 99)), 3),
            "mean": round(float(np.mean(step_us)), 3)}

    # ---- steady-state precompute (mirror physics) for the recurrence ----
    ss_arr = np.array([[twin._steady(u_at(k))[s] for s in CHANNELS] for k in range(n)])
    y_arr = np.stack([tele["T_egt"], tele["T_cht"], tele["T_oil"]], axis=1)

    # ---- ONNX export of the recurrence ----
    print("exporting ONNX…")
    model = TwinKalman(a.astype(np.float32), q.astype(np.float32), r.astype(np.float32)).eval()
    ex = tuple(torch.zeros(3, dtype=torch.float32) for _ in range(5))
    art = ROOT / "aerodelta" / "artifacts"
    art.mkdir(parents=True, exist_ok=True)
    onnx_path = art / "twin_core.onnx"
    torch.onnx.export(
        model, ex, str(onnx_path),
        input_names=["x_mir", "x_hat", "P", "ss", "y"],
        output_names=["x_mir_n", "x_hat_n", "P_n", "resid", "z"],
        opset_version=18,
    )
    size_kb = onnx_path.stat().st_size / 1024.0

    import onnxruntime as ort

    so = ort.SessionOptions()
    so.intra_op_num_threads = 1
    so.inter_op_num_threads = 1
    sess = ort.InferenceSession(str(onnx_path), sess_options=so, providers=["CPUExecutionProvider"])

    # ---- NumPy reference recurrence ----
    xm, xh, P = ss_arr[0].copy(), ss_arr[0].copy(), r.copy()
    z_np = np.empty((n, 3))
    for k in range(n):
        xm, xh, P, _, z = numpy_step(a, q, r, xm, xh, P, ss_arr[k], y_arr[k])
        z_np[k] = z

    # ---- ONNXRuntime recurrence + latency ----
    print("timing ONNXRuntime…")
    xm = ss_arr[0].astype(np.float32); xh = ss_arr[0].astype(np.float32); P = r.astype(np.float32)
    z_ort = np.empty((n, 3), np.float32)
    ort_times = np.empty(n)
    for k in range(n):
        inp = {"x_mir": xm, "x_hat": xh, "P": P,
               "ss": ss_arr[k].astype(np.float32), "y": y_arr[k].astype(np.float32)}
        t0 = time.perf_counter_ns()
        xm, xh, P, _, z = sess.run(None, inp)
        ort_times[k] = time.perf_counter_ns() - t0
        z_ort[k] = z
    ort_us = float(np.median(ort_times[1:] / 1e3))
    parity = float(np.max(np.abs(z_np - z_ort)))

    rate_hz = int(round(1.0 / dt))
    rt = round(dt * 1e6 / full["median"])       # real-time factor at the mission sample rate
    rt_100hz = round(1e4 / full["median"])       # headroom vs a 100 Hz CAN requirement
    counts, edges = np.histogram(np.clip(step_us, 0, np.percentile(step_us, 99.5)), bins=24)

    payload = {
        "samples": n - 1,
        "dt_s": dt,
        "sample_hz": rate_hz,
        "full_step_us": full,
        "realtime_factor": rt,
        "realtime_factor_100hz": rt_100hz,
        "onnx": {
            "size_kb": round(size_kb, 1),
            "parity_max_abs": float(f"{parity:.2e}"),
            "ort_us_median": round(ort_us, 2),
            "opset": 18,
            "provider": "CPUExecutionProvider",
        },
        "hist": {"edges": [round(float(x), 2) for x in edges],
                 "counts": [int(c) for c in counts]},
        "hardware": "single CPU thread · no GPU · no network",
        "note": "Full twin.step() = nonlinear steady-state physics + dual-path Kalman recurrence, timed per 1 Hz sample. The recurrence exports to ONNX and runs bit-close (FP32) on onnxruntime — the deployable edge format.",
    }
    out = ROOT / "ui" / "public" / "latency.json"
    out.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    print(f"[ok] latency.json  full-step median {full['median']} µs (p99 {full['p99']}) "
          f"→ {rt:,}× real-time @ {rate_hz} Hz | ONNX {size_kb:.1f} KB parity {parity:.1e} ORT {ort_us:.2f} µs")

    _figure(step_us, full, payload)
    return 0


def _figure(step_us, full, payload):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, grid, accent, ok = "#e7eaec", "#2a3038", "#8fb2c6", "#6fae86"
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.4), facecolor="#0e1012")
    fig.suptitle("AeroΔ — edge inference latency (single CPU thread)", color=ink,
                 fontsize=12, fontweight="bold")
    for a in ax:
        a.set_facecolor("#0e1012")
        for sp in a.spines.values():
            sp.set_color(grid)
        a.tick_params(colors="#9aa1a8", labelsize=8)
        a.grid(True, color=grid, lw=0.5, alpha=0.5)

    a = ax[0]
    a.hist(np.clip(step_us, 0, np.percentile(step_us, 99.5)), bins=30, color=accent, alpha=0.85)
    a.axvline(full["median"], color=ok, lw=1.4, label=f"median {full['median']:.1f} µs")
    a.set_title("Per-sample twin.step() latency", color=ink, fontsize=10)
    a.set_xlabel("µs / sample", color="#9aa1a8"); a.set_ylabel("samples", color="#9aa1a8")
    a.legend(fontsize=8, facecolor="#131619", edgecolor=grid, labelcolor=ink)

    a = ax[1]
    labels = [f"{payload['sample_hz']} Hz sample\nbudget", "twin.step()\nmedian", "ONNX recurrence\nmedian"]
    vals = [payload["dt_s"] * 1e6, full["median"], payload["onnx"]["ort_us_median"]]
    colors = ["#464c53", accent, ok]
    a.barh(labels, vals, color=colors, alpha=0.9)
    a.set_xscale("log")
    a.set_title(f"Headroom — {payload['realtime_factor']:,}× real-time", color=ink, fontsize=10)
    a.set_xlabel("µs (log)", color="#9aa1a8")
    for i, v in enumerate(vals):
        a.text(v * 1.15, i, f"{v:,.1f} µs", va="center", color=ink, fontsize=8, fontfamily="monospace")

    fig.tight_layout(rect=(0, 0, 1, 0.93))
    figp = ROOT / "reports" / "figures" / "latency.png"
    figp.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figp, dpi=130, facecolor="#0e1012")
    print(f"[ok] figure -> {figp.relative_to(ROOT)}")


if __name__ == "__main__":
    raise SystemExit(main())
