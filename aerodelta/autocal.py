"""Auto-calibration (Tier 3) — fit a UAV profile from a healthy flight segment.

The same grey-box structure that diagnoses faults also lets us *identify* the
airframe: from a healthy climb-to-cruise, recover the thermal time constants and
operating temperatures, with a per-parameter confidence. Identifiability is
per-channel and excitation-limited — a parameter the flight did not excite keeps
its prior and reports low confidence. Reuses no fault data.

See reports/AeroDelta_Parametric_UAV_Spec.md (Tier 3).
"""

from __future__ import annotations

import numpy as np

from .mission import cruise_climb_18000ft
from .plant import simulate
from .profiles import clamp_profile, params_from_profile

CRUISE_FROM_S = 400.0     # telemetry beyond this is settled cruise
INPUT_SETTLE_S = 150.0    # exogenous inputs have settled by here
SETTLED_FROM_S = 1200.0   # deep cruise, fully settled for all channels


def _movavg(x: np.ndarray, w: int) -> np.ndarray:
    if w <= 1:
        return x
    k = np.ones(w) / w
    return np.convolve(x, k, mode="same")


def _fit_tau(x: np.ndarray, t: np.ndarray, dt: float) -> tuple[float | None, float]:
    """Fit a first-order time constant from the free relaxation to cruise.

    Heavy smoothing tames the 20 Hz sensor noise; a log-linear fit of the
    normalised gap gives tau. Returns (tau, confidence): confidence is the fit
    R^2 gated by the excitation amplitude, so a channel the flight did not
    meaningfully excite reports ~0 and keeps its prior.
    """
    xs = _movavg(np.asarray(x, float), max(int(5.0 / dt), 1))   # 5 s smoothing
    x_inf = float(np.mean(xs[t > SETTLED_FROM_S]))
    seg = (t >= INPUT_SETTLE_S) & (t <= 900.0)
    tt = t[seg] - INPUT_SETTLE_S
    gap = xs[seg] - x_inf
    if gap.size < 20 or abs(gap[0]) < 1.0:          # not excited post-input
        return None, 0.0
    g = gap / gap[0]                                 # ~1 -> 0
    valid = g > 0.08                                 # stay above the noise floor
    if valid.sum() < 20:
        return None, 0.0
    y = np.log(np.clip(g[valid], 1e-3, None))
    A = np.vstack([np.ones(valid.sum()), tt[valid]]).T
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    slope = coef[1]
    if slope >= 0:
        return None, 0.0
    tau = -1.0 / slope
    yhat = A @ coef
    r2 = 1.0 - float(np.sum((y - yhat) ** 2)) / max(float(np.sum((y - y.mean()) ** 2)), 1e-9)
    conf = float(np.clip(r2, 0.0, 1.0)) * float(np.clip(abs(gap[0]) / 3.0, 0.0, 1.0))
    return float(tau), round(conf, 3)


def estimate_profile(telemetry: dict, t: np.ndarray) -> dict:
    """Recover {tau_*, *_cruise} + per-parameter confidence from healthy telemetry."""
    dt = float(t[1] - t[0])
    settled = t > CRUISE_FROM_S
    est: dict = {}
    conf: dict = {}

    for name, key in (("cht", "T_cht"), ("egt", "T_egt"), ("oil", "T_oil")):
        est[f"{name}_cruise"] = round(float(np.mean(telemetry[key][settled])), 1)
        conf[f"{name}_cruise"] = 0.99
        tau, c = _fit_tau(np.asarray(telemetry[key], float), t, dt)
        est[f"tau_{name}"] = round(tau, 1) if tau is not None else None
        conf[f"tau_{name}"] = c

    return {"estimate": est, "confidence": conf}


def autocal_demo(profile: dict | None, seed: int = 11) -> dict:
    """Fly a healthy mission on `profile`, then identify the airframe back from
    that telemetry — a closed-loop check that calibration recovers the truth."""
    prof = clamp_profile(profile)
    p = params_from_profile(prof)
    mission = cruise_climb_18000ft(cruise_alt_ft=prof["cruise_alt_ft"])
    sim = simulate(mission, p, fault=None, seed=seed, n_cyl=int(prof["n_cyl"]))
    fit = estimate_profile(sim["telemetry"], mission["t"])

    truth = {
        "tau_cht": prof["tau_cht"], "tau_egt": prof["tau_egt"], "tau_oil": prof["tau_oil"],
        "cht_cruise": prof["cht_cruise"], "egt_cruise": prof["egt_cruise"], "oil_cruise": prof["oil_cruise"],
    }
    err = {}
    for k, tv in truth.items():
        ev = fit["estimate"].get(k)
        err[k] = round(abs(ev - tv) / max(abs(tv), 1e-6) * 100.0, 1) if ev is not None else None
    return {"truth": truth, "estimate": fit["estimate"], "confidence": fit["confidence"], "error_pct": err}
