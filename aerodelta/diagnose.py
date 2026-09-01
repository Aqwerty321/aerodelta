"""Fault isolation by signature projection + physical severity (§2.3, §4 FMEA).

Each fault is a direction in the (standardized) residual channel space
[T_egt, T_cht, T_oil]. We project the mean standardized residual onto the unit
signatures and pick the best alignment; ambiguous cases report insufficient
evidence rather than forcing a class. Severity for cooling is a direct physical
inversion of the health parameter (units, not a score).
"""

from __future__ import annotations

import numpy as np

# channel order: [T_egt, T_cht, T_oil]
CHANNEL_SIGMA = np.array([4.0, 1.2, 1.0])

SIGNATURES = {
    "cooling_degradation": np.array([0.0, 1.0, 0.0]),
    "injector_restriction": np.array([1.0, 0.0, 0.0]),
    "lubrication_degradation": np.array([0.0, 0.0, 1.0]),
    "cylinder_misfire": np.array([-1.0, 0.0, 0.0]),
}
_UNIT = {k: v / np.linalg.norm(v) for k, v in SIGNATURES.items()}


def isolate(r_vec: np.ndarray, min_norm: float = 3.0,
            margin: float = 0.35, cos_thresh: float = 0.80) -> dict:
    """Project standardized residual onto fault signatures.

    Returns the best fault, all alignment scores, and an `evidence` flag that is
    False when the residual is too small or the top-2 scores are too close. A
    clearly-present residual (norm above threshold) whose direction aligns with
    no known signature (cosine < cos_thresh) is reported as `unknown_fault`
    rather than forced into the nearest class.
    """
    z = r_vec / CHANNEL_SIGMA
    norm = float(np.linalg.norm(z))
    scores = {k: float(np.dot(z, u)) for k, u in _UNIT.items()}
    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
    best, second = ranked[0], ranked[1]
    cos = best[1] / norm if norm > 1e-6 else 0.0
    detected = norm >= min_norm
    if detected and cos < cos_thresh:
        return {"fault": "unknown_fault", "scores": scores, "residual_norm": norm,
                "evidence": True, "cosine": round(cos, 3)}
    evidence = detected and (best[1] - second[1]) >= margin
    return {
        "fault": best[0] if evidence else "insufficient_evidence",
        "scores": scores, "residual_norm": norm, "evidence": evidence,
        "cosine": round(cos, 3),
    }


def invert_eta_c(mirror_cht: float, obs_cht: float, tamb_c: float) -> float:
    """Physical severity: eta_c = healthy_rise / observed_rise (clamped)."""
    obs_rise = max(obs_cht - tamb_c, 1e-3)
    healthy_rise = max(mirror_cht - tamb_c, 1e-3)
    return float(np.clip(healthy_rise / obs_rise, 0.2, 1.2))


def invert_c_inj(mirror_egt: float, obs_egt: float, egt_base: float, k_lean: float) -> float:
    """Injector flow coefficient from EGT lean shift (mirror lean == 1)."""
    mir_rise = max(mirror_egt - egt_base, 1e-3)
    obs_rise = max(obs_egt - egt_base, 1e-3)
    lean = obs_rise / mir_rise
    c = 1.0 / (1.0 + (lean - 1.0) * egt_base / k_lean)
    return float(np.clip(c, 0.3, 1.2))


def invert_mu_health(mirror_oil: float, obs_oil: float, tamb_c: float) -> float:
    """Lubrication health = 2 - mu_f, from oil-temperature rise (1 healthy)."""
    mir_rise = max(mirror_oil - tamb_c, 1e-3)
    obs_rise = max(obs_oil - tamb_c, 1e-3)
    mu = obs_rise / mir_rise
    return float(np.clip(2.0 - mu, 0.0, 1.2))
