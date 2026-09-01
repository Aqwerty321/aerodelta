"""Nonlinear mean-value engine plant + physical fault injection (§4 of the spec).

The plant GENERATES telemetry. The twin never sees the health parameters; it
must recover them from residuals. Steady-state maps are shared with the twin
(the mirror evaluates them at nominal health), so in the healthy phase the
residual is pure sensor noise and a fault is the only thing that can move it.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .atmosphere import density_ratio, isa, to_celsius

FUEL_DENSITY = 0.72          # kg/L
BSFC_SI = 8.33e-8            # kg/J  (~300 g/kWh)


def nominal_health() -> dict:
    return {"eta_c": 1.0, "c_inj": 1.0, "mu_f": 1.0, "eta_comb": 1.0}


@dataclass
class EngineParams:
    P_max: float = 73_500.0          # W
    omega_max: float = 610.0         # rad/s at P_max
    tau: dict = field(default_factory=lambda: {"T_egt": 2.0, "T_cht": 20.0,
                                               "T_oil": 90.0, "omega": 0.3})
    # cruise calibration targets (deg C)
    cht_cruise: float = 100.0
    egt_cruise: float = 785.0
    oil_cruise: float = 100.0
    egt_base: float = 650.0
    cV: float = 0.006                # airspeed cooling coefficient (CHT)
    k_lean: float = 220.0            # EGT rise per unit lean deficit
    k_mis: float = 180.0             # EGT drop per unit misfire (1 - eta_comb)
    # calibrated gains (filled in __post_init__)
    k_prop: float = 0.0
    g_cht: float = 0.0
    g_egt: float = 0.0
    g_oil: float = 0.0

    # reference cruise operating point used for calibration
    ref_throttle: float = 0.75
    ref_alt: float = 5486.0
    ref_V: float = 52.0
    ref_dT: float = 8.0

    def __post_init__(self):
        self.k_prop = self.P_max / self.omega_max ** 3
        dr = density_ratio(self.ref_alt, self.ref_dT)
        P = self.ref_throttle * self.P_max * dr
        tamb = to_celsius(isa(self.ref_alt, self.ref_dT)[0])
        cool = 1.0 + self.cV * self.ref_V
        self.g_cht = (self.cht_cruise - tamb) * cool / self.ref_throttle
        self.g_egt = (self.egt_cruise - self.egt_base) / self.ref_throttle
        self.g_oil = (self.oil_cruise - tamb) / self.ref_throttle


def steady_state(p: EngineParams, throttle, altitude, airspeed, dT_amb,
                 health: dict) -> dict:
    """Healthy/faulted steady-state targets at one operating point."""
    dr = density_ratio(altitude, dT_amb)
    T_k, p_amb, _ = isa(altitude, dT_amb)
    tamb = to_celsius(T_k)
    P = np.maximum(throttle * p.P_max * dr, 1.0)

    eta_c = health["eta_c"]
    c_inj = health["c_inj"]
    mu_f = health["mu_f"]
    eta_comb = health["eta_comb"]

    P = np.maximum(P * eta_comb, 1.0)                 # misfire cuts power
    omega = (P / p.k_prop) ** (1.0 / 3.0)
    cool = 1.0 + p.cV * airspeed
    lean = 1.0 + p.k_lean * (1.0 / np.maximum(c_inj, 0.5) - 1.0) / p.egt_base

    cht = tamb + p.g_cht * throttle / (eta_c * cool)
    egt = p.egt_base + p.g_egt * throttle * lean - p.k_mis * (1.0 - eta_comb)
    oil = tamb + p.g_oil * mu_f * throttle
    map_kpa = p_amb * (0.3 + 0.7 * throttle)
    fuel_ls = P * BSFC_SI / np.maximum(c_inj, 0.5) / FUEL_DENSITY
    oil_press = 4.5 * (omega / p.omega_max) * (1.0 + 0.004 * (100.0 - oil))

    return {
        "T_egt": egt, "T_cht": cht, "T_oil": oil, "omega": omega,
        "map_kpa": map_kpa, "fuel_lph": fuel_ls * 3600.0, "oil_press": oil_press,
        "rpm": omega * 60.0 / (2.0 * np.pi),
    }


def _down_ramp(t, target, t_onset=500.0, t_full=1500.0):
    frac = np.clip((t - t_onset) / (t_full - t_onset), 0.0, 1.0)
    return 1.0 - (1.0 - target) * frac


def fault_trajectory(t, fault: str | None, severity: float = 1.0) -> dict:
    """Ground-truth health-parameter trajectories per fault (nominal = 1).

    `severity` in (0, 1] scales the fault depth for the validation sweep.
    """
    n = len(t)
    h = {k: np.ones(n) for k in ("eta_c", "c_inj", "mu_f", "eta_comb")}
    if fault == "cooling_degradation":
        h["eta_c"] = _down_ramp(t, 1.0 - 0.50 * severity)
    elif fault == "injector_restriction":
        h["c_inj"] = _down_ramp(t, 1.0 - 0.30 * severity)
    elif fault == "lubrication_degradation":
        h["mu_f"] = 1.0 + 0.55 * severity * np.clip((t - 500.0) / 1000.0, 0.0, 1.0)
    elif fault == "cylinder_misfire":
        onset, period, duty, depth = 500.0, 3.0, 0.22, 1.0 - 0.55 * severity
        phase = ((t - onset) % period) / period
        h["eta_comb"] = np.where((t >= onset) & (phase < duty), depth, 1.0)
    elif fault == "novel_fault":
        # an unmodelled anomaly: CHT falls below the physics prediction, a
        # direction no known fault signature covers (over-cooling / sensor bias)
        h["eta_c"] = 1.0 + 0.35 * severity * np.clip((t - 500.0) / 1000.0, 0.0, 1.0)
    return h


def simulate(mission: dict, params: EngineParams | None = None,
             fault: str | None = "cooling_degradation", seed: int = 7,
             severity: float = 1.0, noise_scale: float = 1.0, n_cyl: int = 4,
             mismatch: float = 0.0) -> dict:
    """Integrate the plant over the mission; return telemetry + ground truth.

    `mismatch` (default 0) injects a benign, smooth operating-point coupling that
    the grey-box steady-state map does not model — a mild extra CHT/oil warming at
    high throttle and altitude. It is off for every standard run; the neural
    coupling demo turns it on to have a real, healthy model gap to correct.
    """
    p = params or EngineParams()
    rng = np.random.default_rng(seed)
    t = mission["t"]
    dt = mission["dt"]
    n = len(t)
    ns = noise_scale

    # ground-truth health trajectories
    H = fault_trajectory(t, fault, severity)

    states = ["T_egt", "T_cht", "T_oil", "omega"]
    a = {s: np.exp(-dt / p.tau[s]) for s in states}

    x = {s: None for s in states}
    out = {k: np.zeros(n) for k in
           ["rpm", "T_cht", "T_egt", "T_oil", "oil_press", "map_kpa", "fuel_lph"]}
    n_cyl = int(max(1, n_cyl))
    cht_cyl = np.zeros((n, n_cyl))
    drift_col = min(1, n_cyl - 1)   # the one sensor that carries a drift bias
    sensor_bias = (12.0 * np.clip((t - 500.0) / 1000.0, 0.0, 1.0)
                   if fault == "sensor_drift" else np.zeros(n))
    truth = {"fault": fault, "eta_c": H["eta_c"], "c_inj": H["c_inj"],
             "mu_f": H["mu_f"], "eta_comb": H["eta_comb"], "sensor_bias": sensor_bias}

    for k in range(n):
        health = {"eta_c": H["eta_c"][k], "c_inj": H["c_inj"][k],
                  "mu_f": H["mu_f"][k], "eta_comb": H["eta_comb"][k]}
        ss = steady_state(p, mission["throttle"][k], mission["altitude"][k],
                          mission["airspeed"][k], mission["dT_amb"][k], health)
        for s in states:
            x[s] = ss[s] if x[s] is None else a[s] * x[s] + (1 - a[s]) * ss[s]

        rpm = x["omega"] * 60.0 / (2.0 * np.pi)
        out["rpm"][k] = rpm + rng.normal(0, 5 * ns)
        # benign unmodelled coupling (off unless mismatch>0): extra warming that
        # grows smoothly with throttle^2 and altitude — not in the twin's map
        thr_k = mission["throttle"][k]
        altk = mission["altitude"][k] / 1000.0
        mm_cht = mismatch * 5.0 * thr_k * thr_k * np.tanh(altk / 6.0)
        mm_oil = mismatch * 2.0 * thr_k * np.tanh(altk / 6.0)
        # per-cylinder CHT sensors; a drifting sensor biases only one
        base = x["T_cht"] + mm_cht
        for c in range(n_cyl):
            cht_cyl[k, c] = base + (sensor_bias[k] if c == drift_col else 0.0) + rng.normal(0, 1.2 * ns)
        out["T_cht"][k] = float(np.median(cht_cyl[k]))   # robust to one bad sensor
        out["T_egt"][k] = x["T_egt"] + rng.normal(0, 4.0 * ns)
        out["T_oil"][k] = x["T_oil"] + mm_oil + rng.normal(0, 1.0 * ns)
        out["oil_press"][k] = ss["oil_press"] + rng.normal(0, 0.03 * ns)
        out["map_kpa"][k] = ss["map_kpa"] + rng.normal(0, 0.4 * ns)
        out["fuel_lph"][k] = ss["fuel_lph"] + rng.normal(0, 0.15 * ns)

    out["cht_cyl"] = cht_cyl
    for c in range(4):
        out[f"cht{c + 1}"] = cht_cyl[:, c % n_cyl]   # 4 named channels for back-compat

    return {"t": t, "dt": dt, "params": p, "telemetry": out,
            "truth": truth, "mission": mission}
