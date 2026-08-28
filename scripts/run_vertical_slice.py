"""Run the AeroΔ vertical slice and emit the three proof plots + a summary.

    uv run scripts/run_vertical_slice.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from aerodelta.pipeline import run_scenario  # noqa: E402


def main() -> int:
    res = run_scenario()
    t = res["t"]
    det_idx, red_idx = res["det_idx"], res["red_idx"]
    iso_idx, eval_idx = res["iso_idx"], res["eval_idx"]
    t_det = t[det_idx] if det_idx >= 0 else None
    t_red = t[red_idx] if red_idx >= 0 else None
    t_iso = t[iso_idx] if iso_idx >= 0 else None

    fig, ax = plt.subplots(2, 2, figsize=(14, 9))
    fig.suptitle("AeroΔ vertical slice — cooling degradation @ 18,000 ft "
                 "(dual-path twin · CUSUM · signature isolation · Gamma-FPT RUL)",
                 fontsize=13, fontweight="bold")

    # (1) CHT: observed vs healthy mirror
    a = ax[0, 0]
    a.plot(t, res["obs_cht"], lw=0.8, color="#c0392b", label="observed CHT")
    a.plot(t, res["mirror_cht"], lw=1.4, color="#2c3e50", label="healthy mirror")
    a.axhline(res["redline"], ls="--", color="k", lw=1, label="redline 135°C")
    if t_det is not None:
        a.axvline(t_det, color="#e67e22", lw=1.5, label=f"detect @ {t_det:.0f}s")
    if t_iso is not None:
        a.axvline(t_iso, color="#16a085", lw=1.2, ls="-.", label=f"isolate @ {t_iso:.0f}s")
    if t_red is not None:
        a.axvline(t_red, color="#7f0000", ls=":", lw=1.5, label=f"redline @ {t_red:.0f}s")
    a.set_title("① Synchronize — twin tracks, then the fault diverges")
    a.set_xlabel("time (s)"); a.set_ylabel("CHT (°C)"); a.legend(fontsize=8)

    # (2) whitened innovation
    a = ax[0, 1]
    a.plot(t, res["z_norm"], lw=0.7, color="#2980b9")
    a.axhline(3.0, ls="--", color="grey", lw=1, label="3σ")
    if t_det is not None:
        a.axvline(t_det, color="#e67e22", lw=1.5)
    a.set_title("② Detect — whitened innovation ‖z‖ (flat under H₀)")
    a.set_xlabel("time (s)"); a.set_ylabel("‖z‖"); a.legend(fontsize=8)

    # (3) CUSUM before redline -> lead time
    a = ax[1, 0]
    hf = res["cusum_cfg"]["h_fire"]
    a.plot(t, np.minimum(res["cusum"], 6 * hf), lw=1.0, color="#8e44ad",
           label="CUSUM g(t) (display capped)")
    a.axhline(hf, ls="--", color="k", lw=1, label="fire threshold")
    a.set_ylim(0, 6 * hf)
    if t_det is not None:
        a.axvline(t_det, color="#e67e22", lw=1.5, label="detect")
    if t_red is not None:
        a.axvline(t_red, color="#7f0000", ls=":", lw=1.5, label="redline")
    if res["lead_time"] is not None:
        a.annotate(f"lead time ≈ {res['lead_time']:.0f}s",
                   xy=(0.5, 0.85), xycoords="axes fraction", ha="center",
                   fontsize=11, fontweight="bold", color="#c0392b")
    a.set_title("③ CUSUM fires before the static red-line")
    a.set_xlabel("time (s)"); a.set_ylabel("g(t)"); a.legend(fontsize=8)

    # (4) health index + RUL, plus signature isolation
    a = ax[1, 1]
    a.plot(t, res["truth"]["eta_c"], lw=1.6, color="#27ae60", label="true η_c")
    a.plot(t, res["eta_hat"], lw=1.0, color="#16a085", ls="--", label="estimated η_c")
    a.axhline(0.55, ls=":", color="k", lw=1, label="end-of-life")
    a.set_ylim(0.4, 1.05)
    a.set_title("④ Diagnose + Prognose — physical health + RUL")
    a.set_xlabel("time (s)"); a.set_ylabel("cooling effectiveness η_c")
    a.legend(fontsize=8, loc="lower left")

    dx = res["diagnosis"]
    rul = res["rul"]
    if eval_idx >= 0:
        a.axvline(t[eval_idx], color="#2980b9", lw=1, ls=":", label="RUL checkpoint")
    if rul and not rul.get("suppressed") and rul.get("predicted_eol"):
        a.axvspan(t[eval_idx] + rul["rul_p10"], t[eval_idx] + rul["rul_p90"],
                  color="#f39c12", alpha=0.18, label="predicted EoL band")
    txt = f"isolated: {dx['fault']}"
    if t_iso is not None:
        txt += f" @ {t_iso:.0f}s"
    if rul and not rul.get("suppressed"):
        txt += (f"\nRUL p50≈{rul['rul_p50']:.0f}s "
                f"[{rul['rul_p10']:.0f}, {rul['rul_p90']:.0f}]")
    a.text(0.98, 0.03, txt, transform=a.transAxes, ha="right", va="bottom",
           fontsize=9, bbox=dict(boxstyle="round", fc="#fdf6e3", ec="grey"))
    a.legend(fontsize=8, loc="lower left")

    out = ROOT / "reports" / "figures" / "vertical_slice.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(out, dpi=130)

    # ---- console summary ----
    print("=== AeroΔ vertical slice ===")
    det_str = f"{t_det:.0f}s" if t_det is not None else "NOT DETECTED"
    red_str = f"{t_red:.0f}s" if t_red is not None else "not reached"
    lead_str = f"{res['lead_time']:.0f}s" if res["lead_time"] else "n/a"
    print(f"detect @ {det_str} | redline @ {red_str} | lead time {lead_str}")
    iso_str = f"{t_iso:.0f}s" if t_iso is not None else "n/a"
    print(f"isolated: {dx['fault']} @ {iso_str}  scores="
          + ", ".join(f"{k.split('_')[0]}={v:+.1f}" for k, v in dx["scores"].items()))
    if rul and not rul.get("suppressed"):
        print(f"RUL p50={rul['rul_p50']:.0f}s  band=[{rul['rul_p10']:.0f}, "
              f"{rul['rul_p90']:.0f}]  predicted EoL @ {rul['predicted_eol']:.0f}s  "
              f"mission_margin={rul.get('mission_margin')}")
    elif rul:
        print("RUL suppressed (no persistent wear trend)")
    print(f"figure -> {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
