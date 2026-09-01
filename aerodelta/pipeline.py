"""End-to-end vertical slice: plant -> dual-path twin -> detect -> diagnose -> prognose."""

from __future__ import annotations

import numpy as np

from . import diagnose, prognose
from .atmosphere import isa, to_celsius
from .detect import Cusum
from .diagnose import CHANNEL_SIGMA
from .mission import cruise_climb_18000ft
from .plant import EngineParams, simulate
from .profiles import clamp_profile, params_from_profile
from .twin import DualPathTwin, measured_channels

CHT_REDLINE = 135.0


def _movavg(x: np.ndarray, w: int) -> np.ndarray:
    if w <= 1:
        return x
    k = np.ones(w)
    num = np.convolve(x, k, mode="same")
    den = np.convolve(np.ones_like(x), k, mode="same")   # edge-correct normalization
    return num / den


FAULT_CFG = {
    "cooling_degradation": {"dominant": "cht", "h_fail": 0.55, "eligible": True},
    "injector_restriction": {"dominant": "egt", "h_fail": 0.70, "eligible": True},
    "lubrication_degradation": {"dominant": "oil", "h_fail": 0.40, "eligible": True},
    "cylinder_misfire": {"dominant": "egt", "h_fail": None, "eligible": False},
    "sensor_drift": {"dominant": "cht", "h_fail": None, "eligible": False},
    "novel_fault": {"dominant": "cht", "h_fail": None, "eligible": False},
}


def _health_index(fault, p, mirror, obs, tamb) -> float:
    """Fault-appropriate physical health index at one step (1 = healthy)."""
    if fault == "cooling_degradation":
        return diagnose.invert_eta_c(mirror["T_cht"], obs["T_cht"], tamb)
    if fault == "injector_restriction":
        return diagnose.invert_c_inj(mirror["T_egt"], obs["T_egt"], p.egt_base, p.k_lean)
    if fault == "lubrication_degradation":
        return diagnose.invert_mu_health(mirror["T_oil"], obs["T_oil"], tamb)
    return 1.0  # misfire / none — event, not wear


def run_scenario(fault: str = "cooling_degradation", duration_s: float = 1800.0,
                 seed: int = 7, severity: float = 1.0, noise_scale: float = 1.0,
                 profile: dict | None = None) -> dict:
    if profile:
        prof = clamp_profile(profile)
        p, redline, alt_ft, n_cyl = params_from_profile(prof), prof["redline_cht"], prof["cruise_alt_ft"], int(prof["n_cyl"])
    else:
        p, redline, alt_ft, n_cyl = EngineParams(), CHT_REDLINE, 18000.0, 4
    mission = cruise_climb_18000ft(duration_s=duration_s, cruise_alt_ft=alt_ft)
    sim = simulate(mission, p, fault=fault, seed=seed, severity=severity,
                   noise_scale=noise_scale, n_cyl=n_cyl)
    tele = sim["telemetry"]
    t, dt = sim["t"], sim["dt"]
    n = len(t)
    cfg = FAULT_CFG.get(fault, {"dominant": "cht", "h_fail": None, "eligible": False})

    twin = DualPathTwin(sim["params"])
    cusum = Cusum()

    z_cht = np.zeros(n); z_norm = np.zeros(n); g = np.zeros(n)
    fired = np.zeros(n, dtype=bool)
    mir = {"T_egt": np.zeros(n), "T_cht": np.zeros(n), "T_oil": np.zeros(n)}
    resid = np.zeros((n, 3)); H = np.zeros(n)

    for k in range(n):
        u = {"throttle": mission["throttle"][k], "altitude": mission["altitude"][k],
             "airspeed": mission["airspeed"][k], "dT_amb": mission["dT_amb"][k],
             "dt": dt}
        y = measured_channels(tele, k)
        out = twin.step(u, y, frozen=cusum.fired)
        z_mir = out["r_vec"] / CHANNEL_SIGMA
        det = cusum.step(z_mir)

        z_cht[k] = z_mir[1]
        z_norm[k] = float(np.linalg.norm(z_mir))
        g[k] = det["g"]; fired[k] = det["fired"]
        for ch in mir:
            mir[ch][k] = out["mirror"][ch]
        resid[k] = out["r_vec"]
        tamb = to_celsius(isa(u["altitude"], u["dT_amb"])[0])
        obs = {"T_egt": tele["T_egt"][k], "T_cht": tele["T_cht"][k], "T_oil": tele["T_oil"][k]}
        mstep = {"T_egt": mir["T_egt"][k], "T_cht": mir["T_cht"][k], "T_oil": mir["T_oil"][k]}
        H[k] = _health_index(fault, p, mstep, obs, tamb)

    H_s = _movavg(H, 100)
    obs_cht = tele["T_cht"]

    det_idx = int(np.argmax(fired)) if fired.any() else -1
    red_hits = np.where(obs_cht > redline)[0]
    red_idx = int(red_hits[0]) if red_hits.size else -1
    lead_time = (red_idx - det_idx) * dt if (det_idx >= 0 and red_idx >= 0) else None

    w = int(10 / dt)
    iso_idx, dx = -1, diagnose.isolate(_window_mean(resid, max(det_idx, 0), w))
    if det_idx >= 0:
        for k in range(det_idx, n, max(int(0.5 / dt), 1)):
            cand = diagnose.isolate(_window_mean(resid, k, w))
            if cand["evidence"]:
                iso_idx, dx = k, cand
                break

    # Sensor analytical redundancy: an outlier CHT sensor vs the robust median is
    # a measurement fault, not engine degradation. When no engine fault is
    # isolated but a sensor drifts, report sensor drift (engine stays nominal).
    chs = tele["cht_cyl"]
    med = np.median(chs, axis=1)
    dev = np.abs(chs - med[:, None])
    sensor_dev = _movavg(dev.max(axis=1), 100)
    s_hits = np.where(sensor_dev > 5.0)[0]
    sensor_det_idx = int(s_hits[0]) if s_hits.size else -1
    sensor_channel = -1
    if sensor_det_idx >= 0:
        sensor_channel = int(np.bincount(np.argmax(dev[sensor_det_idx:], axis=1)).argmax())
    if sensor_det_idx >= 0 and iso_idx < 0:
        det_idx = sensor_det_idx if det_idx < 0 else min(det_idx, sensor_det_idx)
        iso_idx = sensor_det_idx
        dx = {"fault": "sensor_drift", "scores": {}, "evidence": True,
              "residual_norm": float(sensor_dev[sensor_det_idx]),
              "sensor_channel": sensor_channel}

    rul, eval_idx = None, -1
    if cfg["eligible"] and cfg["h_fail"] is not None:
        dev = np.where(H_s < 0.88)[0]
        if dev.size:
            eval_idx = int(dev[0])
            stride = max(int(1.0 / dt), 1)
            lo = max(eval_idx - int(150 / dt), 0)
            rul = prognose.gamma_fpt_rul(t[lo:eval_idx:stride], H_s[lo:eval_idx:stride], H_fail=cfg["h_fail"])
            if rul and not rul.get("suppressed"):
                t_remaining = float(t[-1] - t[eval_idx])
                rul["mission_margin"] = prognose.mission_margin(rul["rul_p10"], t_remaining, t_reserve=300.0)
                rul["t_eval"] = float(t[eval_idx])
                rul["predicted_eol"] = float(t[eval_idx] + rul["rul_p50"])

    return {
        "t": t, "dt": dt, "telemetry": tele, "truth": sim["truth"], "mission": mission,
        "z_cht": z_cht, "z_norm": z_norm, "cusum": g, "fired": fired,
        "mirror_egt": mir["T_egt"], "mirror_cht": mir["T_cht"], "mirror_oil": mir["T_oil"],
        "obs_cht": obs_cht, "resid": resid, "health_idx": H_s, "eta_hat": H_s,
        "det_idx": det_idx, "red_idx": red_idx, "iso_idx": iso_idx, "eval_idx": eval_idx,
        "lead_time": lead_time, "diagnosis": dx, "rul": rul,
        "cusum_cfg": {"h_fire": cusum.h_fire}, "redline": redline, "n_cyl": n_cyl,
        "fault": fault, "dominant": cfg["dominant"], "h_fail": cfg["h_fail"],
        "eligible": cfg["eligible"],
        "sensor_dev": sensor_dev, "sensor_channel": sensor_channel,
        "sensor_det_idx": sensor_det_idx,
    }


def _window_mean(resid: np.ndarray, idx: int, w: int) -> np.ndarray:
    lo = max(idx, 0); hi = min(idx + w, len(resid))
    return resid[lo:hi].mean(axis=0)
