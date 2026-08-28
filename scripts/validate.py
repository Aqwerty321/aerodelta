# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "matplotlib"]
# ///
"""Validation sweep: isolation confusion matrix + detection-latency distribution.

Runs each true fault across severities x seeds (held-out), tallies the isolated
fault, and measures how long after onset the anomaly was detected. Writes
ui/public/validation.json (for the Validation tab) and a report figure.
"""

from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from aerodelta.pipeline import run_scenario  # noqa: E402

FAULTS = ["cooling_degradation", "injector_restriction", "lubrication_degradation", "cylinder_misfire"]
SHORT = {"cooling_degradation": "Cooling", "injector_restriction": "Injector",
         "lubrication_degradation": "Lube", "cylinder_misfire": "Misfire",
         "insufficient_evidence": "Unknown"}
CLASSES = FAULTS + ["insufficient_evidence"]
SEVERITIES = [0.6, 0.8, 1.0]
SEEDS = [1, 2, 3]
ONSET = 500.0


def main() -> int:
    conf = np.zeros((len(FAULTS), len(CLASSES)), dtype=int)
    latency: dict[str, list[float]] = {f: [] for f in FAULTS}

    for i, tf in enumerate(FAULTS):
        for sev in SEVERITIES:
            for seed in SEEDS:
                r = run_scenario(tf, seed=seed, severity=sev)
                pred = r["diagnosis"]["fault"]
                j = CLASSES.index(pred) if pred in CLASSES else CLASSES.index("insufficient_evidence")
                conf[i, j] += 1
                if r["det_idx"] >= 0:
                    latency[tf].append(float(r["t"][r["det_idx"]] - ONSET))

    per_fault = {}
    f1s = []
    for c in range(len(FAULTS)):
        tp = conf[c, c]
        fn = conf[c, :].sum() - tp
        fp = conf[:, c].sum() - tp
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
        f1s.append(f1)
        lat = np.array(latency[FAULTS[c]]) if latency[FAULTS[c]] else np.array([0.0])
        per_fault[FAULTS[c]] = {
            "precision": round(float(prec), 3),
            "recall": round(float(rec), 3),
            "f1": round(float(f1), 3),
            "lat_p10": round(float(np.percentile(lat, 10)), 1),
            "lat_p50": round(float(np.percentile(lat, 50)), 1),
            "lat_p90": round(float(np.percentile(lat, 90)), 1),
        }

    accuracy = float(np.trace(conf[:, : len(FAULTS)]) / conf.sum())
    macro_f1 = float(np.mean(f1s))
    total = int(conf.sum())

    payload = {
        "faults": FAULTS,
        "labels": [SHORT[f] for f in FAULTS],
        "classes": CLASSES,
        "class_labels": [SHORT[c] for c in CLASSES],
        "confusion": conf.tolist(),
        "accuracy": round(accuracy, 3),
        "macro_f1": round(macro_f1, 3),
        "per_fault": per_fault,
        "grid": {"severities": SEVERITIES, "seeds": len(SEEDS), "runs": total, "onset_s": ONSET},
    }
    out = ROOT / "ui" / "public" / "validation.json"
    out.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    print(f"[ok] validation.json  runs={total}  accuracy={accuracy:.3f}  macroF1={macro_f1:.3f}")

    _figure(conf, per_fault, macro_f1, accuracy)
    return 0


def _figure(conf, per_fault, macro_f1, accuracy):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(1, 2, figsize=(13, 5))
    fig.suptitle(f"AeroΔ validation — isolation macro-F1 {macro_f1:.2f}, accuracy {accuracy:.2f}",
                 fontsize=12, fontweight="bold")

    a = ax[0]
    im = a.imshow(conf, cmap="magma", aspect="auto")
    a.set_xticks(range(len(CLASSES))); a.set_xticklabels([SHORT[c] for c in CLASSES], rotation=30, ha="right")
    a.set_yticks(range(len(FAULTS))); a.set_yticklabels([SHORT[f] for f in FAULTS])
    a.set_xlabel("isolated"); a.set_ylabel("true fault"); a.set_title("Confusion matrix")
    for i in range(len(FAULTS)):
        for j in range(len(CLASSES)):
            a.text(j, i, conf[i, j], ha="center", va="center",
                   color="white" if conf[i, j] < conf.max() * 0.6 else "black", fontsize=10)
    fig.colorbar(im, ax=a, fraction=0.046)

    a = ax[1]
    names = [SHORT[f] for f in FAULTS]
    p50 = [per_fault[f]["lat_p50"] for f in FAULTS]
    lo = [per_fault[f]["lat_p50"] - per_fault[f]["lat_p10"] for f in FAULTS]
    hi = [per_fault[f]["lat_p90"] - per_fault[f]["lat_p50"] for f in FAULTS]
    a.bar(names, p50, yerr=[lo, hi], color="#8fb2c6", capsize=5)
    a.set_ylabel("detection latency (s after onset)")
    a.set_title("Detection latency · p50 with p10–p90")
    a.grid(axis="y", alpha=0.2)

    fig.tight_layout(rect=[0, 0, 1, 0.95])
    out = ROOT / "reports" / "figures" / "validation.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=130)
    print(f"[ok] figure -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    raise SystemExit(main())
