"""UAV profiles — a named point on the engine parameter manifold.

A profile is the friendly-unit description of an airframe's powerplant. Because
the twin is grey-box physics, re-targeting it to a new UAV is turning these
labelled knobs, not collecting a fault dataset: `params_from_profile` builds a
fully-calibrated `EngineParams` in closed form (see EngineParams.__post_init__).

See reports/AeroDelta_Parametric_UAV_Spec.md for the manifold + tier plan.
"""

from __future__ import annotations

import math

import numpy as np

from .plant import EngineParams

REF_V = 52.0  # reference cruise airspeed used for the cooling-authority readout

# MALE · Rotax-912-class — matches EngineParams defaults (the baseline airframe).
DEFAULT_PROFILE: dict = {
    "id": "male_rotax912",
    "name": "MALE · Rotax-912-class",
    "p_max_kw": 73.5,
    "omega_max": 610.0,
    "n_cyl": 4,
    "tau_cht": 20.0,
    "tau_egt": 2.0,
    "tau_oil": 90.0,
    "cht_cruise": 100.0,
    "egt_cruise": 785.0,
    "oil_cruise": 100.0,
    "cV": 0.006,
    "redline_cht": 135.0,
    "cruise_alt_ft": 18000,
}

# Representative, order-of-magnitude reference airframes — not manufacturer data.
PRESETS: list[dict] = [
    DEFAULT_PROFILE,
    {
        "id": "tactical_2stroke",
        "name": "Tactical · 2-stroke",
        "p_max_kw": 12.0,
        "omega_max": 700.0,
        "n_cyl": 2,
        "tau_cht": 9.0,
        "tau_egt": 1.2,
        "tau_oil": 40.0,
        "cht_cruise": 165.0,   # air-cooled two-strokes run hot
        "egt_cruise": 640.0,
        "oil_cruise": 95.0,
        "cV": 0.010,
        "redline_cht": 210.0,
        "cruise_alt_ft": 10000,
    },
    {
        "id": "hale_heavyfuel",
        "name": "HALE · heavy-fuel",
        "p_max_kw": 100.0,
        "omega_max": 500.0,
        "n_cyl": 4,
        "tau_cht": 35.0,       # big thermal mass, slow to move
        "tau_egt": 3.0,
        "tau_oil": 140.0,
        "cht_cruise": 95.0,
        "egt_cruise": 700.0,
        "oil_cruise": 105.0,
        "cV": 0.004,
        "redline_cht": 125.0,
        "cruise_alt_ft": 40000,
    },
]


def clamp_profile(profile: dict | None) -> dict:
    """Project a profile onto the feasible manifold (positivity + tau ordering
    tau_oil > tau_cht > tau_egt, cruise temps below redline)."""
    p = {**DEFAULT_PROFILE, **(profile or {})}
    p["p_max_kw"] = float(np.clip(p["p_max_kw"], 3.0, 150.0))
    p["omega_max"] = float(np.clip(p["omega_max"], 300.0, 900.0))
    p["n_cyl"] = int(np.clip(int(p.get("n_cyl", 4)), 1, 8))
    p["tau_egt"] = float(np.clip(p["tau_egt"], 0.5, 10.0))
    p["tau_cht"] = float(np.clip(p["tau_cht"], p["tau_egt"] + 0.5, 60.0))
    p["tau_oil"] = float(np.clip(p["tau_oil"], p["tau_cht"] + 5.0, 200.0))
    p["cV"] = float(np.clip(p["cV"], 0.001, 0.02))
    p["redline_cht"] = float(np.clip(p["redline_cht"], 110.0, 260.0))
    p["cht_cruise"] = float(np.clip(p["cht_cruise"], 60.0, p["redline_cht"] - 8.0))
    p["egt_cruise"] = float(np.clip(p["egt_cruise"], 500.0, 950.0))
    p["oil_cruise"] = float(np.clip(p["oil_cruise"], 60.0, 140.0))
    p["cruise_alt_ft"] = float(np.clip(p.get("cruise_alt_ft", 18000.0), 1000.0, 60000.0))
    return p


def _cruise_m(cruise_alt_ft: float) -> float:
    return 5486.0 if abs(cruise_alt_ft - 18000.0) < 1.0 else cruise_alt_ft * 0.3048


def params_from_profile(profile: dict | None) -> EngineParams:
    """Build a fully-calibrated EngineParams from a profile (closed-form)."""
    p = clamp_profile(profile)
    return EngineParams(
        P_max=p["p_max_kw"] * 1000.0,
        omega_max=p["omega_max"],
        tau={"T_egt": p["tau_egt"], "T_cht": p["tau_cht"], "T_oil": p["tau_oil"], "omega": 0.3},
        cht_cruise=p["cht_cruise"],
        egt_cruise=p["egt_cruise"],
        oil_cruise=p["oil_cruise"],
        cV=p["cV"],
        ref_alt=_cruise_m(p["cruise_alt_ft"]),   # calibrate at the profile's cruise altitude
    )


def profile_diagnostics(profile: dict | None, dt: float = 0.05) -> dict:
    """Instant physics readouts for the slider panel (no simulation needed)."""
    p = clamp_profile(profile)
    taus = {"egt": p["tau_egt"], "cht": p["tau_cht"], "oil": p["tau_oil"]}
    poles = {k: math.exp(-dt / v) for k, v in taus.items()}
    tau_max = max(taus.values())
    return {
        "spectral_radius": round(max(poles.values()), 6),   # < 1 => contraction
        "contraction_headroom": round(1.0 / tau_max, 5),     # max coupling Lipschitz allowed
        "settling_s": round(4.0 * tau_max, 1),               # slowest mode ~4*tau
        "redline_headroom_c": round(p["redline_cht"] - p["cht_cruise"], 1),
        "cooling_authority": round(p["cV"] * REF_V, 4),
        "poles": {k: round(v, 6) for k, v in poles.items()},
    }
