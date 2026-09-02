"""Fill the official SIH idea template with AeroΔ content (compliant submission).

    uv run tools/build_sih_pptx.py

The internal round requires the provided SIH template: its light theme, fixed
section headings, branding and team-name ovals are kept untouched. This only
fills the content boxes with point-based text, adds the technical-approach
flowchart on slide 3, and trims to six slides. Open the result and Save As PDF
before submitting, and fill the Team ID / Team Name on the title slide.
"""

from __future__ import annotations

import pathlib
import struct

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

ROOT = pathlib.Path(__file__).resolve().parent.parent
TPL = ROOT / "SIH2025-IDEA-Presentation-Format.pptx"
OUT = ROOT / "reports" / "AeroDelta_SIH_Idea.pptx"
DIAGRAM = ROOT / "reports" / "figures" / "tech_approach_light.png"

INK = RGBColor(0x22, 0x2B, 0x33)
ACC = RGBColor(0x1F, 0x5E, 0x7C)


def _shape(slide, name):
    for sh in slide.shapes:
        if sh.name == name:
            return sh
    raise KeyError(name)


def _png_size(path):
    with open(path, "rb") as f:
        head = f.read(26)
    return struct.unpack(">II", head[16:24])


def bullets(tf, items, size=13.0):
    """Fill a text box with point-based content: '• bold lead + detail' lines."""
    tf.word_wrap = True
    tf.clear()
    for i, (lead, rest) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(5)
        b = p.add_run(); b.text = "•  " + lead
        b.font.size = Pt(size); b.font.bold = True; b.font.color.rgb = ACC
        r = p.add_run(); r.text = rest
        r.font.size = Pt(size); r.font.color.rgb = INK


def fields(tf, rows, size=13.5):
    tf.word_wrap = True
    tf.clear()
    for i, (label, val) in enumerate(rows):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(7)
        b = p.add_run(); b.text = label
        b.font.size = Pt(size); b.font.bold = True; b.font.color.rgb = INK
        r = p.add_run(); r.text = val
        r.font.size = Pt(size); r.font.color.rgb = ACC


def main() -> int:
    prs = Presentation(str(TPL))
    s = prs.slides

    fields(_shape(s[0], "TextBox 9").text_frame, [
        ("Problem Statement ID  –  ", "SIH26054"),
        ("Problem Statement Title  –  ", "AI-Enabled Real-Time Digital Twin System for Health Monitoring, "
         "Fault Prediction and Mission Reliability Enhancement of Aero-Piston Engines used in MALE UAVs"),
        ("Theme  –  ", "Robotics and Drones"),
        ("PS Category  –  ", "Software"),
        ("Team ID  –  ", "< your team ID >"),
        ("Team Name (Registered on portal)  –  ", "< your team name >"),
        ("Product  –  ", "AeroΔ, an intelligent copilot for the aircraft's engine"),
    ])

    # slide 2 — proposed solution (IDEA TITLE)
    box = _shape(s[1], "TextBox 8")
    box.height = Inches(4.4)
    bullets(box.text_frame, [
        ("What it is:  ", "a live physics model of the engine — a digital twin — runs beside the real one, and "
         "the gap between them becomes a clear crew recommendation: continue, return, or land."),
        ("One model, four jobs:  ", "stay in sync with a healthy engine, detect trouble early, diagnose the "
         "failing part, and predict the remaining life."),
        ("How it solves the problem:  ", "it warns before the red-line, not after; it needs no library of past "
         "failures (it learns from healthy flights only); and it names the cause in engine terms."),
        ("Innovation:  ", "grey-box — trusted engine physics plus a small, bounded learned part, with a proof "
         "it can never spiral off or invent a reading."),
        ("Uniqueness:  ", "one certified core fits any airframe by changing a few physical constants (power, "
         "cooling, thermal lags); it is advisory-only and never actuates the engine."),
    ])

    # slide 3 — technical approach (text + flowchart)
    box = _shape(s[2], "TextBox 8")
    box.top, box.height = Inches(1.4), Inches(1.35)
    bullets(box.text_frame, [
        ("Technologies:  ", "engine physics (Python / NumPy); Kalman filter + CUSUM change detector; "
         "Gamma-process + split-conformal for remaining life; SocketCAN + DBC to read the engine bus; ONNX "
         "Runtime on the edge (~7 microseconds/step, 11 KB, CPU); FastAPI + WebSocket + React console."),
        ("Methodology (the loop below):  ", "read the engine bus, predict a healthy engine, measure the gap, "
         "then Detect, Diagnose and Prognose, and advise the crew."),
    ], size=12.5)
    iw, ih = _png_size(DIAGRAM)
    top, avail_h, avail_w = 3.15, 3.65, 12.6
    dw, dh = avail_w, avail_w * ih / iw
    if dh > avail_h:
        dh, dw = avail_h, avail_h * iw / ih
    s[2].shapes.add_picture(str(DIAGRAM), Inches((13.333 - dw) / 2), Inches(top), Inches(dw), Inches(dh))

    # slide 4 — feasibility and viability
    box = _shape(s[3], "TextBox 8")
    box.height = Inches(3.9)
    bullets(box.text_frame, [
        ("Feasible now:  ", "runs on a small CPU (~7 microseconds/reading, 11 KB model, no GPU); reads the real "
         "engine bus (CAN) losslessly; a new airframe is just a short parameter file."),
        ("No real failure data (and none exists):  ", "we build evidence from physics-based simulation; the "
         "honest claim is clean fault separation and calibrated error bars, not a field-accuracy figure."),
        ("Certifying an AI for flight:  ", "the core carries a stability proof, the learned part is bounded and "
         "gated, and the system only advises — it never actuates the engine."),
        ("Trusting a faulty sensor:  ", "cylinders cross-check one another, so a drifting sensor is voted out; "
         "with few sensors it lowers its own confidence instead of bluffing."),
    ])

    # slide 5 — impact and benefits
    box = _shape(s[4], "TextBox 8")
    box.height = Inches(3.9)
    bullets(box.text_frame, [
        ("Impact:  ", "400+ seconds of lead time to return or recover, instead of losing the aircraft to a "
         "surprise failure."),
        ("Proven in simulation:  ", "100% correct fault identification, zero false alarms on healthy flights, "
         "perfect separation (ROC-AUC 1.0) and calibrated remaining-life error bars; it also beats a comparable "
         "deep-learning model (an LSTM) on unfamiliar flights."),
        ("Economic benefit:  ", "fewer lost airframes and unplanned engine swaps; upkeep driven by real "
         "condition, not a fixed calendar."),
        ("Operational and strategic:  ", "safer long-endurance missions, and one approved core across the whole "
         "fleet — each aircraft ages with its own health history."),
    ])

    # slide 6 — research and references
    box = _shape(s[5], "TextBox 8")
    box.top, box.height = Inches(2.4), Inches(4.2)
    bullets(box.text_frame, [
        ("Problem statement:  ", "SIH26054, DRDO, theme Robotics and Drones (sih.gov.in)."),
        ("Methods:  ", "Kalman filtering and observers; Page CUSUM change detection; Gamma-process first-passage "
         "for remaining life; split-conformal prediction; Fourier Neural Operator (Li et al., 2021); contraction "
         "analysis / ISS (Lohmiller & Slotine); SocketCAN + DBC."),
        ("Scope note:  ", "advisory-only research demonstrator on a generic reference engine; no target-engine "
         "data used, and no field-accuracy claim."),
    ])

    # trim the instructions slide (7) so the deck is exactly six slides
    lst = prs.slides._sldIdLst
    lst.remove(list(lst)[6])

    prs.save(str(OUT))
    print(f"[ok] {OUT.relative_to(ROOT)}  ({len(prs.slides)} slides)")
    print("     -> open it, fill Team ID / Team Name, and Save As PDF before submitting.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
