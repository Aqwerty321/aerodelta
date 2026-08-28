"""ISA troposphere atmosphere model (§3 of the physics spec)."""

from __future__ import annotations

import numpy as np

R_AIR = 287.05          # J/kg/K
T0 = 288.15             # K, sea-level standard temperature
LAPSE = 6.5e-3          # K/m
P0_KPA = 101.325        # kPa, sea-level standard pressure
RHO0 = P0_KPA * 1e3 / (R_AIR * T0)


def isa(altitude_m, dT_amb: float = 0.0):
    """Return (T[K], p[kPa], rho[kg/m^3]) at altitude with a hot/cold-day offset."""
    alt = np.asarray(altitude_m, dtype=float)
    T = T0 - LAPSE * alt + dT_amb
    p = P0_KPA * ((T0 - LAPSE * alt) / T0) ** 5.256
    rho = (p * 1e3) / (R_AIR * T)
    return T, p, rho


def density_ratio(altitude_m, dT_amb: float = 0.0):
    _, _, rho = isa(altitude_m, dT_amb)
    return rho / RHO0


def to_celsius(T_kelvin):
    return T_kelvin - 273.15
