"""Split-conformal calibration of the RUL band, and the unknown-fault summary.

    uv run scripts/conformal_rul.py

The Gamma first-passage RUL gives an analytic band, but its coverage is only as
good as the model. Split-conformal wraps it: from a calibration set of cooling
run-to-failure flights we take the 90th-percentile of |predicted - true| end-of-
life, and widen the band by that margin. The result has a distribution-free
coverage guarantee under exchangeability. We then measure empirical coverage on
held-out flights and compare it with the raw Gamma band.

Writes ui/public/uncertainty.json + reports/figures/conformal.png.
"""

from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from aerodelta.pipeline import run_scenario  # noqa: E402

H_FAIL = 0.55  # cooling failure threshold (matches FAULT_CFG)


def true_eol(run):
    t, truth = run["t"], run["truth"]["eta_c"]
    hit = np.where(np.asarray(truth) <= H_FAIL)[0]
    return float(t[hit[0]]) if hit.size else None


def main() -> int:
    print("simulating run-to-failure flights…")
    preds, trues, glo, ghi = [], [], [], []
    for seed in range(1, 49):
        r = run_scenario("cooling_degradation", seed=seed)
        rul, te = r["rul"], true_eol(r)
        if not rul or rul.get("suppressed") or te is None:
            continue
        tev = rul["t_eval"]
        preds.append(rul["predicted_eol"])
        trues.append(te)
        glo.append(tev + rul["rul_p10"])
        ghi.append(tev + rul["rul_p90"])

    preds, trues = np.array(preds), np.array(trues)
    glo, ghi = np.array(glo), np.array(ghi)
    n = len(preds)
    rng = np.random.default_rng(0)          # shuffle so cal/test are exchangeable
    idx = rng.permutation(n)
    preds, trues, glo, ghi = preds[idx], trues[idx], glo[idx], ghi[idx]
    ncal = n // 2

    # split-conformal margin from calibration residuals (alpha = 0.1)
    scores = np.abs(preds[:ncal] - trues[:ncal])
    q = min(np.ceil((ncal + 1) * 0.9) / ncal, 1.0)
    margin = float(np.quantile(scores, q))

    tp, tt = preds[ncal:], trues[ncal:]
    cov_conf = float(np.mean(np.abs(tp - tt) <= margin))
    cov_gamma = float(np.mean((trues[ncal:] >= glo[ncal:]) & (trues[ncal:] <= ghi[ncal:])))

    payload = {
        "conformal": {
            "margin_s": round(margin),
            "alpha": 0.1,
            "target_coverage": 0.9,
            "n_cal": ncal,
            "n_test": n - ncal,
            "coverage": round(cov_conf, 3),
            "gamma_coverage": round(cov_gamma, 3),
        },
        "unknown": {
            "cos_thresh": 0.80,
            "note": "A residual that aligns with no known fault signature (cosine below 0.80) is "
                    "reported as an unknown fault, not forced into the nearest class.",
        },
        "note": "Split-conformal calibration of the RUL band on held-out cooling run-to-failure, under "
                "synthetic exchangeability. Coverage is the fraction of held-out flights whose true "
                "end-of-life falls inside the band.",
    }
    out = ROOT / "ui" / "public" / "uncertainty.json"
    out.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    print(f"[ok] uncertainty.json  conformal margin ±{margin:.0f}s  "
          f"coverage {cov_conf:.2f} (target 0.90)  vs raw Gamma {cov_gamma:.2f}")

    _figure(tp, tt, margin, cov_conf, cov_gamma)
    return 0


def _figure(pred, true, margin, cov_conf, cov_gamma):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, grid, acc, ok = "#e7eaec", "#2a3038", "#8fb2c6", "#6fae86"
    order = np.argsort(true)
    pred, true = pred[order], true[order]
    x = np.arange(len(pred))
    fig, ax = plt.subplots(figsize=(9, 4.6), facecolor="#0e1012")
    ax.set_facecolor("#0e1012")
    for sp in ax.spines.values():
        sp.set_color(grid)
    ax.tick_params(colors="#9aa1a8", labelsize=8)
    ax.grid(True, color=grid, lw=0.5, alpha=0.5)
    ax.fill_between(x, pred - margin, pred + margin, color=acc, alpha=0.18,
                    label=f"conformal 90% band  (±{margin:.0f}s)")
    ax.plot(x, pred, color=acc, lw=1.4, label="predicted end-of-life")
    ax.scatter(x, true, color=ok, s=22, zorder=5, label="true end-of-life")
    ax.set_title(f"Conformal RUL band  ·  coverage {cov_conf:.0%} (Gamma alone {cov_gamma:.0%})",
                 color=ink, fontsize=11, fontweight="bold")
    ax.set_xlabel("held-out flight (sorted by true EoL)", color="#9aa1a8")
    ax.set_ylabel("time (s)", color="#9aa1a8")
    ax.legend(fontsize=8, facecolor="#131619", edgecolor=grid, labelcolor=ink, loc="upper left")
    fig.tight_layout()
    figp = ROOT / "reports" / "figures" / "conformal.png"
    fig.savefig(figp, dpi=130, facecolor="#0e1012")
    print(f"[ok] figure -> {figp.relative_to(ROOT)}")


if __name__ == "__main__":
    raise SystemExit(main())
