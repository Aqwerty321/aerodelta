"""Build a Gamma-style PPTX of the AeroΔ pitch, in the project's dark/steel palette.

    uv run tools/build_pptx.py

Renders through a small Canvas abstraction to BOTH:
  - reports/AeroDelta_Pitch_Deck.pptx   (the deliverable)
  - reports/figures/pptx_preview.png    (a matplotlib contact sheet for review)

Cover + 6 slides: problem · tradeoffs · architecture · any-UAV kernel · proof · future.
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
           [para(run(f"{idx:02d} / 07", 11, INK4, font=MONO, spc=1.5), align="right")])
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
def s_cover(c):
    c.new_slide()
    c.rect(0, 0, 0.14, EMU_H, fill=ACC)
    c.text(M + 0.4, 1.42, 3.0, 0.4,
           [para(run("SIH26054 · DRDO", 13, ACC, bold=True, font=MONO, spc=2.5))])
    c.text(M + 0.36, 2.02, 11.5, 1.8,
           [para([run("Aero", 76, INK, bold=True), run("Δ", 76, ACC, bold=True)])])
    c.text(M + 0.4, 3.62, 11.4, 0.6,
           [para(run("An intelligent copilot for the aircraft's engine.", 27, INK2))])
    c.text(M + 0.4, 4.32, 11.1, 0.95,
           [para(run("A live physics model of the engine runs alongside the real one, monitors its health "
                     "continuously, identifies a developing fault, and recommends a course of action. "
                     "It advises; the pilot in command decides.", 15.5, INK3))])
    for i, (lab, val) in enumerate([("MONITORS LIVE", "a physics twin of the engine"),
                                    ("WARNS EARLY", "before a limit is exceeded"),
                                    ("EXPLAINS THE CAUSE", "identifies the failing part"),
                                    ("ADVISES THE CREW", "continue, return, or land")]):
        x = M + 0.4 + i * 2.9
        c.text(x, 5.8, 2.85, 0.3, [para(run(lab, 10.5, ACC, bold=True, font=MONO, spc=1.5))])
        c.text(x, 6.1, 2.85, 0.4, [para(run(val, 12, INK2))])
    footer(c)


def s_problem(c):
    c.new_slide()
    header(c, 1, "The problem", "The decision that cannot wait.")
    c.text(M, 1.62, 11.8, 0.95,
           [para(run("A surveillance UAV can remain airborne for twenty hours on a single small piston "
                     "engine, flown from the ground over a narrow telemetry link. There is no co-pilot and "
                     "no second engine. When cooling gradually degrades or a cylinder begins to misfire at "
                     "eighteen thousand feet, the crew must decide in that moment: continue the mission, "
                     "return to base, or recover the aircraft.", 15, INK2))])
    fc = [("What happens today", "Current monitoring is threshold based: a red-line trips only after a limit "
           "has been exceeded.", "by then the damage is done, with no lead time to act."),
          ("Why it is hard", "No fleet of these engines has been run to failure and recorded, so no labelled "
           "fault dataset exists.", "any method that depends on failure data is ruled out.")]
    for i, (t, d, imp) in enumerate(fc):
        x = M + i * 6.05
        c.rect(x, 2.86, 5.85, 1.74, fill=CARD, line=LINE, line_w=1.0, radius=0.05)
        c.rect(x, 2.86, 0.06, 1.74, fill=BAD)
        c.text(x + 0.32, 3.05, 5.35, 0.4, [para(run(t, 15.5, INK, bold=True))])
        c.text(x + 0.32, 3.45, 5.4, 0.6, [para(run(d, 12.5, INK2))])
        c.text(x + 0.32, 4.14, 5.4, 0.4,
               [para([run("Implication:  ", 10.5, ACC, bold=True, font=MONO), run(imp, 11.5, INK3)])])
    c.rect(M, 4.92, 11.9, 1.5, fill=ACCBG, line=LINE2, line_w=1.25, radius=0.05)
    c.text(M + 0.32, 5.12, 9.5, 0.3,
           [para(run("WHAT THE OPERATOR ACTUALLY NEEDS", 11, ACC, bold=True, font=MONO, spc=1.8))])
    c.text(M + 0.32, 5.45, 11.3, 0.9,
           [para([run("An intelligent copilot that monitors continuously, warns while there is still time to "
                      "act, identifies the cause in engine terms, and issues a clear recommendation: ", 14.5, INK2),
                  run("continue, return, or land.", 14.5, INK, bold=True)])])
    footer(c)


def s_tradeoffs(c):
    c.new_slide()
    header(c, 2, "Why this approach", "Why not simply buy it, or train it?")
    c.text(M, 1.64, 11.7, 0.5,
           [para(run("A reviewer will reasonably ask why we did not take an easier route. Here are the four "
                     "obvious ones, and why none of them fits a defence UAV.", 15, INK2))])
    opts = [("Buy a commercial monitor", "Closed products, certified for large gas-turbine fleets and priced "
             "and sized accordingly. Without source access, none can be re-certified for a small UAV."),
            ("Train a neural network", "Supervised learning requires labelled failures, and there are none. A "
             "black-box model also extrapolates unpredictably outside its training set, which cannot be certified."),
            ("Set alarm limits", "Fixed thresholds are memoryless, so they cannot integrate a slow drift. "
             "They trigger after the fact, never ahead of it."),
            ("Run a full simulation", "A high-fidelity CFD or one-dimensional engine model is far too heavy for "
             "a real-time loop on the aircraft, and a simulation alone does not constitute a decision.")]
    cw, chh = 5.85, 1.5
    for i, (t, d) in enumerate(opts):
        col, row = i % 2, i // 2
        x = M + col * 6.05
        y = 2.28 + row * 1.6
        c.rect(x, y, cw, chh, fill=CARD, line=LINE, line_w=1.0, radius=0.05)
        c.rect(x, y, 0.06, chh, fill=WARN)
        c.text(x + 0.3, y + 0.16, cw - 0.5, 0.35, [para(run(t, 15, INK, bold=True))])
        c.text(x + 0.3, y + 0.55, cw - 0.55, 0.85, [para(run(d, 11.5, INK2))])
    c.rect(M, 5.62, 11.9, 1.25, fill=ACCBG, line=LINE2, line_w=1.25, radius=0.05)
    c.text(M + 0.32, 5.76, 6.0, 0.3,
           [para(run("WHAT WE DID INSTEAD", 11, ACC, bold=True, font=MONO, spc=1.8))])
    c.text(M + 0.32, 6.05, 11.3, 0.75,
           [para([run("A grey-box estimator. ", 14, ACC2, bold=True),
                  run("Established engine physics as the backbone, a Kalman filter for state estimation, and a "
                      "CUSUM change detector for early warning. Light enough to run on the aircraft, and fully "
                      "inspectable end to end.", 14, INK2)])])
    footer(c)


def s_arch(c):
    c.new_slide()
    header(c, 3, "How it works", "The copilot runs a live twin of the engine.")
    c.text(M, 1.62, 11.8, 0.95,
           [para(run("At its core is a live digital twin: a mean-value physics model of the engine, driven "
                     "by the same throttle, altitude and outside-air temperature the real engine sees, so it "
                     "continuously predicts what a healthy engine should read on this flight. It runs "
                     "dual-path: one open-loop copy as a clean reference, and one Kalman-corrected copy that "
                     "rejects benign noise. It tracks the residual between measured and predicted; when that "
                     "residual grows and persists, it indicates a genuine fault rather than turbulence.", 14, INK2))])
    boxes = [("What the engine sees", "throttle, height, air temp"),
             ("The digital twin", "physics model, run live"),
             ("Compare (residual)", "a real, growing gap"),
             ("The recommendation", "continue, return, land")]
    bw, gap, by, bh = 2.62, 0.55, 2.95, 0.9
    x = M
    for i, (head, sub) in enumerate(boxes):
        last = i == 3
        c.rect(x, by, bw, bh, fill=ACCBG if last else CARD, line=LINE2 if last else LINE,
               line_w=1.1, radius=0.07)
        c.text(x + 0.2, by + 0.15, bw - 0.4, 0.45, [para(run(head, 13, INK, bold=True))])
        c.text(x + 0.2, by + 0.52, bw - 0.4, 0.35, [para(run(sub, 11, ACC2 if last else INK2))])
        if not last:
            c.text(x + bw, by, gap, bh, [para(run("→", 20, INK4), align="center")], valign="middle")
        x += bw + gap
    jobs = [("Synchronise", "predict a healthy engine on this exact flight"),
            ("Detect", "a CUSUM change test flags a developing gap"),
            ("Diagnose", "invert the physics to the failing component"),
            ("Prognose", "estimate remaining useful life, and margin")]
    jw = (11.9 - 3 * 0.28) / 4
    for i, (t, d) in enumerate(jobs):
        jx = M + i * (jw + 0.28)
        c.rect(jx, 4.15, jw, 1.42, fill=CARD, line=LINE, line_w=1.0, radius=0.06)
        c.text(jx + 0.22, 4.29, jw - 0.4, 0.3, [para(run(f"{i+1:02d}", 11, ACC, bold=True, font=MONO, spc=1.5))])
        c.text(jx + 0.22, 4.57, jw - 0.4, 0.35, [para(run(t, 14, INK, bold=True))])
        c.text(jx + 0.22, 4.93, jw - 0.42, 0.6, [para(run(d, 10.5, INK2))])
    c.rect(M, 5.87, 11.9, 0.98, fill=CARD2, line=LINE2, line_w=1.1, radius=0.05)
    c.text(M + 0.32, 6.0, 6.0, 0.3, [para(run("WHY YOU CAN TRUST IT", 11, ACC, bold=True, font=MONO, spc=1.8))])
    c.text(M + 0.32, 6.29, 11.3, 0.45,
           [para([run("The estimator is a contraction mapping, ", 12.5, ACC2, bold=True),
                  run("so its error provably contracts and can never diverge or fabricate a reading. Every output "
                      "stays bounded and auditable, which can be proven on paper and cannot be proven of a neural network.",
                      12.5, INK2)])])
    footer(c)


def s_kernel(c):
    c.new_slide()
    header(c, 4, "The advantage", "One copilot, any airframe.")
    c.text(M, 1.62, 11.8, 0.95,
           [para(run("What makes it general is this: the model is parameterised by a handful of physical "
                     "constants, rated power, the thermal time-constants of the cylinder head and oil, the "
                     "cylinder count, the cooling coefficient. A new airframe is a new set of constants, not "
                     "a new model. Enter them directly, or let the copilot identify them from a single healthy "
                     "flight, and it now monitors that aircraft.", 14, INK2))])
    flow = ["The spec sheet", "Closest known match", "Identify from a flight", "This aircraft's profile", "Same trusted core"]
    fw, fg, fy = 2.06, 0.34, 3.22
    x = M
    for i, f in enumerate(flow):
        last = i == len(flow) - 1
        c.rect(x, fy, fw, 0.66, fill=ACCBG if last else CARD, line=LINE2 if last else LINE,
               line_w=1.0, radius=0.09)
        c.text(x, fy, fw, 0.66, [para(run(f, 10.5, ACC2 if last else INK2, bold=last,
                                          font=MONO), align="center")], valign="middle")
        if not last:
            c.text(x + fw, fy, fg, 0.66, [para(run("→", 15, INK4), align="center")], valign="middle")
        x += fw + fg
    pays = [("Immediate re-tune", "closed-form recalibration: change the constants and it adapts on the next step."),
            ("Provably safe, any airframe", "the stability guarantee holds across the entire parameter envelope."),
            ("Self-calibrating", "system identification recovers the constants from one healthy flight, each with a confidence."),
            ("Physics you can verify", "detection latency scales with thermal inertia; heavier engines flag later, as predicted."),
            ("Any sensor suite", "more sensors give stronger rejection of a faulty one; fewer, and it reports lower confidence.")]
    cw = (11.9 - 2 * 0.28) / 3
    for i, (t, d) in enumerate(pays):
        col, row = i % 3, i // 3
        px = M + col * (cw + 0.28)
        py = 4.08 + row * 1.34
        c.rect(px, py, cw, 1.2, fill=CARD, line=LINE, line_w=1.0, radius=0.06)
        c.text(px + 0.2, py + 0.13, cw - 0.36, 0.45, [para(run(t, 12.5, INK, bold=True))])
        c.text(px + 0.2, py + 0.49, cw - 0.38, 0.62, [para(run(d, 10, INK2))])
    px = M + 2 * (cw + 0.28)
    c.rect(px, 5.42, cw, 1.2, fill=ACCBG, line=LINE2, line_w=1.1, radius=0.06)
    c.text(px + 0.2, 5.42, cw - 0.36, 1.2,
           [para(run("A neural network needs a fresh failure dataset for every new airframe.", 11.5, INK2)),
            para(run("This needs only a short set of engine parameters.", 13, ACC2, bold=True), space_before=5)],
           valign="middle")
    footer(c)


def s_proof(c):
    c.new_slide()
    header(c, 6, "The evidence", "How we know it works.")
    c.text(M, 1.66, 11.7, 0.5,
           [para(run("We evaluated it across a fault, severity and random-seed sweep, several hundred flights "
                     "in all. It isolated the correct fault on every run, and raised no false alarms on healthy "
                     "engines.", 15, INK2))])
    cards = [("100%", "RIGHT FAULT", "isolation accuracy, every run", OK),
             ("0", "FALSE ALARMS", "across 30 healthy flights", OK),
             ("1.000", "SEPARATION", "ROC-AUC, healthy vs faulty", OK),
             ("7 µs", "PER READING", "one CPU core, ~6,800x real time", ACC),
             ("11 KB", "WHOLE MODEL", "ONNX export, no GPU", ACC),
             ("2.4%", "FIELD ERROR", "FNO vs the full solver", ACC)]
    cw = (11.9 - 2 * 0.3) / 3
    ch = 1.5
    for i, (val, lab, sub, tone) in enumerate(cards):
        col, row = i % 3, i // 3
        x = M + col * (cw + 0.3)
        y = 2.5 + row * (ch + 0.24)
        c.rect(x, y, cw, ch, fill=CARD, line=LINE, line_w=1.0, radius=0.06)
        c.rect(x, y, 0.06, ch, fill=tone)
        c.text(x + 0.28, y + 0.2, cw - 0.5, 0.72, [para(run(val, 36, tone, bold=True, font=MONO))])
        c.text(x + 0.3, y + 0.92, cw - 0.5, 0.3, [para(run(lab, 11, INK3, bold=True, font=MONO, spc=1.4))])
        c.text(x + 0.3, y + 1.2, cw - 0.5, 0.3, [para(run(sub, 11.5, INK2))])
    c.rect(M, 5.9, 11.9, 0.9, fill=CARD2, line=LINE, line_w=1.0, radius=0.05)
    c.text(M + 0.32, 6.03, 4.0, 0.3, [para(run("STRAIGHT TALK", 11, WARN, bold=True, font=MONO, spc=1.8))])
    c.text(M + 0.32, 6.32, 11.3, 0.5,
           [para(run("These are simulated engines, since real run-to-failure data does not exist. The honest "
                     "claim is therefore signature separability and calibrated uncertainty, not a field-accuracy "
                     "figure. The system is advisory-only: it informs the crew and never actuates the engine.", 12, INK2))])
    footer(c)


def s_techstack(c):
    c.new_slide()
    header(c, 5, "The technology", "What we use, and what each part does.")
    c.text(M, 1.6, 11.7, 0.35,
           [para(run("None of this is exotic. Each layer is a proven, inspectable component with a single "
                     "role, and none of it requires a GPU to fly.", 14.5, INK2))])
    bands = [
        ("ON THE\nAIRCRAFT", [("SocketCAN + DBC", "decode the CAN engine bus in real time"),
                              ("ONNX Runtime", "compiled model, about 7 microseconds per step on a CPU")]),
        ("ESTIMATION\nCORE", [("Python + NumPy", "the mean-value physics model"),
                              ("Kalman filter", "optimal state estimation, rejects noise"),
                              ("CUSUM test", "sequential change detector"),
                              ("Gamma process", "first-passage life, error bars")]),
        ("DEEPER\nPHYSICS", [("PyTorch + FNO", "Fourier Neural Operator: fast surrogate for the head heat field"),
                             ("NVIDIA PhysicsNeMo", "GPU upgrade path for full-field physics, later")]),
        ("LINK +\nCOCKPIT", [("FastAPI + WebSocket", "stream live telemetry to the ground station"),
                             ("React + TypeScript", "the operator's real-time console")]),
    ]
    by, bh, bgap = 2.12, 1.12, 0.12
    for bi, (label, techs) in enumerate(bands):
        y = by + bi * (bh + bgap)
        c.rect(M, y, 11.9, bh, fill=CARD if bi % 2 else CARD2, line=LINE, line_w=1.0, radius=0.04)
        c.rect(M, y, 0.06, bh, fill=ACC)
        c.text(M + 0.26, y, 2.1, bh,
               [para(run(label, 11, ACC, bold=True, font=MONO, spc=1.2))], valign="middle")
        cx0 = M + 2.5
        cwid = 11.9 - 2.5 - 0.22
        k = len(techs)
        chw = (cwid - (k - 1) * 0.18) / k
        for ti, (name, role) in enumerate(techs):
            tx = cx0 + ti * (chw + 0.18)
            c.rect(tx, y + 0.15, chw, bh - 0.3, fill=None, line=LINE2, line_w=0.9, radius=0.08)
            c.text(tx + 0.16, y + 0.25, chw - 0.3, 0.35, [para(run(name, 12.5, INK, bold=True))])
            c.text(tx + 0.16, y + 0.58, chw - 0.32, 0.45, [para(run(role, 10, INK2))])
    footer(c)


def s_future(c):
    c.new_slide()
    header(c, 7, "What's next", "Where this goes.")
    stages = [("TODAY", "The full copilot: detect the fault, isolate the cause, predict the time, the "
               "any-airframe core, and a live cockpit.", ACC, ACCBG),
              ("NEXT", "Integrate a real engine bus in the loop, support more sensor types, and add complexity "
               "only where the simple version no longer suffices.", INK2, CARD),
              ("THE FLEET", "One approved core. Each airframe becomes a compact parameter file that keeps "
               "learning as it ages.", INK2, CARD)]
    cw = (11.9 - 2 * 0.3) / 3
    for i, (t, d, tc, bg) in enumerate(stages):
        x = M + i * (cw + 0.3)
        c.rect(x, 1.9, cw, 1.95, fill=bg, line=LINE2 if i == 0 else LINE, line_w=1.1, radius=0.06)
        c.text(x + 0.26, 2.12, cw - 0.5, 0.3, [para(run(t, 12, tc, bold=True, font=MONO, spc=1.6))])
        c.text(x + 0.26, 2.55, cw - 0.52, 1.2, [para(run(d, 12.5, INK2))])
        if i < 2:
            c.text(x + cw - 0.02, 1.9, 0.34, 1.95, [para(run("→", 18, INK4), align="center")], valign="middle")
    bl = [("Approve once, then add airframes by configuration", "The mathematics is certified a single time. "
           "A new airframe is a parameter file, not a new approval."),
          ("Honest about uncertainty", "A new airframe carries wider error bars until it has accumulated "
           "enough flight time. It never overstates its confidence.")]
    for i, (t, d) in enumerate(bl):
        y = 4.15 + i * 0.9
        c.rect(M, y + 0.06, 0.06, 0.66, fill=ACC)
        c.text(M + 0.24, y, 4.6, 0.7, [para(run(t, 13.5, INK, bold=True))])
        c.text(M + 5.05, y, 6.85, 0.8, [para(run(d, 12, INK2))])
    c.rect(M, 6.05, 11.9, 0.8, fill=ACCBG, line=LINE2, line_w=1.25, radius=0.05)
    c.text(M, 6.05, 11.9, 0.8,
           [para(run("An intelligent copilot built from trusted engineering: light enough to run on the "
                     "aircraft, and general enough to monitor any piston engine.", 15, ACC2, bold=True), align="center")], valign="middle")
    footer(c)


BUILDERS = [s_cover, s_problem, s_tradeoffs, s_arch, s_kernel, s_techstack, s_proof, s_future]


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
