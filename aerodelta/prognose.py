"""Prognosis: Gamma-process first-passage-time RUL on the health index (§2.3 ④).

Phase-1 model: the health index H (here estimated cooling effectiveness eta_c)
degrades monotonically toward a failure threshold. We fit the recent drift and
roll a Gamma-increment process forward by Monte Carlo to obtain a first-passage
distribution -> [RUL_p10, RUL_p50, RUL_p90]. RUL is suppressed unless a genuine,
persistent downward trend exists (abrupt/non-persistent anomalies are events).
"""

from __future__ import annotations

import numpy as np


def gamma_fpt_rul(t: np.ndarray, H: np.ndarray, H_fail: float = 0.55,
                  window_s: float = 200.0, cov: float = 0.5,
                  n_mc: int = 4000, seed: int = 3) -> dict | None:
    """Estimate RUL from the tail of a health-index trajectory.

    Returns None (suppressed) when there is no meaningful degradation trend.
    """
    if len(t) < 10:
        return None
    dt = float(np.median(np.diff(t)))
    w = max(int(window_s / dt), 5)
    tt, HH = t[-w:], H[-w:]
    H_now = float(np.mean(HH[-max(w // 10, 1):]))

    # robust drift (per second); require real downward wear
    slope = float(np.polyfit(tt - tt[0], HH, 1)[0])
    rate = -slope
    deficit = H_now - H_fail
    if rate <= 1e-6 or deficit <= 0:
        return {"suppressed": True, "H_now": H_now, "rate": rate}

    # Monte Carlo Gamma-increment first passage
    rng = np.random.default_rng(seed)
    step_dt = 1.0
    mean_inc = rate * step_dt
    shape = 1.0 / (cov * cov)
    scale = mean_inc / shape
    max_steps = int(5.0 * deficit / mean_inc) + 50
    fpt = np.empty(n_mc)
    for i in range(n_mc):
        acc, steps = 0.0, 0
        while acc < deficit and steps < max_steps:
            acc += rng.gamma(shape, scale)
            steps += 1
        fpt[i] = steps * step_dt
    p10, p50, p90 = np.percentile(fpt, [10, 50, 90])
    return {"suppressed": False, "H_now": H_now, "rate": rate,
            "rul_p10": float(p10), "rul_p50": float(p50), "rul_p90": float(p90)}


def mission_margin(rul_samples_p10: float, t_remaining: float,
                   t_reserve: float) -> float:
    """P(RUL > remaining + reserve) proxy from the conservative p10 estimate."""
    need = t_remaining + t_reserve
    return 1.0 if rul_samples_p10 >= need else 0.0
