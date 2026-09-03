"""Build the AeroΔ SIH idea deck inside the official template — light and dense.

    uv run tools/build_sih_pptx.py

Keeps the official template's light theme, section headings, branding, footer
and team ovals, and replaces each guidance box with a dense, card-based layout
that mirrors our design in a white theme (light panels, dark text, colour
accents — no dark blocks). Adds the technical-approach flowchart on slide 3 and
trims to six slides. Fill Team ID / Team Name on the title slide, then Save As
PDF to submit.
"""

from __future__ import annotations

import pathlib
import struct

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = pathlib.Path(__file__).resolve().parent.parent
TPL = ROOT / "SIH2025-IDEA-Presentation-Format.pptx"
OUT = ROOT / "reports" / "AeroDelta_SIH_Idea.pptx"
DIAGRAM = ROOT / "reports" / "figures" / "tech_approach_light.png"
CORNER = ROOT / "reports" / "figures" / "sih2026_corner.png"
BANNER = ROOT / "reports" / "figures" / "sih2026_logo.png"
EMU_W = 13.333
M = 0.45
W = EMU_W - 2 * M

# ---- light palette (white theme, no dark panels) ----
CARD = RGBColor(0xF1, 0xF4, 0xF7)
CARD2 = RGBColor(0xE9, 0xEE, 0xF3)
ACCBG = RGBColor(0xE6, 0xF0, 0xF7)
OKBG = RGBColor(0xE8, 0xF4, 0xEC)
LINE = RGBColor(0xD3, 0xDA, 0xE2)
LINE2 = RGBColor(0xBA, 0xC4, 0xCE)
INK = RGBColor(0x1E, 0x2A, 0x35)
INK2 = RGBColor(0x55, 0x62, 0x6E)
INK3 = RGBColor(0x7A, 0x87, 0x94)
ACC = RGBColor(0x2E, 0x6E, 0x8E)
ACC2 = RGBColor(0x21, 0x5F, 0x7C)
OK = RGBColor(0x3C, 0x8A, 0x61)
WARN = RGBColor(0xA9, 0x79, 0x1F)
SANS, MONO = "Segoe UI", "Consolas"


def run(text, size=13, color=INK, bold=False, font=SANS, spc=None):
    return {"text": text, "size": size, "color": color, "bold": bold, "font": font, "spc": spc}


def para(runs, align="left", sa=4.0):
    if isinstance(runs, dict):
        runs = [runs]
    return {"runs": runs, "align": align, "sa": sa}


class Canvas:
    """Draw rounded panels, text and images onto an existing template slide."""

    def __init__(self, slide):
        self.slide = slide

    def rect(self, x, y, w, h, fill=None, line=None, lw=1.0, radius=0.0):
        shp = self.slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE if radius > 0 else MSO_SHAPE.RECTANGLE,
            Inches(x), Inches(y), Inches(w), Inches(h))
        if radius > 0:
            try:
                shp.adjustments[0] = radius
            except Exception:
                pass
        if fill is None:
            shp.fill.background()
        else:
            shp.fill.solid(); shp.fill.fore_color.rgb = fill
        if line is None:
            shp.line.fill.background()
        else:
            shp.line.color.rgb = line; shp.line.width = Pt(lw)
        shp.shadow.inherit = False
        return shp

    def text(self, x, y, w, h, paras, valign="top", align="left"):
        tb = self.slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE,
                              "bottom": MSO_ANCHOR.BOTTOM}[valign]
        for i, pr in enumerate(paras):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER,
                           "right": PP_ALIGN.RIGHT}[pr.get("align", align)]
            p.space_after = Pt(pr.get("sa", 4.0))
            for rn in pr["runs"]:
                r = p.add_run()
                r.text = rn["text"]
                f = r.font
                f.size = Pt(rn.get("size", 13))
                f.bold = rn.get("bold", False)
                f.name = rn.get("font", SANS)
                f.color.rgb = rn.get("color", INK)
                if rn.get("spc"):
                    r._r.get_or_add_rPr().set("spc", str(int(rn["spc"] * 100)))
        return tb

    def image(self, path, x, y, w, h):
        self.slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))


def _png_size(path):
    with open(path, "rb") as f:
        head = f.read(26)
    return struct.unpack(">II", head[16:24])


def _shape(slide, name):
    for sh in slide.shapes:
        if sh.name == name:
            return sh
    return None


def _remove(slide, name):
    for sh in list(slide.shapes):
        if sh.name == name:
            sh._element.getparent().remove(sh._element)


def _replace_logo(slide):
    # swap the template's 2025 corner mark for the official SIH 2026 one
    for sh in list(slide.shapes):
        if sh.name == "Picture 2":
            l, t, h = sh.left, sh.top, sh.height
            sh._element.getparent().remove(sh._element)
            slide.shapes.add_picture(str(CORNER), l, t, height=h)
            return


def _bullet(c, x, yy, w, tone, lead, rest, size=11.5, h=0.9):
    c.text(x, yy, 0.24, 0.3, [para(run("–", size, tone, bold=True))])
    runs = [run(lead, size, INK, bold=True)] if lead else []
    runs.append(run(rest, size, INK2))
    c.text(x + 0.28, yy, w - 0.34, h, [para(runs)])


def s_solution(c):
    c.text(M, 1.42, W, 0.5,
           [para([run("AeroΔ ", 14, ACC, bold=True),
                  run("is an intelligent copilot for the engine. It runs a live, physics-based copy of the engine — "
                      "a digital twin — right beside the real one, and turns the gap between the two into a clear, "
                      "timely recommendation for the crew.", 14, INK2)])])
    cards = [
        ("What it does", ACC, [
            ("It predicts a healthy engine ", "on this exact flight, second by second — what every reading should be right now."),
            ("It runs four jobs from one model: ", "it stays in sync, spots trouble early, names the failing part, and estimates the time left."),
            ("It sends one plain verdict ", "to the ground station — continue the mission, return to base, or land now.")]),
        ("How it addresses the problem", OK, [
            ("It warns while there is still time: ", "it catches the slow drift long before the red-line, not after the damage is done."),
            ("It needs no failure history: ", "it learns from healthy flights alone — and no failure dataset exists for this engine."),
            ("It names the cause in plain terms, ", "so the crew sees which part is failing, not an unexplained alarm score.")]),
        ("Why it is different", ACC2, [
            ("It is a grey-box: ", "trusted engine physics plus a small, bounded learned part we can prove will never drift off or invent a reading."),
            ("It fits any airframe: ", "the same approved core moves to a new aircraft by changing only a few physical numbers."),
            ("It only ever advises: ", "it informs the crew and never takes control of the engine itself.")]),
    ]
    cw = (W - 2 * 0.3) / 3
    for i, (t, tone, pts) in enumerate(cards):
        x = M + i * (cw + 0.3)
        c.rect(x, 2.02, cw, 3.6, fill=CARD, line=LINE, lw=1.0, radius=0.04)
        c.rect(x, 2.02, 0.07, 3.6, fill=tone)
        c.text(x + 0.28, 2.16, cw - 0.5, 0.4, [para(run(t, 13.5, INK, bold=True))])
        yy = 2.72
        for lead, rest in pts:
            _bullet(c, x + 0.28, yy, cw - 0.5, tone, lead, rest, 10.5, 0.98)
            yy += 0.97
    c.rect(M, 5.74, W, 1.02, fill=ACCBG, line=LINE2, lw=1.0, radius=0.04)
    c.text(M + 0.3, 5.83, 4.5, 0.3, [para(run("THE DIFFERENCE", 11, ACC, bold=True, font=MONO, spc=1.6))])
    c.text(M + 0.3, 6.12, W - 0.6, 0.6,
           [para([run("A fixed red-line only trips after the limit is already crossed.  ", 12.5, INK2),
                  run("AeroΔ sees the trouble coming and flags it 400+ seconds earlier — real time to return or recover.", 12.5, INK, bold=True)])])


def s_technical(c):
    c.text(M, 1.44, 1.9, 0.3, [para(run("COLOUR KEY", 10, INK3, bold=True, font=MONO, spc=1.6))])
    for (col, lab), xx in zip([(ACC, "physics + deploy"), (OK, "safety rails + real bus"), (WARN, "the gap it watches")],
                              [M + 1.9, M + 4.5, M + 8.2]):
        c.rect(xx, 1.46, 0.17, 0.17, fill=col, radius=0.05)
        c.text(xx + 0.26, 1.42, 3.4, 0.3, [para(run(lab, 11, INK2))])
    iw, ih = _png_size(DIAGRAM)
    ry = 1.74
    dh = W * ih / iw
    c.image(DIAGRAM, M, ry, W, dh)
    cy = ry + dh + 0.14
    c.rect(M, cy, W, 6.78 - cy, fill=ACCBG, line=LINE2, lw=1.0, radius=0.04)
    c.text(M + 0.3, cy, W - 0.6, 6.78 - cy,
           [para([run("In plain terms:  ", 12, ACC, bold=True, font=MONO),
                  run("trusted engine physics does all the real work; a small, strictly-bounded and certified "
                      "learned part only sharpens it where the physics alone falls short — so the whole loop stays "
                      "fast, fully explainable, and safe to trust.", 12, INK2)])],
           valign="middle")


def s_feasibility(c):
    feas = [("Runs on the aircraft",
             "The compiled model is about eleven kilobytes and takes roughly seven millionths of a second per "
             "reading, on a single ordinary CPU with no graphics card — thousands of times faster than real time."),
            ("Reads the real engine bus",
             "It plugs into the aircraft's own CAN wiring bus — the same link the real avionics use — and decodes "
             "every signal with no loss of information and no loss of warning time."),
            ("Fits any airframe",
             "Moving to a new aircraft is just filling in a short file of physical numbers, and it can even learn "
             "those numbers from a single healthy flight.")]
    cw = (W - 2 * 0.3) / 3
    for i, (t, d) in enumerate(feas):
        x = M + i * (cw + 0.3)
        c.rect(x, 1.46, cw, 1.98, fill=OKBG, line=LINE, lw=1.0, radius=0.05)
        c.rect(x, 1.46, 0.07, 1.98, fill=OK)
        c.text(x + 0.26, 1.58, cw - 0.5, 0.4, [para(run(t, 12.5, INK, bold=True))])
        c.text(x + 0.26, 1.96, cw - 0.48, 1.4, [para(run(d, 10.5, INK2))])
    c.text(M, 3.56, W, 0.3, [para(run("THE HARD PARTS, AND HOW WE HANDLE THEM", 11, WARN, bold=True, font=MONO, spc=1.3))])
    risks = [("There is no real run-to-failure data.",
              "So we stay honest: we build our evidence from detailed physics simulation, and we claim only what we "
              "can defend — that the method separates faults cleanly and that its error bars are calibrated — never "
              "a field-accuracy figure we cannot back up."),
             ("Certifying an AI for flight is hard.",
              "Our core is provably stable on paper: its errors are guaranteed to shrink, never grow. The small "
              "learned part is strictly bounded and can be switched off, and the system only ever advises."),
             ("A single faulty sensor could mislead it.",
              "Every cylinder is cross-checked against the others, so one drifting sensor is simply out-voted; and "
              "when there are few sensors to compare, the system openly lowers its own confidence rather than guessing.")]
    ry = 3.85
    for r, d in risks:
        c.rect(M, ry, W, 0.95, fill=CARD, line=LINE, lw=1.0, radius=0.04)
        c.rect(M, ry, 0.07, 0.95, fill=WARN)
        c.text(M + 0.28, ry + 0.15, 3.45, 0.7, [para(run(r, 11.5, INK, bold=True))])
        c.text(M + 3.8, ry + 0.12, W - 4.05, 0.8, [para(run(d, 10, INK2))])
        ry += 0.99


def s_impact(c):
    cards = [("100%", "RIGHT FAULT", "correct cause, every run", OK),
             ("0", "FALSE ALARMS", "across 30 healthy flights", OK),
             ("1.000", "SEPARATION", "healthy vs faulty · 1.0 is perfect", OK),
             ("427 s", "LEAD TIME", "warning before a static red-line", ACC),
             ("88%", "HONEST RUL", "its error bars are calibrated", ACC),
             ("7 µs", "PER READING", "11 KB model, no GPU", ACC)]
    cw = (W - 2 * 0.28) / 3
    ch = 1.3
    for i, (val, lab, sub, tone) in enumerate(cards):
        col, row = i % 3, i // 3
        x = M + col * (cw + 0.28)
        y = 1.5 + row * (ch + 0.18)
        c.rect(x, y, cw, ch, fill=CARD, line=LINE, lw=1.0, radius=0.05)
        c.rect(x, y, 0.07, ch, fill=tone)
        c.text(x + 0.26, y + 0.13, cw - 0.5, 0.6, [para(run(val, 29, tone, bold=True, font=MONO))])
        c.text(x + 0.28, y + 0.73, cw - 0.5, 0.3, [para(run(lab, 10.5, INK3, bold=True, font=MONO, spc=1.3))])
        c.text(x + 0.28, y + 0.98, cw - 0.5, 0.3, [para(run(sub, 10.5, INK2))])
    bens = [("OPERATIONAL", "Those four hundred seconds are the difference between calmly bringing the aircraft "
             "home and losing it to a failure nobody saw coming."),
            ("ECONOMIC", "Fewer airframes are lost and fewer engines are pulled early, because upkeep follows the "
             "engine's real condition instead of a fixed calendar."),
            ("STRATEGIC · FLEET", "One approved core covers the whole fleet, and every aircraft carries its own "
             "health history as it ages — a true digital thread.")]
    by = 4.44
    for i, (t, d) in enumerate(bens):
        x = M + i * (cw + 0.28)
        c.rect(x, by, cw, 1.32, fill=CARD2, line=LINE, lw=1.0, radius=0.05)
        c.text(x + 0.24, by + 0.13, cw - 0.42, 0.3, [para(run(t, 10.5, ACC, bold=True, font=MONO, spc=1.2))])
        c.text(x + 0.24, by + 0.42, cw - 0.44, 0.84, [para(run(d, 10.5, INK2))])
    c.rect(M, 5.98, W, 0.78, fill=ACCBG, line=LINE2, lw=1.0, radius=0.04)
    c.text(M + 0.3, 5.98, W - 0.6, 0.78,
           [para([run("It also beats a comparable deep-learning model — an LSTM — on unfamiliar flights, scoring "
                      "0.93 against 0.62 with zero false alarms; ", 11, ACC2, bold=True),
                  run("and unlike that black box, every output here is bounded and can be explained.", 11, INK2)],
                 align="center")], valign="middle")


def s_references(c):
    cols = [
        ("PROBLEM STATEMENT", ACC, [
            ("SIH26054", " · DRDO · theme Robotics and Drones."),
            ("", "MALE UAVs fly 20+ hours on one small piston engine — no co-pilot, no second engine."),
            ("", "Real-time digital twin for engine health, fault prediction and mission reliability."),
            ("", "No public dataset covers this engine, its sensors and its fault families."),
            ("", "Smart India Hackathon 2026 · sih.gov.in.")]),
        ("METHODS, IN PLAIN TERMS", OK, [
            ("Kalman filter ", "— separates a true signal from sensor noise."),
            ("CUSUM ", "— flags a sustained drift, ignores a one-off spike."),
            ("Gamma-process ", "— turns gradual wear into a time-until-limit."),
            ("Split-conformal ", "— turns a guess into calibrated error bars."),
            ("Fourier Neural Operator ", "— fast learned heat field (Li et al., 2021)."),
            ("Contraction / ISS ", "— the proof the twin stays stable.")]),
        ("WHAT WE BUILT", ACC2, [
            ("", "Full pipeline: physics twin, detect, diagnose, remaining-life."),
            ("", "8-tab live console: twin, replay, thermal field, edge metrics."),
            ("", "Validation, robustness, baseline benchmark and edge-latency studies."),
            ("", "Real CAN-bus replay (HIL-lite) and a fleet digital-thread view."),
            ("", "Certified neural coupling and an unknown-fault gate.")]),
    ]
    cw = (W - 2 * 0.3) / 3
    ch = 4.6
    for i, (head, tone, items) in enumerate(cols):
        x = M + i * (cw + 0.3)
        c.rect(x, 1.5, cw, ch, fill=CARD, line=LINE, lw=1.0, radius=0.04)
        c.rect(x, 1.5, 0.07, ch, fill=tone)
        c.text(x + 0.26, 1.64, cw - 0.5, 0.3, [para(run(head, 10.5, ACC, bold=True, font=MONO, spc=1.3))])
        step = (ch - 0.78) / len(items)
        yy = 2.16
        for lead, rest in items:
            c.text(x + 0.26, yy, 0.2, 0.3, [para(run("·", 12, tone, bold=True))])
            runs = ([run(lead, 10.5, INK, bold=True)] if lead else []) + [run(rest, 10.5, INK2)]
            c.text(x + 0.46, yy, cw - 0.7, 0.9, [para(runs)])
            yy += step
    c.rect(M, 6.26, W, 0.5, fill=CARD2, line=LINE, lw=1.0, radius=0.04)
    c.text(M, 6.26, W, 0.5,
           [para(run("Advisory-only research demonstrator on a generic reference engine — no target-engine data "
                     "used, and no field-accuracy claim.", 10.5, INK2), align="center")], valign="middle")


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
    s = list(prs.slides)

    # title slide: bump the year to 2026 and fill the required fields
    title = _shape(s[0], "Title 7")
    if title is not None:
        for p in title.text_frame.paragraphs:
            for r in p.runs:
                if "2025" in r.text:
                    r.text = r.text.replace("2025", "2026")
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

    # content slides: drop the guidance box, draw a dense light layout
    for idx, fn in [(1, s_solution), (2, s_technical), (3, s_feasibility), (4, s_impact), (5, s_references)]:
        _remove(s[idx], "TextBox 8")
        fn(Canvas(s[idx]))

    # swap the corner mark to the official SIH 2026 logo on the content slides
    for sl in s[1:6]:
        _replace_logo(sl)

    # title slide: drop the corner mark (it collides with the big title) and
    # lay the full official partner banner along the bottom instead
    _remove(s[0], "Picture 2")
    bw, bh = _png_size(BANNER)
    wv = 7.6
    hv = wv * bh / bw
    s[0].shapes.add_picture(str(BANNER), Inches((EMU_W - wv) / 2), Inches(6.35), Inches(wv), Inches(hv))

    # trim the instructions slide (7) -> exactly six slides
    lst = prs.slides._sldIdLst
    lst.remove(list(lst)[6])

    prs.save(str(OUT))
    print(f"[ok] {OUT.relative_to(ROOT)}  ({len(prs.slides)} slides)")
    print("     -> fill Team ID / Team Name on the title slide, then export to PDF.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
