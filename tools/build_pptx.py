"""Build a Gamma-style PPTX of the AeroΔ pitch, in the project's dark/steel palette.

    uv run tools/build_pptx.py

Renders through a small Canvas abstraction to BOTH:
  - reports/AeroDelta_Pitch_Deck.pptx   (the deliverable)
  - reports/figures/pptx_preview.png    (a matplotlib contact sheet for review)

Six slides in the SIH 2025 idea format: title, proposed solution, technical
approach, feasibility, impact, references — in the AeroΔ dark/steel palette.
"""

from __future__ import annotations

import pathlib
import textwrap

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = pathlib.Path(__file__).resolve().parent.parent
EMU_W, EMU_H = 13.333, 7.5

# ---- palette (AeroΔ industrial monochrome + steel) ----
BG    = RGBColor(0x0E, 0x10, 0x12)
CARD  = RGBColor(0x15, 0x18, 0x1C)
CARD2 = RGBColor(0x1A, 0x1E, 0x22)
ACCBG = RGBColor(0x14, 0x20, 0x29)   # steel-tinted card
LINE  = RGBColor(0x27, 0x2C, 0x33)
LINE2 = RGBColor(0x35, 0x3C, 0x45)
INK   = RGBColor(0xE7, 0xEA, 0xEC)
INK2  = RGBColor(0x9A, 0xA1, 0xA8)
INK3  = RGBColor(0x6A, 0x71, 0x79)
INK4  = RGBColor(0x4A, 0x50, 0x58)
ACC   = RGBColor(0x8F, 0xB2, 0xC6)
ACC2  = RGBColor(0xB6, 0xD0, 0xDE)
OK    = RGBColor(0x6F, 0xAE, 0x86)
WARN  = RGBColor(0xCA, 0xA0, 0x5C)
BAD   = RGBColor(0xD1, 0x68, 0x5E)

SANS = "Segoe UI"
MONO = "Consolas"


def hexs(c: RGBColor) -> str:
    return "#" + str(c)


def run(text, size=16, color=INK, bold=False, font=SANS, spc=None, italic=False):
    return {"text": text, "size": size, "color": color, "bold": bold,
            "font": font, "spc": spc, "italic": italic}


def para(runs, align="left", space_after=6.0, space_before=0.0, line_spacing=None):
    if isinstance(runs, dict):
        runs = [runs]
    return {"runs": runs, "align": align, "space_after": space_after,
            "space_before": space_before, "line_spacing": line_spacing}


# ============================================================ PPTX canvas
class PptxCanvas:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = Inches(EMU_W)
        self.prs.slide_height = Inches(EMU_H)
        self.slide = None

    def new_slide(self, bg=BG):
        self.slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        self.slide.background.fill.solid()
        self.slide.background.fill.fore_color.rgb = bg
        return self

    def rect(self, x, y, w, h, fill=None, line=None, line_w=0.75, radius=0.0):
        shape = MSO_SHAPE.ROUNDED_RECTANGLE if radius > 0 else MSO_SHAPE.RECTANGLE
        shp = self.slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
        if radius > 0:
            try:
                shp.adjustments[0] = radius
            except Exception:
                pass
        if fill is None:
            shp.fill.background()
        else:
            shp.fill.solid()
            shp.fill.fore_color.rgb = fill
        if line is None:
            shp.line.fill.background()
        else:
            shp.line.color.rgb = line
            shp.line.width = Pt(line_w)
        shp.shadow.inherit = False
        return shp

    def text(self, x, y, w, h, paras, valign="top", align="left", wrap=True):
        tb = self.slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = wrap
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE,
                              "bottom": MSO_ANCHOR.BOTTOM}[valign]
        for i, pr in enumerate(paras):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER,
                           "right": PP_ALIGN.RIGHT}[pr.get("align", align)]
            p.space_after = Pt(pr.get("space_after", 6.0))
            p.space_before = Pt(pr.get("space_before", 0.0))
            if pr.get("line_spacing"):
                p.line_spacing = pr["line_spacing"]
            for rn in pr["runs"]:
                r = p.add_run()
                r.text = rn["text"]
                f = r.font
                f.size = Pt(rn.get("size", 16))
                f.bold = rn.get("bold", False)
                f.italic = rn.get("italic", False)
                f.name = rn.get("font", SANS)
                f.color.rgb = rn.get("color", INK)
                if rn.get("spc"):
                    r._r.get_or_add_rPr().set("spc", str(int(rn["spc"] * 100)))
        return tb

    def save(self, path):
        self.prs.save(str(path))


# ============================================================ matplotlib canvas
class MplCanvas:
    def __init__(self):
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        self.plt = plt
        self.axes = []

    def new_slide(self, bg=BG):
        fig = self.plt.figure(figsize=(EMU_W, EMU_H), dpi=96)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, EMU_W)
        ax.set_ylim(0, EMU_H)
        ax.axis("off")
        ax.invert_yaxis()
        ax.add_patch(self.plt.Rectangle((0, 0), EMU_W, EMU_H, color=hexs(bg), zorder=0))
        self.ax = ax
        self.axes.append(ax)
        return self

    def rect(self, x, y, w, h, fill=None, line=None, line_w=0.75, radius=0.0):
        from matplotlib.patches import FancyBboxPatch, Rectangle
        fc = hexs(fill) if fill else "none"
        ec = hexs(line) if line else "none"
        if radius > 0:
            pad = max(min(w, h) * radius, 0.02)
            self.ax.add_patch(FancyBboxPatch(
                (x + pad, y + pad), w - 2 * pad, h - 2 * pad,
                boxstyle=f"round,pad={pad},rounding_size={pad}",
                fc=fc, ec=ec, lw=line_w, mutation_aspect=1))
        else:
            self.ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=line_w))

    def text(self, x, y, w, h, paras, valign="top", align="left", wrap=True):
        def wrap_para(pr):
            s = "".join(r["text"] for r in pr["runs"])
            size = pr["runs"][0].get("size", 16)
            if wrap and w > 0:
                cpl = max(4, int(w / (size / 72.0 * 0.55)))
                lines = []
                for seg in s.split("\n"):
                    lines += textwrap.wrap(seg, cpl) or [""]
            else:
                lines = s.split("\n")
            return lines, size

        total = 0.0
        blocks = []
        for pr in paras:
            lines, size = wrap_para(pr)
            lh = size / 72.0 * 1.32
            blocks.append((pr, lines, size, lh))
            total += lh * len(lines) + pr.get("space_after", 6.0) / 72.0

        cy = y if valign == "top" else (y + (h - total) / 2 if valign == "middle" else y + h - total)
        for pr, lines, size, lh in blocks:
            r0 = pr["runs"][0]
            color = hexs(r0.get("color", INK))
            bold = "bold" if r0.get("bold") else "normal"
            fam = "monospace" if MONO in r0.get("font", SANS) else "sans-serif"
            al = pr.get("align", align)
            ha = {"left": "left", "center": "center", "right": "right"}[al]
            tx = x if al == "left" else (x + w / 2 if al == "center" else x + w)
            for ln in lines:
                self.ax.text(tx, cy, ln, ha=ha, va="top", fontsize=size * 0.95,
                             color=color, fontweight=bold, family=fam)
                cy += lh
            cy += pr.get("space_after", 6.0) / 72.0

    def save(self, path):
        n = len(self.axes)
        fig = self.plt.figure(figsize=(EMU_W, EMU_H * n), dpi=96)
        # re-stack: simplest is to save each fig; instead compose a contact sheet
        self.plt.close("all")


# ------------------------------------------------------------ shared helpers
M = 0.72  # left/right margin


def header(c, idx, kicker, title, tw=11.0):
    c.rect(M, 0.62, 0.34, 0.05, fill=ACC)
    c.text(M + 0.46, 0.5, 8.0, 0.3,
           [para(run(kicker.upper(), 12, ACC, bold=True, font=MONO, spc=2.2))])
    c.text(EMU_W - 2.4, 0.5, 1.68, 0.3,
           [para(run(f"{idx:02d} / 06", 11, INK4, font=MONO, spc=1.5), align="right")])
    c.text(M, 0.95, tw, 1.0, [para(run(title, 30, INK, bold=True))])


def chip(c, x, y, w, h, label, val, tone=ACC):
    c.rect(x, y, w, h, fill=CARD, line=LINE, line_w=1.0, radius=0.09)
    c.text(x + 0.22, y + 0.16, w - 0.4, 0.3,
           [para(run(label.upper(), 10.5, INK3, bold=True, font=MONO, spc=1.6))])
    c.text(x + 0.22, y + 0.44, w - 0.4, h - 0.5,
           [para(run(val, 13.5, INK2))], valign="top")


def footer(c):
    c.rect(0, EMU_H - 0.32, EMU_W, 0.006, fill=LINE)
    c.text(M, EMU_H - 0.34, 8.0, 0.26,
           [para(run("AeroΔ · SIH26054 · DRDO", 9.5, INK4, font=MONO, spc=1.2))])
    c.text(EMU_W - 5.72, EMU_H - 0.34, 5.0, 0.26,
           [para(run("advisory-only research demonstrator · generic reference engine",
                     9.5, INK4, font=MONO), align="right")])


# ------------------------------------------------------------ slides
PS_TITLE = ("AI-Enabled Real-Time Digital Twin for Health Monitoring, Fault Prediction "
            "and Mission Reliability of Aero-Piston Engines used in MALE UAVs")


def s_title(c):
    c.new_slide()
    c.rect(0, 0, 0.14, EMU_H, fill=ACC)
    c.text(M + 0.4, 0.82, 11.0, 0.3,
           [para(run("SMART INDIA HACKATHON 2025", 12.5, ACC, bold=True, font=MONO, spc=2.6))])
    c.text(M + 0.4, 1.12, 11.0, 0.3,
           [para(run("IDEA SUBMISSION", 10.5, INK3, bold=True, font=MONO, spc=2.0))])
    c.text(M + 0.36, 1.66, 11.5, 1.4,
           [para([run("Aero", 74, INK, bold=True), run("Δ", 74, ACC, bold=True)])])
    c.text(M + 0.4, 3.06, 11.4, 0.5,
           [para(run("An intelligent copilot for the aircraft's engine.", 25, INK2))])
    c.text(M + 0.4, 3.64, 11.2, 0.7,
           [para(run("A live physics twin runs beside the real engine: it watches health continuously, "
                     "warns before a limit is crossed, names the failing part, and advises the crew.", 14.5, INK3))])
    # SIH title-page fields
    py = 4.6
    c.rect(M, py, 11.9, 2.08, fill=CARD, line=LINE, line_w=1.0, radius=0.04)
    c.rect(M, py, 0.06, 2.08, fill=ACC)
    c.text(M + 0.34, py + 0.22, 5.9, 0.3,
           [para(run("PROBLEM STATEMENT", 10.5, ACC, bold=True, font=MONO, spc=1.8))])
    c.text(M + 0.34, py + 0.54, 5.9, 1.4, [para(run(PS_TITLE, 13, INK2))])
    c.rect(M + 6.5, py + 0.28, 0.011, 1.52, fill=LINE2)
    fx = M + 6.86
    fields = [("Problem Statement ID", "SIH26054", INK),
              ("Theme", "Robotics and Drones", INK),
              ("PS Category", "Software  ·  DRDO", INK),
              ("Team ID / Name", "— fill from the portal —", WARN)]
    for i, (k, v, vc) in enumerate(fields):
        fy = py + 0.26 + i * 0.42
        c.text(fx, fy, 2.3, 0.3, [para(run(k.upper(), 9.0, INK3, bold=True, font=MONO, spc=1.0))])
        c.text(fx + 2.28, fy - 0.03, 2.7, 0.3, [para(run(v, 12.0, vc, bold=(vc is INK)))])
    footer(c)


def s_solution(c):
    c.new_slide()
    header(c, 2, "Proposed Solution", "An intelligent copilot for the engine.")
    c.text(M, 1.6, 11.8, 0.6,
           [para(run("AeroΔ runs a live, physics-based digital twin on the same throttle, altitude and air "
                     "temperature the real engine sees, and turns the gap between them into a clear "
                     "recommendation. One model, four jobs.", 14.5, INK2))])
    cards = [
        ("What it does",
         ["Predicts what a healthy engine should read on this exact flight.",
          "Synchronise, Detect, Diagnose, Prognose — from one twin.",
          "Streams a live verdict to the ground console."], ACC),
        ("How it addresses the problem",
         ["Warns while there is still time — before the red-line, not after.",
          "Needs no failure dataset: physics backbone, trained on healthy data only.",
          "Explains the cause in engine terms, not a black-box score."], OK),
        ("Innovation and uniqueness",
         ["Grey-box with a contraction proof: it cannot diverge or fabricate a reading.",
          "One certified core retargets to any airframe by a few physical constants.",
          "Advisory-only — it informs the crew and never actuates the engine."], ACC2),
    ]
    cw = (11.9 - 2 * 0.3) / 3
    for i, (t, pts, tone) in enumerate(cards):
        x = M + i * (cw + 0.3)
        c.rect(x, 2.48, cw, 3.06, fill=CARD, line=LINE, line_w=1.0, radius=0.05)
        c.rect(x, 2.48, 0.06, 3.06, fill=tone)
        c.text(x + 0.3, 2.68, cw - 0.5, 0.5, [para(run(t, 14, INK, bold=True))])
        yy = 3.28
        for p in pts:
            c.text(x + 0.3, yy, 0.24, 0.3, [para(run("—", 11.5, tone, bold=True))])
            c.text(x + 0.58, yy, cw - 0.86, 0.7, [para(run(p, 11.5, INK2))])
            yy += 0.72
    c.rect(M, 5.86, 11.9, 0.98, fill=ACCBG, line=LINE2, line_w=1.25, radius=0.05)
    c.text(M + 0.32, 6.0, 5.5, 0.3,
           [para(run("THE DIFFERENCE", 11, ACC, bold=True, font=MONO, spc=1.8))])
    c.text(M + 0.32, 6.3, 11.3, 0.45,
           [para([run("A fixed red-line trips after the limit is crossed.  ", 13.5, INK2),
                  run("AeroΔ flags the drift 400+ seconds earlier — real time to return or recover.",
                      13.5, INK, bold=True)])])
    footer(c)


def s_technical(c):
    c.new_slide()
    header(c, 3, "Technical Approach", "Proven parts, one inspectable loop.")
    # left column: methodology
    c.text(M, 1.62, 5.7, 0.3, [para(run("METHODOLOGY", 11, ACC, bold=True, font=MONO, spc=1.8))])
    flow = ["What the engine sees", "Live digital twin", "Residual: measured − predicted", "Recommendation"]
    fy = 2.04
    for i, f in enumerate(flow):
        last = i == len(flow) - 1
        c.rect(M, fy, 5.7, 0.5, fill=ACCBG if last else CARD, line=LINE2 if last else LINE, line_w=1.0, radius=0.09)
        c.text(M + 0.26, fy, 5.3, 0.5, [para(run(f, 12, ACC2 if last else INK2, bold=last))], valign="middle")
        if not last:
            c.text(M + 0.2, fy + 0.49, 0.4, 0.16, [para(run("↓", 12, INK4))])
        fy += 0.63
    jobs = [("01 Synchronise", "predict a healthy engine on this flight"),
            ("02 Detect", "CUSUM change test flags a growing gap"),
            ("03 Diagnose", "invert the physics to the failing part"),
            ("04 Prognose", "remaining useful life, with error bars")]
    for i, (t, d) in enumerate(jobs):
        yy = 4.68 + i * 0.47
        c.text(M, yy, 2.05, 0.3, [para(run(t, 11.5, ACC, bold=True, font=MONO, spc=0.4))])
        c.text(M + 2.0, yy, 3.7, 0.3, [para(run(d, 11, INK2))])
    # right column: technologies
    tx = M + 6.2
    c.text(tx, 1.62, 5.7, 0.3, [para(run("TECHNOLOGIES", 11, ACC, bold=True, font=MONO, spc=1.8))])
    bands = [("ON THE AIRCRAFT", "SocketCAN + DBC bus decode  ·  ONNX Runtime, ~7 µs per step on one CPU core"),
             ("ESTIMATION CORE", "NumPy mean-value physics  ·  Kalman observer  ·  CUSUM detector  ·  Gamma-process RUL"),
             ("DEEPER PHYSICS", "Bounded neural coupling (certified)  ·  Fourier Neural Operator thermal field"),
             ("GROUND LINK", "FastAPI + WebSocket telemetry  ·  React + TypeScript operator console")]
    byy = 2.04
    for lab, txt in bands:
        c.rect(tx, byy, 5.7, 1.04, fill=CARD, line=LINE, line_w=1.0, radius=0.05)
        c.rect(tx, byy, 0.06, 1.04, fill=ACC)
        c.text(tx + 0.26, byy + 0.15, 5.3, 0.3, [para(run(lab, 10.5, ACC, bold=True, font=MONO, spc=1.4))])
        c.text(tx + 0.26, byy + 0.45, 5.24, 0.55, [para(run(txt, 11.5, INK2))])
        byy += 1.16
    footer(c)


def s_feasibility(c):
    c.new_slide()
    header(c, 4, "Feasibility & Viability", "Light to run, honest about limits.")
    feas = [("Runs on the aircraft", "~7 µs per reading, an 11 KB ONNX model, one CPU core, no GPU — about "
             "6,800x real time."),
            ("Real ingestion, proven", "telemetry decoded from a CAN bus (SocketCAN / DBC); the round-trip "
             "is lossless and lead time is preserved."),
            ("Any airframe", "a new aircraft is a parameter file, not a new model; it self-calibrates from a "
             "single healthy flight.")]
    cw = (11.9 - 2 * 0.3) / 3
    for i, (t, d) in enumerate(feas):
        x = M + i * (cw + 0.3)
        c.rect(x, 1.66, cw, 1.62, fill=CARD, line=LINE, line_w=1.0, radius=0.06)
        c.rect(x, 1.66, 0.06, 1.62, fill=OK)
        c.text(x + 0.28, 1.82, cw - 0.5, 0.4, [para(run(t, 13.5, INK, bold=True))])
        c.text(x + 0.28, 2.22, cw - 0.52, 0.95, [para(run(d, 11.5, INK2))])
    c.text(M, 3.56, 11.7, 0.3,
           [para(run("CHALLENGES  →  STRATEGY", 11, WARN, bold=True, font=MONO, spc=1.8))])
    risks = [("No run-to-failure dataset exists for this engine.",
              "A physics-grounded synthetic evidence ladder; the honest claim is signature separability and "
              "calibrated uncertainty (split-conformal), not a field-accuracy number."),
             ("Certifying an AI system for flight.",
              "The core is a contraction mapping, provable on paper; the neural terms are bounded and gated, "
              "and the system is advisory-only — it never actuates."),
             ("Trusting one bad sensor.",
              "Per-cylinder analytical redundancy rejects a drifting sensor by median; confidence degrades "
              "gracefully when sensors are few.")]
    ry = 3.96
    for r, s in risks:
        c.rect(M, ry, 0.06, 0.84, fill=WARN)
        c.text(M + 0.26, ry, 4.4, 0.8, [para(run(r, 12.5, INK, bold=True))])
        c.text(M + 4.9, ry, 7.0, 0.9, [para(run(s, 11.5, INK2))])
        ry += 0.96
    footer(c)


def s_impact(c):
    c.new_slide()
    header(c, 5, "Impact & Benefits", "Earlier decisions, ready fleets.")
    cards = [("100%", "RIGHT FAULT", "isolation on every run", OK),
             ("0", "FALSE ALARMS", "across 30 healthy flights", OK),
             ("1.000", "SEPARATION", "ROC-AUC, healthy vs faulty", OK),
             ("427 s", "LEAD TIME", "vs 0 s for a static red-line", ACC),
             ("88%", "CALIBRATED RUL", "conformal band coverage", ACC),
             ("7 µs", "PER READING", "11 KB model, no GPU", ACC)]
    cw = (11.9 - 2 * 0.3) / 3
    ch = 1.28
    for i, (val, lab, sub, tone) in enumerate(cards):
        col, row = i % 3, i // 3
        x = M + col * (cw + 0.3)
        y = 1.62 + row * (ch + 0.2)
        c.rect(x, y, cw, ch, fill=CARD, line=LINE, line_w=1.0, radius=0.06)
        c.rect(x, y, 0.06, ch, fill=tone)
        c.text(x + 0.28, y + 0.17, cw - 0.5, 0.6, [para(run(val, 31, tone, bold=True, font=MONO))])
        c.text(x + 0.3, y + 0.78, cw - 0.5, 0.3, [para(run(lab, 10.5, INK3, bold=True, font=MONO, spc=1.4))])
        c.text(x + 0.3, y + 1.02, cw - 0.5, 0.3, [para(run(sub, 11, INK2))])
    bens = [("Operational", "400+ seconds to return or recover, instead of losing the aircraft to a surprise."),
            ("Economic", "fewer lost airframes and unplanned engine changes; condition-based maintenance."),
            ("Strategic, fleet", "one approved core across the fleet; each tail a digital thread that ages with it.")]
    by = 4.66
    for i, (t, d) in enumerate(bens):
        x = M + i * (cw + 0.3)
        c.rect(x, by, cw, 1.1, fill=CARD2, line=LINE, line_w=1.0, radius=0.05)
        c.text(x + 0.26, by + 0.15, cw - 0.45, 0.3, [para(run(t.upper(), 10.5, ACC, bold=True, font=MONO, spc=1.4))])
        c.text(x + 0.26, by + 0.45, cw - 0.48, 0.6, [para(run(d, 11, INK2))])
    c.rect(M, 5.98, 11.9, 0.86, fill=ACCBG, line=LINE2, line_w=1.25, radius=0.05)
    c.text(M, 5.98, 11.9, 0.86,
           [para([run("Beats a like-for-like LSTM out-of-distribution ", 12.5, ACC2, bold=True),
                  run("(F1 0.93 vs 0.62, zero false alarms) — and unlike it, every output is bounded and explainable.",
                      12.5, INK2)], align="center")], valign="middle")
    footer(c)


def s_references(c):
    c.new_slide()
    header(c, 6, "Research & References", "What it is built on.")
    cols = [
        ("PROBLEM STATEMENT", [
            "SIH26054 · DRDO · Robotics and Drones — real-time digital twin for aero-piston MALE-UAV engines.",
            "Smart India Hackathon 2025 · sih.gov.in"]),
        ("METHODS & THEORY", [
            "Kalman filter, Luenberger observer.",
            "Page CUSUM change detection.",
            "Gamma-process first-passage RUL.",
            "Split-conformal prediction bands.",
            "Fourier Neural Operator (Li, 2021).",
            "Contraction analysis, ISS."]),
        ("OUR WORK", [
            "Architecture, Engine Physics, Signals & FMEA, System Report.",
            "Validation, robustness, baseline benchmark, edge latency.",
            "Live console, CAN replay and fleet digital-thread demos."]),
    ]
    cw = (11.9 - 2 * 0.3) / 3
    for i, (head, items) in enumerate(cols):
        x = M + i * (cw + 0.3)
        c.rect(x, 1.66, cw, 4.5, fill=CARD, line=LINE, line_w=1.0, radius=0.05)
        c.rect(x, 1.66, 0.06, 4.5, fill=ACC)
        c.text(x + 0.28, 1.84, cw - 0.5, 0.3, [para(run(head, 10.5, ACC, bold=True, font=MONO, spc=1.6))])
        yy = 2.34
        for it in items:
            lines = max(1, (len(it) + 37) // 38)
            c.text(x + 0.28, yy, 0.22, 0.3, [para(run("·", 12, ACC, bold=True))])
            c.text(x + 0.52, yy, cw - 0.8, 1.0, [para(run(it, 10.5, INK2))])
            yy += 0.32 + 0.24 * lines
    c.rect(M, 6.32, 11.9, 0.52, fill=CARD2, line=LINE, line_w=1.0, radius=0.05)
    c.text(M, 6.32, 11.9, 0.52,
           [para(run("Advisory-only research demonstrator on a generic reference engine — no target-engine "
                     "data used, and no field-accuracy claim.", 11, INK2), align="center")], valign="middle")
    footer(c)


BUILDERS = [s_title, s_solution, s_technical, s_feasibility, s_impact, s_references]


def build_preview(png_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    n = len(BUILDERS)
    fig = plt.figure(figsize=(EMU_W, EMU_H * n), dpi=80)
    for i, build in enumerate(BUILDERS):
        ax = fig.add_axes([0, 1 - (i + 1) / n, 1, 1 / n])
        ax.set_xlim(0, EMU_W)
        ax.set_ylim(0, EMU_H)
        ax.axis("off")
        ax.invert_yaxis()
        build(_AxCanvas(ax))
    fig.savefig(png_path, dpi=80, facecolor="#0a0b0c")
    plt.close(fig)


class _AxCanvas(MplCanvas):
    """Draw onto a supplied axes (for the contact sheet)."""
    def __init__(self, ax):
        import matplotlib.pyplot as plt
        self.plt = plt
        self.ax = ax
        self.axes = [ax]

    def new_slide(self, bg=BG):
        self.ax.add_patch(self.plt.Rectangle((0, 0), EMU_W, EMU_H, color=hexs(bg), zorder=0))
        return self


def main():
    pc = PptxCanvas()
    for build in BUILDERS:
        build(pc)
    out = ROOT / "reports" / "AeroDelta_Pitch_Deck.pptx"
    pc.save(out)
    print(f"[ok] {out.relative_to(ROOT)}  ({len(BUILDERS)} slides)")
    png = ROOT / "reports" / "figures" / "pptx_preview.png"
    build_preview(png)
    print(f"[ok] preview -> {png.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
