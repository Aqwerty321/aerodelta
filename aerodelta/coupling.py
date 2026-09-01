"""Bounded, on-demand neural coupling for the grey-box twin (a UDE augmentation).

The twin's mirror is a certified contraction. This adds a learned residual
correction g(x, u) -- a Universal-Differential-Equation term -- that sharpens the
physics in benign, unmodelled operating regimes. Two guarantees keep it safe:

  * output bound:  |g|_channel <= bound  (tanh scaled by `bound`), so the
    correction reshapes the healthy baseline by at most `bound` degrees and
    cannot absorb a fault whose signature exceeds it.
  * contraction:   g is spectrally constrained, so its state-Jacobian stays
    small enough that  a_s + (1 - a_s) * L_g,s < 1  per channel (certified
    numerically), i.e. the augmented twin is still a contraction.

It runs on-demand: a whiteness gate in the twin keeps it at zero while the
innovation is white, and only engages where persistent unmodelled structure
appears.
"""

from __future__ import annotations

import numpy as np
import torch
from torch import nn

CH = ["T_egt", "T_cht", "T_oil"]
IN_DIM = 6  # [mirror_egt, mirror_cht, mirror_oil, throttle, altitude_km, dT_amb]


class BoundedCoupling(nn.Module):
    def __init__(self, hidden: int = 16, bound=(4.0, 1.5, 1.0)):
        super().__init__()
        sn = nn.utils.parametrizations.spectral_norm
        self.fc1 = sn(nn.Linear(IN_DIM, hidden))
        self.fc2 = sn(nn.Linear(hidden, 3))
        self.register_buffer("x_mean", torch.zeros(IN_DIM))
        self.register_buffer("x_std", torch.ones(IN_DIM))
        self.register_buffer("bound", torch.tensor(bound, dtype=torch.float32))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        xn = (x - self.x_mean) / self.x_std
        h = torch.tanh(self.fc1(xn))
        return self.bound * torch.tanh(self.fc2(h))

    @torch.no_grad()
    def set_norm(self, mean, std):
        self.x_mean.copy_(torch.as_tensor(mean, dtype=torch.float32))
        self.x_std.copy_(torch.as_tensor(std, dtype=torch.float32).clamp_min(1e-6))

    @torch.no_grad()
    def predict(self, vec) -> np.ndarray:
        x = torch.as_tensor(vec, dtype=torch.float32).view(1, -1)
        return self.forward(x).view(-1).numpy()

    def lipschitz_state(self, X) -> np.ndarray:
        """Certify max row-sum ||d g_s / d x_state||_1 over sample inputs X (n, IN_DIM).

        The first three inputs are the mirror states; the sup-norm contraction
        condition needs the L1 row-sum of the output Jacobian over that block.
        """
        X = torch.as_tensor(X, dtype=torch.float32).clone().requires_grad_(True)
        g = self.forward(X)
        rows = np.zeros(3)
        for s in range(3):
            grad = torch.autograd.grad(g[:, s].sum(), X, retain_graph=True)[0]
            rows[s] = grad[:, 0:3].abs().sum(dim=1).max().item()
        return rows

    def save(self, path):
        torch.save({"state": self.state_dict(), "bound": self.bound.tolist()}, path)

    @classmethod
    def load(cls, path):
        blob = torch.load(path, map_location="cpu", weights_only=False)
        m = cls(bound=tuple(blob["bound"]))
        m.load_state_dict(blob["state"])
        m.eval()
        return m
