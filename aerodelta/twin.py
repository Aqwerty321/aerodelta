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
    """One temporal stepper producing mirror prediction and whitened innovation.

    An optional `coupling` (a bounded neural UDE term) sharpens the physics mirror
    in benign unmodelled regimes. It engages on-demand through a whiteness gate:
    while the innovation looks white the gate is zero and the twin is pure physics.
    """

    def __init__(self, params: EngineParams, cfg: TwinConfig | None = None, coupling=None):
        self.p = params
        self.cfg = cfg or TwinConfig()
        self.coupling = coupling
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
        self._r_prev = {s: 0.0 for s in CHANNELS}
        # start engaged and withdraw where the residual proves white (on-demand)
        self._persist = 1.0
        self.gate = 1.0
        self._init = True

    def step(self, u, y, frozen: bool = False) -> dict:
        """Advance one sample. `y` maps channel -> measured value."""
        if not self._init:
            self.reset(u)
        ss = self._steady(u)

        # phase 1: open-loop physics mirror for every channel
        for s in CHANNELS:
            a = self.a[s]
            self.x_mirror[s] = a * self.x_mirror[s] + (1 - a) * ss[s]
        mirror = {s: self.x_mirror[s] for s in CHANNELS}

        # phase 2: on-demand bounded neural coupling (only if attached)
        corr = {s: 0.0 for s in CHANNELS}
        if self.coupling is not None:
            g = self.coupling.predict([mirror["T_egt"], mirror["T_cht"], mirror["T_oil"],
                                       u["throttle"], u["altitude"] / 1000.0, u["dT_amb"]])
            for i, s in enumerate(CHANNELS):
                corr[s] = self.gate * float(g[i])
                mirror[s] = self.x_mirror[s] + corr[s]

        # phase 3: residual, observer update, whitened innovation
        e, z, resid = {}, {}, {}
        same_sign = []
        for s in CHANNELS:
            a = self.a[s]
            resid[s] = y[s] - mirror[s]
            x_pred = a * self.x_hat[s] + (1 - a) * (ss[s] + corr[s])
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
            # gate watches the OPEN-LOOP mirror residual (carries the model gap);
            # the observer already whitens its own innovation, so it would hide it
            raw = y[s] - self.x_mirror[s]
            same_sign.append(1.0 if raw * self._r_prev[s] > 0 else 0.0)
            self._r_prev[s] = raw

        # whiteness gate for the NEXT step: persistent same-sign residual ->
        # residual is not white -> engage the coupling; white noise -> stay off
        self._persist = 0.8 * self._persist + 0.2 * float(np.mean(same_sign))
        self.gate = float(np.clip((self._persist - 0.55) / 0.2, 0.0, 1.0))

        return {"mirror": mirror, "residual": resid, "innovation": e,
                "z": z, "z_vec": np.array([z[s] for s in CHANNELS]),
                "r_vec": np.array([resid[s] for s in CHANNELS]),
                "gate": self.gate, "corr": np.array([corr[s] for s in CHANNELS])}


def measured_channels(telemetry: dict, k: int) -> dict:
    """Extract the twin's measured channel values at index k."""
    return {"T_egt": telemetry["T_egt"][k], "T_cht": telemetry["T_cht"][k],
            "T_oil": telemetry["T_oil"][k]}
