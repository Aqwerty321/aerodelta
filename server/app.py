"""AeroΔ live API — REST runs + WebSocket telemetry stream.

    uv run uvicorn server.app:app --host 127.0.0.1 --port 8008

REST:
    GET /api/health
    GET /api/scenarios            -> scenario manifest
    GET /api/profiles            -> UAV presets
    GET /api/run/{fault}          -> full playback payload (meta + series)
    POST /api/run                 -> playback payload for a posted UAV profile
WS:
    /api/stream/{fault}?speed=N   -> {type:meta} then {type:frame} per sample, {type:end}
"""

from __future__ import annotations

import asyncio
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fastapi import FastAPI, WebSocket, WebSocketDisconnect  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from pydantic import BaseModel  # noqa: E402

from aerodelta.autocal import autocal_demo  # noqa: E402
from aerodelta.profiles import DEFAULT_PROFILE, PRESETS  # noqa: E402
from aerodelta.serialize import FAULTS, build_payload, manifest  # noqa: E402


class RunRequest(BaseModel):
    fault: str = "cooling_degradation"
    profile: dict | None = None

app = FastAPI(title="AeroDelta API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/api/scenarios")
def scenarios() -> dict:
    return manifest()


@app.get("/api/profiles")
def profiles() -> dict:
    return {"presets": PRESETS, "default": DEFAULT_PROFILE}


@app.get("/api/run/{fault}")
def run(fault: str) -> dict:
    if fault not in FAULTS:
        return {"error": "unknown fault"}
    return build_payload(fault)


@app.post("/api/run")
def run_profile(req: RunRequest) -> dict:
    if req.fault not in FAULTS:
        return {"error": "unknown fault"}
    return build_payload(req.fault, req.profile)


@app.post("/api/autocal")
def autocal(req: RunRequest) -> dict:
    """Identify a UAV profile from a simulated healthy flight on `req.profile`."""
    return autocal_demo(req.profile)


@app.websocket("/api/stream/{fault}")
async def stream(ws: WebSocket, fault: str, speed: int = 20, profile: str | None = None) -> None:
    await ws.accept()
    if fault not in FAULTS:
        await ws.send_json({"type": "error", "msg": "unknown fault"})
        await ws.close()
        return
    prof = None
    if profile:
        try:
            prof = json.loads(profile)
        except (ValueError, TypeError):
            prof = None
    payload = build_payload(fault, prof)
    await ws.send_json({"type": "meta", "meta": payload["meta"]})
    series = payload["series"]
    n = payload["meta"]["n"]
    keys = list(series.keys())
    delay = 1.0 / max(speed, 1)
    try:
        for i in range(n):
            await ws.send_json({"type": "frame", "i": i, "frame": {k: series[k][i] for k in keys}})
            await asyncio.sleep(delay)
        await ws.send_json({"type": "end"})
        await ws.close()
    except WebSocketDisconnect:
        return
