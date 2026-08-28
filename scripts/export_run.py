"""Export all fault scenarios to JSON the UI plays back (no live server needed)."""

from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from aerodelta.serialize import FAULTS, build_payload  # noqa: E402


def main() -> int:
    out_dir = ROOT / "ui" / "public"
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = []
    for fault, label in FAULTS.items():
        payload = build_payload(fault)
        m = payload["meta"]
        (out_dir / f"run_{fault}.json").write_text(
            json.dumps(payload, separators=(",", ":")), encoding="utf-8")
        manifest.append({
            "id": fault,
            "label": label,
            "dominant": m["dominant"],
            "detect_t": m["detect_t"],
            "lead_time": m["lead_time"],
            "eligible": m["eligible"],
            "rul_p50": (m["rul"] or {}).get("rul_p50") if m["rul"] else None,
        })
        print(f"[ok] run_{fault}.json  detect@{m['detect_t']}  lead={m['lead_time']}")

    (out_dir / "run_index.json").write_text(
        json.dumps({"scenarios": manifest, "default": "cooling_degradation"},
                   separators=(",", ":")), encoding="utf-8")
    (out_dir / "run.json").write_text(
        (out_dir / "run_cooling_degradation.json").read_text(encoding="utf-8"),
        encoding="utf-8")
    print(f"[ok] run_index.json  ({len(manifest)} scenarios)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
