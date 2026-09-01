"""Head-to-head: AeroΔ vs a static red-line and a small LSTM.

    uv run scripts/benchmark_baselines.py

Three comparisons that turn the pitch's qualitative argument into numbers:

  1. Lead time on a cooling fault (MALE): how long before the red-line each
     method raises the alarm.
  2. Off-distribution detection F1: train the LSTM on one airframe (MALE),
     test on two others (tactical, HALE). The black box collapses; the physics
     holds, because it is re-parameterised, not re-trained.
  3. False-alarm rate on healthy flights, in- and off-distribution.

Writes ui/public/benchmark.json + reports/figures/benchmark.png.
"""

from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
import torch

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from aerodelta.pipeline import run_scenario  # noqa: E402
from aerodelta.profiles import PRESETS  # noqa: E402

ONSET = 500.0
FAULTS = ["cooling_degradation", "injector_restriction", "lubrication_degradation", "cylinder_misfire"]
MALE, TAC, HALE = None, PRESETS[1], PRESETS[2]
CH_TELE = ("T_cht", "T_egt", "T_oil", "rpm")   # sensor outputs
W, STRIDE_W = 40, 20          # LSTM window (subsampled 1 Hz), and window stride
torch.manual_seed(0)
torch.set_num_threads(1)

_cache: dict = {}


def get_run(fault, profile, seed, severity=1.0):
    key = (fault, id(profile), seed, severity)
    if key not in _cache:
        _cache[key] = run_scenario(fault=fault, profile=profile, seed=seed, severity=severity)
    return _cache[key]


def channels_1hz(run) -> np.ndarray:
    dt = run["dt"]
    s = max(int(round(1.0 / dt)), 1)
    tele, mis = run["telemetry"], run["mission"]
    cols = [np.asarray(tele[c])[::s] for c in CH_TELE]
    cols.append(np.asarray(mis["throttle"])[::s])     # give the LSTM the inputs too, for fairness
    cols.append(np.asarray(mis["altitude"])[::s])
    return np.stack(cols, axis=1).astype(np.float32)  # (T, 6): outputs + inputs


def windows(x, label_faulty_after):
    """Yield (window (W,4), label, end_time_s) over a 1 Hz channel array."""
    for i in range(0, len(x) - W, STRIDE_W):
        end_t = float(i + W)  # 1 Hz => index == seconds
        yield x[i:i + W], (1 if label_faulty_after is not None and end_t > label_faulty_after else 0), end_t


class LSTMDet(torch.nn.Module):
    def __init__(self, n_ch=6, hidden=16):
        super().__init__()
        self.lstm = torch.nn.LSTM(n_ch, hidden, batch_first=True)
        self.head = torch.nn.Linear(hidden, 1)

    def forward(self, x):
        out, _ = self.lstm(x)
        return self.head(out[:, -1, :]).squeeze(-1)


def build_dataset(runs, faulty_after):
    X, Y = [], []
    for run, is_fault in runs:
        x = channels_1hz(run)
        for w, lab, _ in windows(x, faulty_after if is_fault else None):
            X.append(w)
            Y.append(lab)
    return np.array(X, np.float32), np.array(Y, np.float32)


def main() -> int:
    # ---------- assemble runs ----------
    print("simulating flights…")
    train_runs = [(get_run(None, MALE, s), False) for s in range(1, 6)]
    for f in FAULTS:
        for s in (1, 2):
            train_runs.append((get_run(f, MALE, s), True))

    test_in = [(get_run(None, MALE, s), False) for s in (6, 7)]
    test_in += [(get_run(f, MALE, 3), True) for f in FAULTS]

    test_off = []
    for prof in (TAC, HALE):
        test_off.append((get_run(None, prof, 8), False))
        test_off += [(get_run(f, prof, 4), True) for f in FAULTS]

    # ---------- normalisation from MALE training channels ----------
    allc = np.concatenate([channels_1hz(r) for r, _ in train_runs], axis=0)
    mu = allc.mean(0).astype(np.float32)
    sd = (allc.std(0) + 1e-6).astype(np.float32)

    def norm(x):
        return ((x - mu) / sd).astype(np.float32)

    # ---------- train the LSTM ----------
    print("training LSTM baseline…")
    Xtr, Ytr = build_dataset(train_runs, ONSET)
    Xtr = torch.from_numpy(norm(Xtr))
    Ytr = torch.from_numpy(Ytr)
    net = LSTMDet()
    opt = torch.optim.Adam(net.parameters(), lr=5e-3)
    lossf = torch.nn.BCEWithLogitsLoss()
    for ep in range(18):
        perm = torch.randperm(len(Xtr))
        for i in range(0, len(Xtr), 64):
            idx = perm[i:i + 64]
            opt.zero_grad()
            lossf(net(Xtr[idx]), Ytr[idx]).backward()
            opt.step()
    net.eval()

    _lc: dict = {}

    def lstm_scores(run):
        k = id(run)
        if k not in _lc:
            x = norm(channels_1hz(run))
            idxs = list(range(0, len(x) - W, STRIDE_W))
            batch = np.stack([x[i:i + W] for i in idxs]).astype(np.float32)
            with torch.no_grad():
                p = torch.sigmoid(net(torch.from_numpy(batch))).numpy()
            _lc[k] = (p, np.array([float(i + W) for i in idxs]))
        return _lc[k]

    def lstm_flags_and_time(run):
        p, ends = lstm_scores(run)
        hit = p > 0.5
        return bool(hit.any()), (float(ends[hit][0]) if hit.any() else None)

    def f1(flagged_true_pairs):
        tp = sum(1 for fl, gt in flagged_true_pairs if fl and gt)
        fp = sum(1 for fl, gt in flagged_true_pairs if fl and not gt)
        fn = sum(1 for fl, gt in flagged_true_pairs if not fl and gt)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        return round(2 * prec * rec / (prec + rec), 3) if prec + rec else 0.0

    # ---------- 1) lead time on cooling (MALE) ----------
    cool = get_run("cooling_degradation", MALE, 7)
    t, dt = cool["t"], cool["dt"]
    red_t = float(t[cool["red_idx"]]) if cool["red_idx"] >= 0 else float(t[-1])
    aero_t = float(t[cool["det_idx"]]) if cool["det_idx"] >= 0 else red_t
    _, lstm_first = lstm_flags_and_time(cool)
    lstm_t = ONSET + (lstm_first - ONSET if lstm_first else red_t - ONSET) if lstm_first else red_t
    lead = {
        "aerodelta": {"lead_s": round(red_t - aero_t), "detect_s": round(aero_t - ONSET)},
        "red_line": {"lead_s": 0, "detect_s": round(red_t - ONSET)},
        "lstm": {"lead_s": round(red_t - lstm_t), "detect_s": round(lstm_t - ONSET)},
    }

    # ---------- 2) generalisation F1 (detection: flag fault vs healthy) ----------
    def aero_flag(run):
        return run["det_idx"] >= 0

    def redline_flag(run):
        return run["red_idx"] >= 0  # a fixed limit only "detects" if the limit is crossed

    def eval_set(runs):
        aero = f1([(aero_flag(r), gt) for r, gt in runs])
        red = f1([(redline_flag(r), gt) for r, gt in runs])
        lst = f1([(lstm_flags_and_time(r)[0], gt) for r, gt in runs])
        return {"aerodelta": aero, "red_line": red, "lstm": lst}

    gen = {"in_dist": eval_set(test_in), "off_dist": eval_set(test_off)}

    # ---------- 3) false-alarm rate on healthy flights ----------
    def far(healthy_runs, flag):
        return round(np.mean([flag(r) for r in healthy_runs]), 3)

    healthy_in = [r for r, gt in test_in if not gt]
    healthy_off = [r for r, gt in test_off if not gt]
    fa = {
        "in_dist": {"aerodelta": far(healthy_in, aero_flag),
                    "lstm": far(healthy_in, lambda r: lstm_flags_and_time(r)[0])},
        "off_dist": {"aerodelta": far(healthy_off, aero_flag),
                     "lstm": far(healthy_off, lambda r: lstm_flags_and_time(r)[0])},
    }

    payload = {
        "lead": lead,
        "generalization": gen,
        "false_alarm": fa,
        "note": "LSTM trained on the MALE airframe only. AeroΔ is re-parameterised per airframe "
                "(no retraining). A fixed red-line 'detects' only when a limit is crossed, so it has "
                "zero lead time. Synthetic engines; the comparison is of method behaviour, not a field number.",
    }
    out = ROOT / "ui" / "public" / "benchmark.json"
    out.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    print(f"[ok] benchmark.json")
    print(f"   lead(s): AeroΔ {lead['aerodelta']['lead_s']} | red-line 0 | LSTM {lead['lstm']['lead_s']}")
    print(f"   F1 in/off: AeroΔ {gen['in_dist']['aerodelta']}/{gen['off_dist']['aerodelta']} | "
          f"LSTM {gen['in_dist']['lstm']}/{gen['off_dist']['lstm']}")
    print(f"   healthy false-alarm off-dist: AeroΔ {fa['off_dist']['aerodelta']} | LSTM {fa['off_dist']['lstm']}")

    _figure(payload)
    return 0


def _figure(p):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, grid, acc, ok, bad = "#e7eaec", "#2a3038", "#8fb2c6", "#6fae86", "#d1685e"
    fig, ax = plt.subplots(1, 3, figsize=(13, 4.3), facecolor="#0e1012")
    fig.suptitle("AeroΔ vs a static red-line and an LSTM", color=ink, fontsize=13, fontweight="bold")
    for a in ax:
        a.set_facecolor("#0e1012")
        for sp in a.spines.values():
            sp.set_color(grid)
        a.tick_params(colors="#9aa1a8", labelsize=8)
        a.grid(True, axis="y", color=grid, lw=0.5, alpha=0.5)

    names = ["AeroΔ", "red-line", "LSTM"]
    cols = [acc, "#5b6673", "#caa05c"]
    a = ax[0]
    leads = [p["lead"]["aerodelta"]["lead_s"], p["lead"]["red_line"]["lead_s"], p["lead"]["lstm"]["lead_s"]]
    a.bar(names, leads, color=cols)
    a.set_title("Lead time before red-line (s)  ·  cooling", color=ink, fontsize=10)
    for i, v in enumerate(leads):
        a.text(i, v + 6, str(v), ha="center", color=ink, fontsize=9)

    a = ax[1]
    x = np.arange(2)
    a.bar(x - 0.2, [p["generalization"]["in_dist"]["aerodelta"], p["generalization"]["off_dist"]["aerodelta"]],
          0.38, color=acc, label="AeroΔ")
    a.bar(x + 0.2, [p["generalization"]["in_dist"]["lstm"], p["generalization"]["off_dist"]["lstm"]],
          0.38, color="#caa05c", label="LSTM")
    a.set_xticks(x); a.set_xticklabels(["in-distribution", "new airframe"])
    a.set_ylim(0, 1.08); a.set_title("Detection F1", color=ink, fontsize=10)
    a.legend(fontsize=8, facecolor="#131619", edgecolor=grid, labelcolor=ink)

    a = ax[2]
    a.bar(x - 0.2, [p["false_alarm"]["in_dist"]["aerodelta"], p["false_alarm"]["off_dist"]["aerodelta"]],
          0.38, color=acc, label="AeroΔ")
    a.bar(x + 0.2, [p["false_alarm"]["in_dist"]["lstm"], p["false_alarm"]["off_dist"]["lstm"]],
          0.38, color="#caa05c", label="LSTM")
    a.set_xticks(x); a.set_xticklabels(["in-distribution", "new airframe"])
    a.set_ylim(0, 1.08); a.set_title("False-alarm rate on healthy", color=ink, fontsize=10)
    a.legend(fontsize=8, facecolor="#131619", edgecolor=grid, labelcolor=ink)

    fig.tight_layout(rect=(0, 0, 1, 0.94))
    figp = ROOT / "reports" / "figures" / "benchmark.png"
    fig.savefig(figp, dpi=130, facecolor="#0e1012")
    print(f"[ok] figure -> {figp.relative_to(ROOT)}")


if __name__ == "__main__":
    raise SystemExit(main())
