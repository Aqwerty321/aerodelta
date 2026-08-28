"""CUSUM detector on the whitened innovation, with hysteresis (§2.3)."""

from __future__ import annotations

import numpy as np


class Cusum:
    """Two-sided persistence test on ||z||^2 ~ chi-square(dof).

    Fires when the accumulated excess exceeds `h_fire`; clears below `h_clear`.
    Hysteresis prevents chatter of the downstream gain-freeze.
    """

    def __init__(self, kappa: float = 4.0, h_fire: float = 40.0,
                 h_clear: float = 8.0):
        self.kappa = kappa
        self.h_fire = h_fire
        self.h_clear = h_clear
        self.reset()

    def reset(self):
        self.g = 0.0
        self.fired = False

    def step(self, z_vec: np.ndarray) -> dict:
        stat = float(np.dot(z_vec, z_vec))
        self.g = max(0.0, self.g + stat - self.kappa)
        if self.g > self.h_fire:
            self.fired = True
        elif self.g < self.h_clear:
            self.fired = False
        return {"g": self.g, "fired": self.fired, "stat": stat}
