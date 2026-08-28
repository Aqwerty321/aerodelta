"""Minimal 2-D Fourier Neural Operator (plain PyTorch, PhysicsNeMo-portable).

Same architecture family as PhysicsNeMo's FNO: spectral convolutions that learn a
mapping between function spaces (eta field -> temperature field). No framework,
trains in seconds on CPU.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class SpectralConv2d(nn.Module):
    def __init__(self, in_ch: int, out_ch: int, m1: int, m2: int):
        super().__init__()
        self.m1, self.m2 = m1, m2
        scale = 1.0 / (in_ch * out_ch)
        self.w1 = nn.Parameter(scale * torch.rand(in_ch, out_ch, m1, m2, dtype=torch.cfloat))
        self.w2 = nn.Parameter(scale * torch.rand(in_ch, out_ch, m1, m2, dtype=torch.cfloat))

    @staticmethod
    def _mul(a, b):
        return torch.einsum("bixy,ioxy->boxy", a, b)

    def forward(self, x):
        B, C, H, W = x.shape
        xft = torch.fft.rfft2(x)
        out = torch.zeros(B, self.w1.shape[1], H, W // 2 + 1, dtype=torch.cfloat, device=x.device)
        out[:, :, : self.m1, : self.m2] = self._mul(xft[:, :, : self.m1, : self.m2], self.w1)
        out[:, :, -self.m1 :, : self.m2] = self._mul(xft[:, :, -self.m1 :, : self.m2], self.w2)
        return torch.fft.irfft2(out, s=(H, W))


class FNO2d(nn.Module):
    def __init__(self, modes: int = 12, width: int = 24, in_ch: int = 3, layers: int = 4):
        super().__init__()
        self.fc0 = nn.Linear(in_ch, width)
        self.spec = nn.ModuleList([SpectralConv2d(width, width, modes, modes) for _ in range(layers)])
        self.pw = nn.ModuleList([nn.Conv2d(width, width, 1) for _ in range(layers)])
        self.fc1 = nn.Linear(width, 128)
        self.fc2 = nn.Linear(128, 1)

    def forward(self, x):  # x: (B, H, W, in_ch)
        x = self.fc0(x).permute(0, 3, 1, 2)  # (B, width, H, W)
        for s, w in zip(self.spec, self.pw):
            x = F.gelu(s(x) + w(x))
        x = x.permute(0, 2, 3, 1)  # (B, H, W, width)
        x = F.gelu(self.fc1(x))
        return self.fc2(x).squeeze(-1)  # (B, H, W)


def grid_coords(n: int) -> torch.Tensor:
    """(H, W, 2) normalized coordinate channels for the operator input."""
    ys, xs = torch.meshgrid(torch.linspace(0, 1, n), torch.linspace(0, 1, n), indexing="ij")
    return torch.stack([xs, ys], dim=-1)


def assemble_input(eta: torch.Tensor) -> torch.Tensor:
    """(B, H, W) eta -> (B, H, W, 3) with coordinate channels."""
    B, H, W = eta.shape
    coords = grid_coords(H).unsqueeze(0).expand(B, -1, -1, -1)
    return torch.cat([eta.unsqueeze(-1), coords], dim=-1)
