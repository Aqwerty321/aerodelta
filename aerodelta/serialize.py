"""Reusable serialization: build the UI playback payload for a scenario.

Shared by the offline exporter (scripts/export_run.py) and the live API
(server/app.py) so REST/WS and file export return identical shapes.
"""

from __future__ import annotations

import numpy as np

from .pipeline import run_scenario

FAULTS = {
    "cooling_degradation": "Cooling degradation",
    "injector_restriction": "Injector restriction",
    "lubrication_degradation": "Lubrication loss",
    "cylinder_misfire": "Cylinder misfire",
    "sensor_drift": "Sensor drift",
    "novel_fault": "Unknown anomaly",
}

SCENARIOS = [
    {"id": "cooling_degradation", "label": "Cooling degradation", "dominant": "cht", "eligible": True},
    {"id": "injector_restriction", "label": "Injector restriction", "dominant": "egt", "eligible": True},
    {"id": "lubrication_degradation", "label": "Lubrication loss", "dominant": "oil", "eligible": True},
    {"id": "cylinder_misfire", "label": "Cylinder misfire", "dominant": "egt", "eligible": False},
    {"id": "sensor_drift", "label": "Sensor drift", "dominant": "cht", "eligible": False},
    {"id": "novel_fault", "label": "Unknown anomaly", "dominant": "cht", "eligible": False},
]


def manifest() -> dict:
    return {"scenarios": SCENARIOS, "default": "cooling_degradation"}


def _clean(o):
    if isinstance(o, dict):
        return {k: _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def _health_true(fault: str, truth: dict) -> np.ndarray:
    if fault == "cooling_degradation":
        return truth["eta_c"]
    if fault == "injector_restriction":
        return truth["c_inj"]
    if fault == "lubrication_degradation":
        return 2.0 - truth["mu_f"]
    return truth["eta_comb"]


def build_payload(fault: str, profile: dict | None = None) -> dict:
    """Full playback payload (meta + downsampled series) for one scenario."""
    r = run_scenario(fault, profile=profile)
    t, dt = r["t"], r["dt"]
    mission = r["mission"]
    tele = r["telemetry"]
    stride = max(int(round(1.0 / dt)), 1)
    idx = np.arange(0, len(t), stride)

    def ds(a):
        return [round(float(x), 3) for x in np.asarray(a)[idx]]

    cusum_capped = np.minimum(r["cusum"], 6.0 * r["cusum_cfg"]["h_fire"])

    def at(i):
        return float(t[i]) if i is not None and i >= 0 else None

    return {
        "meta": _clean({
            "fault": fault,
            "label": FAULTS[fault],
            "dominant": r["dominant"],
            "h_fail": r["h_fail"],
            "eligible": r["eligible"],
            "dt": dt,
            "n": int(len(idx)),
            "redline": r["redline"],
            "n_cyl": r["n_cyl"],
            "detect_t": at(r["det_idx"]),
            "iso_t": at(r["iso_idx"]),
            "redline_t": at(r["red_idx"]),
            "eval_t": at(r["eval_idx"]),
            "lead_time": r["lead_time"],
            "cusum_fire": r["cusum_cfg"]["h_fire"],
            "sensor_channel": r["sensor_channel"],
            "diagnosis": r["diagnosis"],
            "rul": r["rul"],
            "profile": profile,
        }),
        "series": {
            "t": ds(t),
            "throttle": ds(mission["throttle"] * 100.0),
            "altitude_ft": ds(mission["altitude"] * 3.28084),
            "cht_obs": ds(tele["T_cht"]),
            "cht_mirror": ds(r["mirror_cht"]),
            "cht1": ds(tele["cht1"]),
            "cht2": ds(tele["cht2"]),
            "cht3": ds(tele["cht3"]),
            "cht4": ds(tele["cht4"]),
            "cht_cyl": [ds(tele["cht_cyl"][:, c]) for c in range(r["n_cyl"])],
            "egt_obs": ds(tele["T_egt"]),
            "egt_mirror": ds(r["mirror_egt"]),
            "oil_obs": ds(tele["T_oil"]),
            "oil_mirror": ds(r["mirror_oil"]),
            "oil_press": ds(tele["oil_press"]),
            "rpm": ds(tele["rpm"]),
            "z_norm": ds(r["z_norm"]),
            "cusum": ds(cusum_capped),
            "health_true": ds(_health_true(fault, r["truth"])),
            "health_idx": ds(r["health_idx"]),
        },
    }
