"""Mission profile generator — exogenous inputs u(t) the twin is conditioned on."""

from __future__ import annotations

import numpy as np


def cruise_climb_18000ft(duration_s: float = 1800.0, dt: float = 0.05,
                         dT_amb: float = 8.0) -> dict:
    """Idle warm-up -> climb -> cruise at 18,000 ft (5486 m) on a hot day.

    Returns arrays over time for altitude, throttle, airspeed and the ambient
    temperature offset. These are the only inputs the twin sees.
    """
    t = np.arange(0.0, duration_s, dt)
    alt = np.interp(t, [0, 120, duration_s], [4900, 5486, 5486])
    throttle = np.interp(t, [0, 60, 150, duration_s],
                         [0.55, 0.72, 0.75, 0.75])
    airspeed = np.interp(t, [0, 150, duration_s], [46, 52, 52])
    return {
        "t": t,
        "dt": dt,
        "altitude": alt,
        "throttle": throttle,
        "airspeed": airspeed,
        "dT_amb": np.full_like(t, dT_amb),
    }
