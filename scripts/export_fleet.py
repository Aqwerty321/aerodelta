"""Fleet digital thread: a snapshot of many tails at different lifecycle stages.

    uv run scripts/export_fleet.py

Each tail runs the same twin on its own platform + developing condition, sampled
at a different point along its mission (its "age"), so the fleet view shows a
realistic spread from freshly-synced to return-to-base. Threads each tail from
its as-built profile through its current health to its predicted RUL and the
maintenance action it implies.

Writes ui/public/fleet.json.
"""

from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from aerodelta.pipeline import run_scenario                   # noqa: E402
from aerodelta.profiles import PRESETS                        # noqa: E402

MALE, TAC, HALE = PRESETS[0], PRESETS[1], PRESETS[2]
DOM_IDX = {"egt": 0, "cht": 1, "oil": 2}
LABELS = {
    None: "Healthy", "cooling_degradation": "Cooling degradation",
    "injector_restriction": "Injector restriction", "lubrication_degradation": "Lubrication loss",
    "cylinder_misfire": "Cylinder misfire", "sensor_drift": "Sensor drift",
    "novel_fault": "Unknown anomaly",
}
ADVISORY = {"nominal": "CONTINUE MISSION", "anomaly": "MONITOR",
            "isolated": "INSPECT ON LANDING", "critical": "RETURN TO BASE"}

# tail, platform, fault, severity, life-fraction (age along mission), airframe hours
ROSTER = [
    ("AD-01", MALE, None, 1.0, 0.30, 2140),
    ("AD-02", MALE, "cooling_degradation", 1.0, 0.46, 1870),
    ("AD-03", MALE, "injector_restriction", 1.0, 0.80, 990),
    ("AD-04", HALE, "lubrication_degradation", 1.0, 0.60, 3120),
    ("AD-05", MALE, "cylinder_misfire", 1.0, 0.80, 1450),
    ("AD-06", TAC, "sensor_drift", 1.0, 0.68, 1205),
    ("AD-07", HALE, "cooling_degradation", 1.0, 0.97, 2760),
    ("AD-08", TAC, None, 1.0, 0.50, 640),
    ("AD-09", MALE, "novel_fault", 1.0, 0.74, 1980),
]


def health_pct(hi: float) -> int:
    return int(round(float(np.clip((hi - 0.4) / 0.6, 0.0, 1.0)) * 100))


def phase_at(run, now: int) -> str:
    if run["red_idx"] >= 0 and now >= run["red_idx"]:
        return "critical"
    if run["iso_idx"] >= 0 and now >= run["iso_idx"]:
        return "isolated"
    if run["det_idx"] >= 0 and now >= run["det_idx"]:
        return "anomaly"
    return "nominal"


def main() -> int:
    tails = []
    for i, (tail, prof, fault, sev, frac, hours) in enumerate(ROSTER):
        run = run_scenario(fault, seed=7 + i, severity=sev, profile=prof)
        t, dt = run["t"], run["dt"]
        n = len(t)
        now = int(frac * (n - 1))
        ph = phase_at(run, now)
        dom = run["dominant"]
        di = DOM_IDX.get(dom, 1)

        # dominant residual thread up to "now", decimated for a sparkline
        rr = run["resid"][:now + 1, di]
        step = max(1, len(rr) // 48)
        spark = [round(float(v), 2) for v in rr[::step][-48:]]

        rul = run["rul"]
        rul_out = None
        if ph in ("anomaly", "isolated", "critical") and rul and not rul.get("suppressed") \
                and run["eval_idx"] >= 0 and now >= run["eval_idx"]:
            elapsed = float(t[now] - t[run["eval_idx"]])
            rem = max(rul["rul_p50"] - elapsed, 0.0)
            rul_out = {"p50_s": round(rem),
                       "lo_s": round(max(rul["rul_p10"] - elapsed, 0.0)),
                       "hi_s": round(max(rul["rul_p90"] - elapsed, 0.0))}

        dx = run.get("diagnosis") or {}
        isolated_fault = dx.get("fault") if ph in ("isolated", "critical") else None
        label = (LABELS.get("novel_fault") if isolated_fault == "unknown_fault"
                 else LABELS.get(fault, "Healthy"))

        tails.append({
            "tail": tail,
            "platform": prof["name"],
            "platform_id": prof["id"],
            "flight_hours": hours,
            "fault": fault or "healthy",
            "fault_label": label,
            "unknown": isolated_fault == "unknown_fault",
            "dominant": dom,
            "status": ph,
            "health": health_pct(run["health_idx"][now]),
            "rul": rul_out,
            "lead_s": round(run["lead_time"]) if run["lead_time"] else None,
            "detect_s": round(float(t[run["det_idx"]]), 0) if run["det_idx"] >= 0 and now >= run["det_idx"] else None,
            "redline_c": run["redline"],
            "advisory": ADVISORY[ph],
            "spark": spark,
            "now_s": round(float(t[now])),
        })

    order = {"critical": 0, "isolated": 1, "anomaly": 2, "nominal": 3}
    tails.sort(key=lambda x: (order[x["status"]], x["health"]))

    counts = {k: sum(1 for x in tails if x["status"] == k) for k in order}
    healths = [x["health"] for x in tails]
    ruls = [x["rul"]["p50_s"] for x in tails if x["rul"] and x["status"] != "critical"]
    summary = {
        "n_tails": len(tails),
        "status_counts": counts,
        "needs_attention": counts["critical"] + counts["isolated"] + counts["anomaly"],
        "grounded": counts["critical"],
        "health_min": min(healths), "health_median": int(np.median(healths)),
        "total_flight_hours": sum(x["flight_hours"] for x in tails),
        "soonest_rul_s": min(ruls) if ruls else None,
    }
    payload = {
        "summary": summary,
        "tails": tails,
        "note": "Each tail is the same contraction-certified twin on its own platform and "
                "developing condition, sampled at a different point along its mission. Health, "
                "RUL and the maintenance action thread from the as-built profile through the "
                "live residual.",
    }
    out = ROOT / "ui" / "public" / "fleet.json"
    out.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    print(f"[ok] {out.relative_to(ROOT)}  ·  {len(tails)} tails  ·  "
          f"{summary['needs_attention']} need attention  ·  {summary['grounded']} grounded")
    for x in tails:
        r = f"{x['rul']['p50_s']}s" if x["rul"] else "--"
        print(f"  {x['tail']}  {x['status']:<9} health {x['health']:3d}%  RUL {r:>6}  {x['platform']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
