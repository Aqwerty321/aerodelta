"""Train the thermal-field FNO and export the resolved hot-spot sequence.

    uv run scripts/train_fno.py

Writes ui/public/thermal_field.json (FNO-predicted T field per cooling level)
and reports/figures/thermal_field.png. Plain PyTorch, CPU, seconds to train.
"""

from __future__ import annotations

import json
import os
import pathlib
import sys

import numpy as np
import torch

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from aerodelta.fno import FNO2d, assemble_input  # noqa: E402
from aerodelta.thermal_field import GRID, make_dataset, mission_eta  # noqa: E402

torch.manual_seed(0)
torch.set_num_threads(os.cpu_count() or 4)


def rel_l2(pred, true):
    return (torch.linalg.vector_norm((pred - true).reshape(pred.shape[0], -1), dim=1)
            / torch.linalg.vector_norm(true.reshape(true.shape[0], -1), dim=1)).mean()


def main() -> int:
    print("generating dataset…")
    X, Y, _ = make_dataset(n=380, seed=1)
    X = torch.from_numpy(X).float()
    Y = torch.from_numpy(Y).float()
    ymean, ystd = Y.mean(), Y.std()
    Yn = (Y - ymean) / ystd

    ntr = 320
    xin = assemble_input(X)
    xtr, ytr = xin[:ntr], Yn[:ntr]
    xte, yte = xin[ntr:], Yn[ntr:]

    model = FNO2d(modes=10, width=20)
    opt = torch.optim.Adam(model.parameters(), lr=2e-3, weight_decay=1e-5)
    sched = torch.optim.lr_scheduler.StepLR(opt, step_size=12, gamma=0.5)
    bs = 20
    print("training…")
    for ep in range(28):
        model.train()
        perm = torch.randperm(ntr)
        for i in range(0, ntr, bs):
            idx = perm[i : i + bs]
            opt.zero_grad()
            loss = rel_l2(model(xtr[idx]), ytr[idx])
            loss.backward()
            opt.step()
        sched.step()
        if (ep + 1) % 4 == 0:
            model.eval()
            with torch.no_grad():
                te = rel_l2(model(xte), yte).item()
            print(f"  epoch {ep + 1:3d}  test rel-L2 {te:.4f}")

    model.eval()
    with torch.no_grad():
        test_err = rel_l2(model(xte), yte).item()

    art = ROOT / "aerodelta" / "artifacts"
    art.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "ymean": float(ymean), "ystd": float(ystd)},
               art / "fno_thermal.pt")

    # ---- export the resolved field per cooling level (FNO inference) ----
    levels = np.round(np.linspace(1.0, 0.5, 11), 3)
    raw = []
    for lv in levels:
        eta = torch.from_numpy(mission_eta(float(lv))[None]).float()
        with torch.no_grad():
            T = model(assemble_input(eta))[0] * ystd + ymean
        raw.append(T.numpy())
    raw = np.stack(raw)
    tmin, tmax = float(raw.min()), float(raw.max())
    # map to a physically-suggestive CHT range
    to_c = lambda a: 90.0 + (a - tmin) / (tmax - tmin + 1e-9) * 95.0  # noqa: E731

    fields = []
    for lv, T in zip(levels, raw):
        Tc = to_c(T)
        fields.append({
            "eta": float(lv),
            "tmax": round(float(Tc.max()), 1),
            "field": [[round(float(v), 1) for v in row] for row in Tc],
        })

    payload = {
        "grid": GRID,
        "tmin_c": round(float(to_c(raw).min()), 1),
        "tmax_c": round(float(to_c(raw).max()), 1),
        "levels": fields,
        "test_rel_l2": round(test_err, 4),
        "note": "FNO surrogate of the 2-D cylinder-head heat PDE (PhysicsNeMo-portable).",
    }
    out = ROOT / "ui" / "public" / "thermal_field.json"
    out.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    print(f"[ok] thermal_field.json  test rel-L2 {test_err:.4f}  levels {len(fields)}")

    _figure(to_c(raw[0]), to_c(raw[-1]), test_err)
    return 0


def _figure(healthy, degraded, err):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(1, 2, figsize=(11, 4.6))
    fig.suptitle(f"AeroΔ thermal-field FNO surrogate — test rel-L2 {err:.3f}",
                 fontsize=12, fontweight="bold")
    vmin = min(healthy.min(), degraded.min())
    vmax = max(healthy.max(), degraded.max())
    for a, fld, ttl in [(ax[0], healthy, "Healthy · η=1.0"), (ax[1], degraded, "Degraded · η=0.5 (hot-spot)")]:
        im = a.imshow(fld, cmap="inferno", vmin=vmin, vmax=vmax)
        a.set_title(ttl); a.set_xticks([]); a.set_yticks([])
        fig.colorbar(im, ax=a, fraction=0.046, label="°C")
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    o = ROOT / "reports" / "figures" / "thermal_field.png"
    o.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(o, dpi=130)
    print(f"[ok] figure -> {o.relative_to(ROOT)}")


if __name__ == "__main__":
    raise SystemExit(main())
