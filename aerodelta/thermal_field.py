"""2-D cylinder-head thermal field: the one genuinely-PDE subsystem.

Steady heat conduction over a cylinder-head cross-section with a distributed,
spatially-varying cooling-effectiveness field eta(x,y). A localized drop in eta
(a fouled coolant passage / baffle failure) produces a resolved hot-spot. We
generate (eta -> T) pairs with a finite-difference solver; a Fourier Neural
Operator (fno.py) learns that field->field map so inference is instant.
"""

from __future__ import annotations

import numpy as np

GRID = 32


def heat_load(n: int = GRID) -> np.ndarray:
    """Combustion heat input — a hot core over the cylinder head."""
    y, x = np.mgrid[0:n, 0:n] / (n - 1)
    q = np.exp(-(((x - 0.5) ** 2 + (y - 0.5) ** 2) / (2 * 0.18 ** 2)))
    return 4.0 * q


def solve_thermal(eta: np.ndarray, q: np.ndarray, t_cool: float = 0.0,
                  hc: float = 0.6, iters: int = 400) -> np.ndarray:
    """Jacobi relaxation of steady heat with distributed cooling sink eta*hc."""
    n = eta.shape[0]
    T = np.zeros((n, n))
    for _ in range(iters):
        Tn = T.copy()
        Tn[1:-1, 1:-1] = (
            T[:-2, 1:-1] + T[2:, 1:-1] + T[1:-1, :-2] + T[1:-1, 2:]
            + q[1:-1, 1:-1] + eta[1:-1, 1:-1] * hc * t_cool
        ) / (4.0 + eta[1:-1, 1:-1] * hc)
        Tn[0, :] = Tn[1, :]; Tn[-1, :] = Tn[-2, :]
        Tn[:, 0] = Tn[:, 1]; Tn[:, -1] = Tn[:, -2]
        T = Tn
    return T


def random_eta(rng: np.random.Generator, n: int = GRID) -> np.ndarray:
    """Healthy field (=1) with a few random localized cooling deficits."""
    eta = np.ones((n, n))
    y, x = np.mgrid[0:n, 0:n] / (n - 1)
    for _ in range(int(rng.integers(1, 4))):
        cx, cy = rng.uniform(0.15, 0.85, 2)
        s = rng.uniform(0.08, 0.22)
        depth = rng.uniform(0.3, 0.9)
        eta -= depth * np.exp(-(((x - cx) ** 2 + (y - cy) ** 2) / (2 * s ** 2)))
    return np.clip(eta, 0.15, 1.0)


def mission_eta(h_eta: float, n: int = GRID) -> np.ndarray:
    """Cooling-effectiveness field for a scalar health level (baffle region)."""
    y, x = np.mgrid[0:n, 0:n] / (n - 1)
    region = np.exp(-(((x - 0.66) ** 2 + (y - 0.42) ** 2) / (2 * 0.16 ** 2)))
    eta = 1.0 - (1.0 - h_eta) * region
    return np.clip(eta, 0.15, 1.0)


def make_dataset(n: int = 500, seed: int = 0):
    rng = np.random.default_rng(seed)
    q = heat_load()
    X = np.zeros((n, GRID, GRID), dtype=np.float32)
    Y = np.zeros((n, GRID, GRID), dtype=np.float32)
    for i in range(n):
        eta = random_eta(rng)
        X[i] = eta
        Y[i] = solve_thermal(eta, q)
    return X, Y, q
