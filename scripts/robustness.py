"""Robustness evidence for the "advisory you can trust" claim.

    uv run scripts/robustness.py            # run the sims (slow) + build outputs
    uv run scripts/robustness.py --reuse    # rebuild JSON/figure from cached sims

Produces four analyses and writes ui/public/robustness.json +
reports/figures/robustness.png:

  1. Healthy false-alarm rate  — CUSUM on many healthy missions (should be ~0).
  2. ROC separability          — peak-CUSUM score, fault vs healthy → AUC.
  3. Detection latency vs severity — per fault, how fast we catch it.
  4. Sensor-noise sweep        — where the detector degrades gracefully.

All missions are synthetic and exchangeable; the honest claim is separability
of the physics signatures, not a real-world accuracy number.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from aerodelta.pipeline import run_scenario  # noqa: E402

ENGINE_FAULTS = ["cooling_degradation", "injector_restriction",
                 "lubrication_degradation", "cylinder_misfire"]
ONSET = 500.0  # fault trajectories begin ramping here
RAW = ROOT / "aerodelta" / "artifacts" / "robustness_raw.json"


def peak_cusum(res) -> float:
    return float(np.max(res["cusum"]))


def latency(res):
    di = res["det_idx"]
    return None if di < 0 else float(res["t"][di] - ONSET)


# ---------------------------------------------------------------- expensive part
def compute_raw() -> dict:
    h_fire = run_scenario("cooling_degradation", seed=1)["cusum_cfg"]["h_fire"]

    print("healthy false-alarm sweep…")
    HN = 30
    healthy_peaks, healthy_fired = [], 0
    for s in range(HN):
        r = run_scenario(fault=None, seed=100 + s)
        healthy_peaks.append(peak_cusum(r))
        healthy_fired += int(r["det_idx"] >= 0)

    print("fault separability (ROC)…")
    fault_peaks = []
    for f in ENGINE_FAULTS:
        for s in range(6):
            fault_peaks.append(peak_cusum(run_scenario(f, seed=10 + s)))

    print("detection latency vs severity…")
    severities = [0.4, 0.55, 0.7, 0.85, 1.0]
    SEEDS = 4
    latmap = {}
    for f in ENGINE_FAULTS:
        drate, lmed, lp10, lp90 = [], [], [], []
        for sev in severities:
            ls, det = [], 0
            for s in range(SEEDS):
                L = latency(run_scenario(f, seed=20 + s, severity=sev))
                if L is not None:
                    ls.append(L)
                    det += 1
            drate.append(round(det / SEEDS, 3))
            lmed.append(round(float(np.median(ls)), 1) if ls else None)
            lp10.append(round(float(np.percentile(ls, 10)), 1) if ls else None)
            lp90.append(round(float(np.percentile(ls, 90)), 1) if ls else None)
        latmap[f] = {"detect_rate": drate, "lat_med": lmed, "lat_p10": lp10, "lat_p90": lp90}

    print("sensor-noise sweep…")
    scales = [0.5, 1.0, 2.0, 3.0, 4.0]
    NH = NC = 8
    noise = {"scales": scales, "far": [], "cool_detect": [], "cool_lat": []}
    for nsc in scales:
        fired = sum(int(run_scenario(fault=None, seed=300 + s, noise_scale=nsc)["det_idx"] >= 0)
                    for s in range(NH))
        noise["far"].append(round(fired / NH, 3))
        ls, det = [], 0
        for s in range(NC):
            L = latency(run_scenario("cooling_degradation", seed=400 + s, noise_scale=nsc))
            if L is not None:
                ls.append(L)
                det += 1
        noise["cool_detect"].append(round(det / NC, 3))
        noise["cool_lat"].append(round(float(np.median(ls)), 1) if ls else None)

    return {
        "h_fire": float(h_fire), "HN": HN,
        "healthy_peaks": healthy_peaks, "healthy_fired": healthy_fired,
        "fault_peaks": fault_peaks,
        "severities": severities, "latency": latmap, "noise": noise,
    }


# ------------------------------------------------------------------- cheap part
def roc_curve(pos: list[float], neg: list[float]) -> dict:
    """Empirical ROC from the actual score thresholds (scale-independent).

    AUC via Mann-Whitney U — exact and robust to ties and to the huge dynamic
    range between healthy (~30) and faulted (~1e5) peak-CUSUM scores.
    """
    pos_a, neg_a = np.array(pos, float), np.array(neg, float)
    P, N = len(pos_a), len(neg_a)
    gt = float((pos_a[:, None] > neg_a[None, :]).sum())
    eq = float((pos_a[:, None] == neg_a[None, :]).sum())
    auc = (gt + 0.5 * eq) / (P * N) if P and N else 0.0

    thr = np.concatenate([[np.inf], np.unique(np.concatenate([pos_a, neg_a]))[::-1]])
    tpr = np.array([(pos_a >= h).mean() if P else 0.0 for h in thr])
    fpr = np.array([(neg_a >= h).mean() if N else 0.0 for h in thr])
    if len(thr) > 60:
        idx = np.unique(np.linspace(0, len(thr) - 1, 60).astype(int))
        fpr, tpr = fpr[idx], tpr[idx]
    return {"fpr": [round(float(x), 4) for x in fpr],
            "tpr": [round(float(x), 4) for x in tpr],
            "auc": round(float(auc), 4)}


def build(raw: dict) -> None:
    healthy_peaks = raw["healthy_peaks"]
    fault_peaks = raw["fault_peaks"]
    far = raw["healthy_fired"] / raw["HN"]
    roc = roc_curve(fault_peaks, healthy_peaks)

    payload = {
        "h_fire": round(float(raw["h_fire"]), 3),
        "healthy": {
            "n": raw["HN"],
            "false_alarm_rate": round(far, 4),
            "peak_mean": round(float(np.mean(healthy_peaks)), 3),
            "peak_p95": round(float(np.percentile(healthy_peaks, 95)), 3),
            "peak_max": round(float(np.max(healthy_peaks)), 3),
        },
        "fault_peak_min": round(float(np.min(fault_peaks)), 3),
        "roc": roc,
        "severities": raw["severities"],
        "latency": raw["latency"],
        "noise": raw["noise"],
        "note": "Healthy false-alarm + ROC use peak CUSUM per run; latency measured from fault onset (t=500 s). Synthetic exchangeable missions — the claim is signature separability, not real-world accuracy.",
    }
    out = ROOT / "ui" / "public" / "robustness.json"
    out.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    margin = payload["fault_peak_min"] / max(payload["healthy"]["peak_p95"], 1e-6)
    print(f"[ok] robustness.json  FAR {far:.3f}  ROC-AUC {roc['auc']:.3f}  "
          f"healthy peak p95 {payload['healthy']['peak_p95']} | fault peak min "
          f"{payload['fault_peak_min']}  (margin ×{margin:.0f})")
    _figure(payload, healthy_peaks, fault_peaks)


def _figure(payload, healthy_peaks, fault_peaks):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, grid, accent, ok, alert = "#e7eaec", "#2a3038", "#8fb2c6", "#6fae86", "#d1685e"
    fig, ax = plt.subplots(2, 2, figsize=(12, 8), facecolor="#0e1012")
    fig.suptitle("AeroΔ — robustness evidence", color=ink, fontsize=13, fontweight="bold")
    for a in ax.flat:
        a.set_facecolor("#0e1012")
        for sp in a.spines.values():
            sp.set_color(grid)
        a.tick_params(colors="#9aa1a8", labelsize=8)
        a.grid(True, color=grid, lw=0.5, alpha=0.5)

    # (1) peak-CUSUM separation (log axis — faulted peaks are orders larger)
    a = ax[0, 0]
    hp = np.log10(np.array(healthy_peaks) + 1.0)
    fp = np.log10(np.array(fault_peaks) + 1.0)
    a.hist(hp, bins=16, color=ok, alpha=0.85, label="healthy")
    a.hist(fp, bins=16, color=alert, alpha=0.85, label="faulted")
    a.axvline(np.log10(payload["h_fire"] + 1.0), color=accent, ls="--", lw=1.2,
              label=f"h_fire {payload['h_fire']:.0f}")
    a.set_title("Peak CUSUM — healthy vs faulted", color=ink, fontsize=10)
    a.set_xlabel("log\u2081\u2080 peak g", color="#9aa1a8"); a.set_ylabel("runs", color="#9aa1a8")
    a.legend(fontsize=7, facecolor="#131619", edgecolor=grid, labelcolor=ink)

    # (2) ROC
    a = ax[0, 1]
    a.plot(payload["roc"]["fpr"], payload["roc"]["tpr"], color=accent, lw=1.8, marker="o", ms=2)
    a.plot([0, 1], [0, 1], color="#464c53", ls=":", lw=1)
    a.fill_between(payload["roc"]["fpr"], payload["roc"]["tpr"], color=accent, alpha=0.08)
    a.set_title(f"ROC — AUC {payload['roc']['auc']:.3f}", color=ink, fontsize=10)
    a.set_xlabel("false-positive rate", color="#9aa1a8"); a.set_ylabel("true-positive rate", color="#9aa1a8")
    a.set_xlim(-0.02, 1.02); a.set_ylim(-0.02, 1.02)

    # (3) latency vs severity
    a = ax[1, 0]
    sev = payload["severities"]
    palette = {"cooling_degradation": accent, "injector_restriction": "#caa05c",
               "lubrication_degradation": ok, "cylinder_misfire": alert}
    for f, d in payload["latency"].items():
        ys = [y if y is not None else np.nan for y in d["lat_med"]]
        a.plot(sev, ys, marker="o", ms=3, color=palette[f], lw=1.5, label=f.split("_")[0])
    a.set_title("Detection latency vs severity", color=ink, fontsize=10)
    a.set_xlabel("severity", color="#9aa1a8"); a.set_ylabel("s from onset", color="#9aa1a8")
    a.legend(fontsize=7, facecolor="#131619", edgecolor=grid, labelcolor=ink)

    # (4) noise sweep — shaded region = trustworthy operating envelope (FAR≈0)
    a = ax[1, 1]
    sc = payload["noise"]["scales"]
    a.axvspan(0.4, 1.0, color=ok, alpha=0.07)
    a.plot(sc, payload["noise"]["cool_detect"], marker="o", ms=3, color=ok, lw=1.5, label="cooling detect-rate")
    a.plot(sc, payload["noise"]["far"], marker="s", ms=3, color=alert, lw=1.5, label="healthy false-alarm")
    a.set_title("Sensor-noise robustness", color=ink, fontsize=10)
    a.set_xlabel("noise × design σ", color="#9aa1a8"); a.set_ylabel("rate", color="#9aa1a8")
    a.set_ylim(-0.03, 1.05)
    a.legend(fontsize=7, facecolor="#131619", edgecolor=grid, labelcolor=ink)

    fig.tight_layout(rect=(0, 0, 1, 0.96))
    figp = ROOT / "reports" / "figures" / "robustness.png"
    figp.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figp, dpi=130, facecolor="#0e1012")
    print(f"[ok] figure -> {figp.relative_to(ROOT)}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reuse", action="store_true", help="rebuild from cached sims")
    args = ap.parse_args()
    if args.reuse and RAW.exists():
        raw = json.loads(RAW.read_text())
        print("[reuse] loaded cached sims")
    else:
        raw = compute_raw()
        RAW.parent.mkdir(parents=True, exist_ok=True)
        RAW.write_text(json.dumps(raw))
    build(raw)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
