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


def _png_size(path):
    import struct
    with open(path, "rb") as f:
        head = f.read(26)
    return struct.unpack(">II", head[16:24])   # PNG IHDR: width, height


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

    def image(self, path, x, y, w, h):
        self.slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))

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

    def image(self, path, x, y, w, h):
        import matplotlib.image as mpimg
        img = mpimg.imread(str(path))
        self.ax.imshow(img, extent=[x, x + w, y + h, y], zorder=6, aspect="auto",
                       interpolation="bilinear")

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
           [para(run("SMART INDIA HACKATHON 2026", 12.5, ACC, bold=True, font=MONO, spc=2.6))])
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
    c.text(M, 1.58, 11.9, 0.4,
           [para(run("AeroΔ runs a live physics model of the engine — a digital twin — beside the real one, "
                     "and turns the gap between them into a clear recommendation. One model, four jobs.", 13.5, INK2))])
    cards = [
        ("What it does",
         ["Predicts what a healthy engine should read on this exact flight, second by second.",
          "From one model it does four jobs: stay in sync, spot trouble, name the cause, predict the time left.",
          "Sends a plain verdict — continue, return, land — to the ground station, live."], ACC),
        ("How it addresses the problem",
         ["Warns while there is still time to act: the drift is caught before the red-line, not after.",
          "Learns only from healthy flights, so it needs no library of past failures (there is none for this engine).",
          "Names the failing part in engine terms, not an unexplained 'anomaly score'."], OK),
        ("Why it is different",
         ["Grey-box: trusted engine physics plus a small, bounded learned part — with a proof it can never spiral off or invent a reading.",
          "One approved core fits any airframe by changing a few numbers (power, cooling, thermal lags) — no re-training.",
          "Advisory only: it informs the crew and never moves the engine itself."], ACC2),
    ]
    cw = (11.9 - 2 * 0.3) / 3
    for i, (t, pts, tone) in enumerate(cards):
        x = M + i * (cw + 0.3)
        c.rect(x, 2.06, cw, 3.66, fill=CARD, line=LINE, line_w=1.0, radius=0.05)
        c.rect(x, 2.06, 0.06, 3.66, fill=tone)
        c.text(x + 0.3, 2.24, cw - 0.5, 0.4, [para(run(t, 13.5, INK, bold=True))])
        yy = 2.78
        for p in pts:
            c.text(x + 0.3, yy, 0.24, 0.3, [para(run("—", 10.5, tone, bold=True))])
            c.text(x + 0.56, yy, cw - 0.84, 1.0, [para(run(p, 10.5, INK2))])
            yy += 0.96
    c.rect(M, 5.86, 11.9, 0.98, fill=ACCBG, line=LINE2, line_w=1.25, radius=0.05)
    c.text(M + 0.32, 6.0, 5.5, 0.3,
           [para(run("THE DIFFERENCE", 11, ACC, bold=True, font=MONO, spc=1.8))])
    c.text(M + 0.32, 6.3, 11.3, 0.45,
           [para([run("A fixed red-line trips after the limit is crossed.  ", 13, INK2),
                  run("AeroΔ flags the drift 400+ seconds earlier — real time to return or recover.",
                      13, INK, bold=True)])])
    footer(c)


def s_technical(c):
    c.new_slide()
    header(c, 3, "Technical Approach", "One inspectable loop, from bus to advisory.")
    # colour key, so the diagram reads at a glance for any audience
    c.text(M, 1.5, 1.9, 0.3, [para(run("COLOUR KEY", 10, INK3, bold=True, font=MONO, spc=1.6))])
    items = [(ACC, "physics core"), (OK, "safety rails + real bus"), (WARN, "the gap it watches")]
    for (col, lab), xx in zip(items, [M + 1.9, M + 4.55, M + 8.0]):
        c.rect(xx, 1.52, 0.17, 0.17, fill=col, radius=0.05)
        c.text(xx + 0.28, 1.48, 3.2, 0.3, [para(run(lab, 11.5, INK2))])
    # the rendered diagram spans the full width (regenerate via tools/tech_diagram.html)
    imgp = ROOT / "reports" / "figures" / "tech_approach.png"
    iw, ih = _png_size(imgp)
    ry, dw = 2.12, 11.9
    dh = dw * ih / iw
    c.image(imgp, M, ry, dw, dh)
    # plain-language takeaway fills the band under the wide diagram
    cy = ry + dh + 0.22
    c.rect(M, cy, 11.9, 1.12, fill=ACCBG, line=LINE2, line_w=1.1, radius=0.05)
    c.text(M + 0.34, cy, 11.24, 1.12,
           [para([run("In plain terms:  ", 12.5, ACC, bold=True, font=MONO),
                  run("trusted engine physics does the work; a small, bounded, certified learned part only "
                      "sharpens it where the physics falls short — so the whole loop stays fast, explainable, "
                      "and safe to trust.", 12.5, INK2)])], valign="middle")
    footer(c)


def s_feasibility(c):
    c.new_slide()
    header(c, 4, "Feasibility & Viability", "Light to run, honest about limits.")
    feas = [("Runs on the aircraft", "About 7 microseconds per reading in an 11 KB compiled model (ONNX) on "
             "one CPU core, no GPU — roughly 6,800x faster than real time."),
            ("Real ingestion, proven", "Reads the aircraft's own wiring bus (CAN) — the same link real "
             "avionics use — and decodes it with no loss of signal or warning time."),
            ("Any airframe", "A new aircraft is just a short parameter file, not a new model — and it can "
             "learn those numbers from a single healthy flight.")]
    cw = (11.9 - 2 * 0.3) / 3
    for i, (t, d) in enumerate(feas):
        x = M + i * (cw + 0.3)
        c.rect(x, 1.64, cw, 1.8, fill=CARD, line=LINE, line_w=1.0, radius=0.06)
        c.rect(x, 1.64, 0.06, 1.8, fill=OK)
        c.text(x + 0.28, 1.8, cw - 0.5, 0.4, [para(run(t, 13.5, INK, bold=True))])
        c.text(x + 0.28, 2.2, cw - 0.52, 1.12, [para(run(d, 11, INK2))])
    c.text(M, 3.72, 11.7, 0.3,
           [para(run("THE HARD PARTS, AND HOW WE HANDLE THEM", 11, WARN, bold=True, font=MONO, spc=1.4))])
    risks = [("No real run-to-failure data exists for this engine.",
              "We build evidence from physics-based simulations, and state the honest claim: the method "
              "separates faults cleanly and its error bars are calibrated (split-conformal) — not a "
              "field-accuracy figure."),
             ("Certifying an AI system for flight.",
              "The core carries a stability proof — a contraction, so errors provably shrink and never blow "
              "up; any learned part is bounded and gated; and it only ever advises, never actuating."),
             ("Trusting a single faulty sensor.",
              "Cylinders cross-check one another, so one drifting sensor is voted out; when sensors are few, "
              "the system lowers its own confidence instead of bluffing.")]
    ry = 4.12
    for r, s in risks:
        c.rect(M, ry, 0.06, 0.82, fill=WARN)
        c.text(M + 0.26, ry, 4.3, 0.8, [para(run(r, 12, INK, bold=True))])
        c.text(M + 4.75, ry, 7.15, 0.9, [para(run(s, 10.5, INK2))])
        ry += 0.94
    footer(c)


def s_impact(c):
    c.new_slide()
    header(c, 5, "Impact & Benefits", "Earlier decisions, ready fleets.")
    cards = [("100%", "RIGHT FAULT", "correct cause, every run", OK),
             ("0", "FALSE ALARMS", "across 30 healthy flights", OK),
             ("1.000", "SEPARATION", "healthy vs faulty · 1.0 is perfect", OK),
             ("427 s", "LEAD TIME", "warning before a static red-line", ACC),
             ("88%", "HONEST RUL", "its error bars are calibrated", ACC),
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
        c.text(x + 0.3, y + 1.02, cw - 0.5, 0.3, [para(run(sub, 10.5, INK2))])
    bens = [("Operational", "400+ seconds to return or recover, instead of losing the aircraft to a surprise failure."),
            ("Economic", "Fewer lost airframes and unplanned engine swaps; upkeep by real condition, not a fixed calendar."),
            ("Strategic · fleet", "One approved core across the whole fleet; each tail keeps its own history as it ages.")]
    by = 4.62
    for i, (t, d) in enumerate(bens):
        x = M + i * (cw + 0.3)
        c.rect(x, by, cw, 1.2, fill=CARD2, line=LINE, line_w=1.0, radius=0.05)
        c.text(x + 0.26, by + 0.14, cw - 0.45, 0.3, [para(run(t.upper(), 10.5, ACC, bold=True, font=MONO, spc=1.4))])
        c.text(x + 0.26, by + 0.44, cw - 0.48, 0.72, [para(run(d, 10.5, INK2))])
    c.rect(M, 6.0, 11.9, 0.84, fill=ACCBG, line=LINE2, line_w=1.25, radius=0.05)
    c.text(M, 6.0, 11.9, 0.84,
           [para([run("It also beats a comparable deep-learning model (an LSTM) on unfamiliar flights ", 11.5, ACC2, bold=True),
                  run("— F1 0.93 vs 0.62, zero false alarms — and every output here is bounded and explainable.",
                      11.5, INK2)], align="center")], valign="middle")
    footer(c)


def s_references(c):
    c.new_slide()
    header(c, 6, "Research & References", "What it is built on.")
    cols = [
        ("PROBLEM STATEMENT", [
            "SIH26054 · DRDO · Robotics and Drones — real-time digital twin for aero-piston MALE-UAV engines.",
            "Smart India Hackathon 2026 · sih.gov.in"]),
        ("METHODS, IN PLAIN TERMS", [
            "Kalman filter — noise vs true signal.",
            "CUSUM — trips on a drift, not a spike.",
            "Gamma-process — wear to a time-limit.",
            "Split-conformal — honest error bars.",
            "Fourier operator — fast heat field.",
            "Contraction / ISS — provably stable."]),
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
