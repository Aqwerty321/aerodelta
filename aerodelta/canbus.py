"""CAN wire codec for the engine telemetry, keyed to config/engine.dbc.

This is the real ingestion path the twin would see on an aircraft: the ECU
publishes signals as CAN frames, the ground station decodes them. We use
cantools for the DBC-driven encode/decode and python-can's in-memory `virtual`
bus for a HIL-lite loop -- no kernel vcan, no privileges.
"""

from __future__ import annotations

import hashlib
import pathlib

import cantools
import numpy as np

from .atmosphere import isa, to_celsius

DBC_PATH = pathlib.Path(__file__).resolve().parent.parent / "config" / "engine.dbc"


def load_db(path=DBC_PATH):
    return cantools.database.load_file(str(path))


def dbc_hash(path=DBC_PATH) -> int:
    """Stable 32-bit hash of the DBC, carried in QUALITY.DBC_HASH for integrity."""
    return int(hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest(), 16) & 0xFFFFFFFF


def _clip(v, lo, hi):
    return float(np.clip(v, lo, hi))


def telemetry_frames(db, tele, mission, k, seq, dbc_h):
    """Encode one telemetry sample into the seven CAN frames (as (id, bytes))."""
    cyl = tele["cht_cyl"][k] if "cht_cyl" in tele else [tele["T_cht"][k]] * 4
    cyl = list(cyl) + [tele["T_cht"][k]] * (4 - len(cyl))
    egt = tele["T_egt"][k]
    alt = float(mission["altitude"][k])
    oat = to_celsius(isa(alt, mission["dT_amb"][k])[0])
    rows = {
        "ENGINE_SPEED": {"RPM": _clip(tele["rpm"][k], 0, 7000),
                         "THROTTLE": _clip(mission["throttle"][k] * 100.0, 0, 100),
                         "MAP": _clip(tele["map_kpa"][k], 0, 120)},
        "CYL_HEAD_TEMP": {f"CHT{i + 1}": _clip(cyl[i], -40, 300) for i in range(4)},
        "EXH_GAS_TEMP": {f"EGT{i + 1}": _clip(egt, 0, 1200) for i in range(4)},
        "OIL_SYSTEM": {"OIL_TEMP": _clip(tele["T_oil"][k], -40, 200),
                       "OIL_PRESS": _clip(tele["oil_press"][k], 0, 10)},
        "FUEL_ELEC": {"FUEL_FLOW": _clip(tele["fuel_lph"][k], 0, 50),
                      "BUS_VOLT": 13.8, "VIB_FEAT": 0.5},
        "ENVIRONMENT": {"ALTITUDE": _clip(alt, -500, 8000),
                        "AIRSPEED": _clip(mission["airspeed"][k], 0, 100),
                        "OAT": _clip(oat, -60, 60)},
        "QUALITY": {"SEQ": seq & 0xFFFF, "QUAL_FLAGS": 0, "DBC_HASH": dbc_h},
    }
    frames = []
    for name, sig in rows.items():
        m = db.get_message_by_name(name)
        frames.append((m.frame_id, m.encode(sig)))
    return frames


def decode_sample(db, frames: dict) -> dict:
    """Decode a full set of frames (id -> data) back into signal values."""
    out = {}
    for fid, data in frames.items():
        out.update(db.decode_message(fid, data))
    return out


def sample_to_twin_input(dec: dict):
    """Rebuild the twin's measured channels + operating point from decoded signals."""
    cht = float(np.median([dec[f"CHT{i + 1}"] for i in range(4)]))   # median-reject, as onboard
    egt = float(np.mean([dec[f"EGT{i + 1}"] for i in range(4)]))
    alt = float(dec["ALTITUDE"])
    dT = float(dec["OAT"] - to_celsius(isa(alt, 0.0)[0]))            # recover ISA deviation
    y = {"T_egt": egt, "T_cht": cht, "T_oil": float(dec["OIL_TEMP"])}
    u = {"throttle": float(dec["THROTTLE"]) / 100.0, "altitude": alt,
         "airspeed": float(dec["AIRSPEED"]), "dT_amb": dT}
    return y, u
