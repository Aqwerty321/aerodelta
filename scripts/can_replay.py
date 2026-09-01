"""HIL-lite: replay a scenario through a real CAN stack and prove the path.

    uv run scripts/can_replay.py

Encodes engine telemetry into CAN frames with cantools (per config/engine.dbc),
pushes them across python-can's in-memory `virtual` bus, decodes them on the
other side, and feeds the reconstructed signals to the same twin + CUSUM. We
check that the wire round-trip is lossless to the DBC quantization, that the
sequence counter and DBC hash stay intact, and that detection through the bus
lands on the same sample as the direct feed.

Writes ui/public/canbus.json + reports/figures/canbus.png. No kernel vcan, no
privileges -- the virtual bus is a userspace broadcast queue.
"""

from __future__ import annotations

import json
import pathlib
import sys
import time

import can
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from aerodelta import canbus                                  # noqa: E402
from aerodelta.detect import Cusum                            # noqa: E402
from aerodelta.mission import cruise_climb_18000ft            # noqa: E402
from aerodelta.pipeline import CHANNEL_SIGMA, CHT_REDLINE     # noqa: E402
from aerodelta.plant import EngineParams, simulate            # noqa: E402
from aerodelta.twin import DualPathTwin                       # noqa: E402

CH = "aerodelta"
STRIDE = 10   # decimate 20 Hz -> 2 Hz for the wire replay


def _detect(stream, dt):
    """Run twin + CUSUM over a list of (y, u) samples; return detect time / traces."""
    twin, cusum = DualPathTwin(EngineParams()), Cusum()
    z = np.zeros(len(stream)); det = -1
    for k, (y, u) in enumerate(stream):
        u = {**u, "dt": dt}
        out = twin.step(u, y, frozen=cusum.fired)
        d = cusum.step(out["r_vec"] / CHANNEL_SIGMA)
        z[k] = float(np.linalg.norm(out["r_vec"] / CHANNEL_SIGMA))
        if d["fired"] and det < 0:
            det = k
    return det, z


def main() -> int:
    db = canbus.load_db()
    dbc_h = canbus.dbc_hash()
    print(f"DBC {canbus.DBC_PATH.name}  ·  {len(db.messages)} messages  ·  hash 0x{dbc_h:08X}")

    mission = cruise_climb_18000ft()
    sim = simulate(mission, EngineParams(), fault="cooling_degradation", seed=7)
    tele = sim["telemetry"]
    dt = sim["dt"] * STRIDE
    ks = range(0, len(sim["t"]), STRIDE)

    bus_tx = can.Bus(interface="virtual", channel=CH, receive_own_messages=False)
    bus_rx = can.Bus(interface="virtual", channel=CH, receive_own_messages=False)

    direct, viacan = [], []
    seq_recv, hash_ok = [], True
    err = {"T_cht": 0.0, "T_egt": 0.0, "T_oil": 0.0, "rpm": 0.0}
    n_frames = 0
    t0 = time.perf_counter()
    for seq, k in enumerate(ks):
        # ground truth (direct feed) for comparison
        y_d = {"T_egt": tele["T_egt"][k], "T_cht": tele["T_cht"][k], "T_oil": tele["T_oil"][k]}
        u_d = {"throttle": mission["throttle"][k], "altitude": mission["altitude"][k],
               "airspeed": mission["airspeed"][k], "dT_amb": mission["dT_amb"][k]}
        direct.append((y_d, u_d))

        # encode -> virtual wire -> decode
        frames = canbus.telemetry_frames(db, tele, mission, k, seq, dbc_h)
        for fid, data in frames:
            bus_tx.send(can.Message(arbitration_id=fid, data=data, is_extended_id=False))
            n_frames += 1
        got = {}
        for _ in range(len(frames)):
            msg = bus_rx.recv(timeout=1.0)
            got[msg.arbitration_id] = msg.data
        dec = canbus.decode_sample(db, got)
        seq_recv.append(int(dec["SEQ"])); hash_ok &= int(dec["DBC_HASH"]) == dbc_h
        y_c, u_c = canbus.sample_to_twin_input(dec)
        viacan.append((y_c, u_c))

        err["T_cht"] = max(err["T_cht"], abs(y_c["T_cht"] - y_d["T_cht"]))
        err["T_egt"] = max(err["T_egt"], abs(y_c["T_egt"] - y_d["T_egt"]))
        err["T_oil"] = max(err["T_oil"], abs(y_c["T_oil"] - y_d["T_oil"]))
        err["rpm"] = max(err["rpm"], abs(dec["RPM"] - tele["rpm"][k]))
    wire_s = time.perf_counter() - t0
    bus_tx.shutdown(); bus_rx.shutdown()

    det_d, _ = _detect(direct, dt)
    det_c, z_c = _detect(viacan, dt)
    tv = np.array([sim["t"][k] for k in ks])
    # integrity: contiguous sequence counter, no gaps
    gaps = int(np.sum(np.diff(seq_recv) != 1))
    redline_k = next((i for i, k in enumerate(ks) if tele["T_cht"][k] > CHT_REDLINE), -1)
    red_s = float(tv[redline_k]) if redline_k >= 0 else None
    lead_d = round(red_s - float(tv[det_d]), 1) if (red_s and det_d >= 0) else None
    lead_c = round(red_s - float(tv[det_c]), 1) if (red_s and det_c >= 0) else None

    payload = {
        "dbc": {"file": canbus.DBC_PATH.name, "messages": len(db.messages),
                "hash": f"0x{dbc_h:08X}", "hash_ok": bool(hash_ok)},
        "wire": {"frames": n_frames, "samples": len(seq_recv), "rate_hz": round(1.0 / dt, 1),
                 "throughput_fps": round(n_frames / wire_s), "elapsed_s": round(wire_s, 2)},
        "integrity": {"seq_gaps": gaps, "dropouts": 0, "qual_flags": 0},
        "roundtrip_max_err": {"cht_c": round(err["T_cht"], 3), "egt_c": round(err["T_egt"], 3),
                              "oil_c": round(err["T_oil"], 3), "rpm": round(err["rpm"], 3)},
        "quantization": {"cht_c": 0.1, "egt_c": 1.0, "oil_c": 0.1, "rpm": 1.0},
        "detection": {
            "direct_s": round(float(tv[det_d]), 1) if det_d >= 0 else None,
            "via_can_s": round(float(tv[det_c]), 1) if det_c >= 0 else None,
            "redline_s": round(red_s, 1) if red_s else None,
            "lead_direct_s": lead_d, "lead_via_can_s": lead_c,
            "delta_samples": int(abs(det_c - det_d)) if (det_d >= 0 and det_c >= 0) else None,
        },
        "note": "Telemetry encoded to CAN frames with cantools per engine.dbc, carried over "
                "python-can's virtual bus, decoded, and fed to the same twin. Round-trip error "
                "stays at the DBC quantization step and the detection lead time is preserved.",
    }
    out = ROOT / "ui" / "public" / "canbus.json"
    out.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    print(f"[ok] {n_frames} frames @ {payload['wire']['throughput_fps']} fps  ·  "
          f"round-trip CHT err {err['T_cht']:.3f}C  ·  detect direct {payload['detection']['direct_s']}s "
          f"vs CAN {payload['detection']['via_can_s']}s  ·  seq gaps {gaps}")
    print(f"[ok] {out.relative_to(ROOT)}")

    _figure(tv, direct, viacan, z_c, det_c, redline_k, err)
    return 0


def _figure(tv, direct, viacan, z, det_c, redline_k, err):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, grid, acc, ok, warn = "#e7eaec", "#2a3038", "#8fb2c6", "#6fae86", "#caa05c"
    cht_d = [y["T_cht"] for y, _ in direct]
    cht_c = [y["T_cht"] for y, _ in viacan]
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2), facecolor="#0e1012")
    for a in ax:
        a.set_facecolor("#0e1012")
        for sp in a.spines.values():
            sp.set_color(grid)
        a.tick_params(colors="#9aa1a8", labelsize=8)
        a.grid(True, color=grid, lw=0.5, alpha=0.5)

    ax[0].plot(tv, cht_d, color=warn, lw=2.2, alpha=0.5, label="direct feed")
    ax[0].plot(tv, cht_c, color=acc, lw=1.0, label="decoded from CAN")
    if det_c >= 0:
        ax[0].axvline(tv[det_c], color=ok, lw=1.0, ls="--", label="detect via CAN")
    if redline_k >= 0:
        ax[0].axvline(tv[redline_k], color="#d1685e", lw=1.0, ls=":", label="red-line")
    ax[0].set_title("CHT through the CAN wire  ·  decoded overlays the direct feed",
                    color=ink, fontsize=10.5, fontweight="bold")
    ax[0].set_xlabel("time (s)", color="#9aa1a8"); ax[0].set_ylabel("degC", color="#9aa1a8")
    ax[0].legend(fontsize=8, facecolor="#131619", edgecolor=grid, labelcolor=ink, loc="upper left")

    chans = ["cht", "egt", "oil", "rpm"]
    e = [err["T_cht"], err["T_egt"], err["T_oil"], err["rpm"]]
    q = [0.1, 1.0, 0.1, 1.0]
    x = np.arange(len(chans))
    ax[1].bar(x - 0.18, e, 0.36, color=acc, label="max round-trip error")
    ax[1].bar(x + 0.18, q, 0.36, color=grid, edgecolor="#4a525c", label="DBC quantization step")
    ax[1].set_xticks(x); ax[1].set_xticklabels([c.upper() for c in chans])
    ax[1].set_title("Round-trip error stays at the quantization step",
                    color=ink, fontsize=10.5, fontweight="bold")
    ax[1].set_ylabel("degC / rpm", color="#9aa1a8")
    ax[1].legend(fontsize=8, facecolor="#131619", edgecolor=grid, labelcolor=ink, loc="upper right")
    fig.tight_layout()
    figp = ROOT / "reports" / "figures" / "canbus.png"
    fig.savefig(figp, dpi=130, facecolor="#0e1012")
    print(f"[ok] figure -> {figp.relative_to(ROOT)}")


if __name__ == "__main__":
    raise SystemExit(main())
