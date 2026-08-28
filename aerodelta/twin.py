"""Dual-path twin: open-loop healthy mirror + noise-sized Kalman observer (§2.2).

- Mirror (K=0): pure physics from inputs -> uncorrupted residual for display /
  diagnosis. Never chases the fault.
- Observer (noise-sized K): rejects benign nuisance -> whitened innovation for
  detection. On a confirmed anomaly the gain is frozen (K->0) so the observer
  cannot null the growing fault. Freeze is reversible and driven from outside.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .plant import EngineParams, nominal_health, steady_state

CHANNELS = ["T_egt", "T_cht", "T_oil"]


@dataclass
class TwinConfig:
    q: dict = field(default_factory=lambda: {"T_egt": 0.5, "T_cht": 0.10, "T_oil": 0.05})
    r: dict = field(default_factory=lambda: {"T_egt": 16.0, "T_cht": 1.44, "T_oil": 1.0})


class DualPathTwin:
    """One temporal stepper producing mirror prediction and whitened innovation."""

    def __init__(self, params: EngineParams, cfg: TwinConfig | None = None):
        self.p = params
        self.cfg = cfg or TwinConfig()
        self._init = False

    def _steady(self, u):
        return steady_state(self.p, u["throttle"], u["altitude"], u["airspeed"],
                            u["dT_amb"], nominal_health())

    def reset(self, u0):
        ss = self._steady(u0)
        self.a = {s: np.exp(-u0["dt"] / self.p.tau[s]) for s in CHANNELS}
        self.x_mirror = {s: ss[s] for s in CHANNELS}
        self.x_hat = {s: ss[s] for s in CHANNELS}
        self.P = {s: self.cfg.r[s] for s in CHANNELS}
        self._init = True

    def step(self, u, y, frozen: bool = False) -> dict:
        """Advance one sample. `y` maps channel -> measured value."""
        if not self._init:
            self.reset(u)
        ss = self._steady(u)
        e, z, mirror, resid = {}, {}, {}, {}
        for s in CHANNELS:
            a = self.a[s]
            # open-loop mirror
            self.x_mirror[s] = a * self.x_mirror[s] + (1 - a) * ss[s]
            mirror[s] = self.x_mirror[s]
            resid[s] = y[s] - self.x_mirror[s]
            # observer predict
            x_pred = a * self.x_hat[s] + (1 - a) * ss[s]
            P_pred = a * a * self.P[s] + self.cfg.q[s]
            innov = y[s] - x_pred
            S = P_pred + self.cfg.r[s]
            if frozen:
                self.x_hat[s], self.P[s] = x_pred, P_pred      # gain frozen K=0
            else:
                K = P_pred / S
                self.x_hat[s] = x_pred + K * innov
                self.P[s] = (1.0 - K) * P_pred
            e[s] = innov
            z[s] = innov / np.sqrt(S)
        return {"mirror": mirror, "residual": resid, "innovation": e,
                "z": z, "z_vec": np.array([z[s] for s in CHANNELS]),
                "r_vec": np.array([resid[s] for s in CHANNELS])}


def measured_channels(telemetry: dict, k: int) -> dict:
    """Extract the twin's measured channel values at index k."""
    return {"T_egt": telemetry["T_egt"][k], "T_cht": telemetry["T_cht"][k],
            "T_oil": telemetry["T_oil"][k]}
