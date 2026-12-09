#!/usr/bin/env python3
"""Rebuild slides/ORCA_Lesson.pptx from the figures in ../figures.

    conda activate DFT                 # python-pptx and pillow are in environment.yml
    python slides/build_slides.py

The .pptx is directly editable in PowerPoint or Keynote; this script is only needed to rebuild it.
All numbers on the slides come from the runs stored in reference/ (ORCA 6.1.1).
If you rerun and numbers change, edit them here or directly in PowerPoint.
"""
import re
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
FIG = HERE.parent / "figures"
W, H = 13.333, 7.5
NEB_TIME = "9 min"

# ------------------------------------------------------------------ design tokens
NAVY = RGBColor(0x0F, 0x2A, 0x43)
NAVY2 = RGBColor(0x17, 0x3B, 0x5C)
INK = RGBColor(0x1D, 0x2B, 0x36)
MUTED = RGBColor(0x6B, 0x77, 0x80)
BLUE = RGBColor(0x1B, 0x6C, 0xA8)
TEAL = RGBColor(0x0F, 0x8B, 0x8D)
ORANGE = RGBColor(0xE0, 0x7A, 0x1F)
RED = RGBColor(0xC8, 0x37, 0x2D)
PAPER = RGBColor(0xF6, 0xF8, 0xFA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LINE = RGBColor(0xDD, 0xE3, 0xE8)
TINT_ORANGE = RGBColor(0xFD, 0xF1, 0xE4)
TINT_TEAL = RGBColor(0xE6, 0xF4, 0xF4)
TINT_BLUE = RGBColor(0xE8, 0xF1, 0xF8)
TINT_RED = RGBColor(0xFB, 0xEA, 0xE8)
CODE_BG = RGBColor(0x12, 0x22, 0x33)
CODE_FG = RGBColor(0xE6, 0xED, 0xF3)
CODE_DIM = RGBColor(0x8F, 0xA3, 0xB5)
CODE_HI = RGBColor(0xF2, 0xB2, 0x6B)
SOFT = RGBColor(0xC9, 0xD7, 0xE3)
SOFTER = RGBColor(0xA9, 0xBC, 0xCC)
SANS, MONO = "Helvetica Neue", "Menlo"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
BLANK = prs.slide_layouts[6]
state = dict(page=0, part="", total=41)


# ------------------------------------------------------------------ primitives
def rect(slide, x, y, w, h, fill=None, line=None, radius=None, alpha=None, shape=None):
    kind = shape or (MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE)
    s = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    s.shadow.inherit = False
    if radius:
        s.adjustments[0] = radius
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
        if alpha is not None:                       # transparency in % (python-pptx has no API for it)
            colour = s.fill._xPr.find(qn("a:solidFill"))[0]
            colour.append(colour.makeelement(qn("a:alpha"), {"val": str(int(alpha * 1000))}))
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(0.75)
    return s


def add_runs(par, content, size, color, font=SANS, bold=False):
    """Write text with **bold** and `code` segments."""
    for piece in re.split(r"(\*\*.+?\*\*|`.+?`)", content):
        if not piece:
            continue
        run = par.add_run()
        run.font.size = Pt(size)
        if piece.startswith("**"):
            run.text, run.font.bold, run.font.name = piece[2:-2], True, font
        elif piece.startswith("`"):
            run.text, run.font.bold, run.font.name = piece[1:-1], bold, MONO
            run.font.size = Pt(size * 0.9)
        else:
            run.text, run.font.bold, run.font.name = piece, bold, font
        run.font.color.rgb = color


def text(slide, x, y, w, h, lines, size=18, color=INK, bold=False, font=SANS, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, spacing=6, bullets=False, line_spacing=1.08):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    if isinstance(lines, str):
        lines = [lines]
    for k, line in enumerate(lines):
        par = frame.paragraphs[0] if k == 0 else frame.add_paragraph()
        par.alignment = align
        par.space_after = Pt(spacing)
        par.line_spacing = line_spacing
        if bullets:
            dot = par.add_run()
            dot.text = "●  "
            dot.font.size, dot.font.color.rgb, dot.font.name = Pt(size * 0.55), ORANGE, SANS
        add_runs(par, line, size, color, font, bold)
    return box


def picture(slide, name, x, y, w, h, card=True, pad=0.12):
    """Place figures/<name> inside the box, keeping its aspect ratio, on a white card."""
    if card:
        rect(slide, x, y, w, h, fill=WHITE, line=LINE, radius=0.03)
        x, y, w, h = x + pad, y + pad, w - 2 * pad, h - 2 * pad
    path = FIG / name
    iw, ih = Image.open(path).size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    slide.shapes.add_picture(str(path), Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))


def code(slide, x, y, w, lines, size=14, label=None):
    """Dark code card. Text after ' #' or ' <-' is dimmed; lines starting with '$ ' are commands."""
    line_h = size * 1.45 / 72
    height = 0.34 + len(lines) * line_h + (0.28 if label else 0)
    rect(slide, x, y, w, height, fill=CODE_BG, radius=min(0.12, 0.09 / height))
    top = y + 0.17
    if label:
        text(slide, x + 0.25, y + 0.13, w - 0.5, 0.25, label.upper(), size=9.5, color=CODE_DIM, bold=True)
        top += 0.28
    box = slide.shapes.add_textbox(Inches(x + 0.25), Inches(top), Inches(w - 0.4), Inches(len(lines) * line_h + 0.1))
    frame = box.text_frame
    frame.word_wrap = False
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    for k, line in enumerate(lines):
        par = frame.paragraphs[0] if k == 0 else frame.add_paragraph()
        par.line_spacing = 1.12
        command = line.startswith("$ ")
        body = line[2:] if command else line
        parts = re.split(r"(\s+(?:#|<-|<=).*$)", body, maxsplit=1)
        if body == "":
            parts = [" "]
        for j, piece in enumerate(parts):
            if piece == "":
                continue
            run = par.add_run()
            run.text = piece
            run.font.name, run.font.size = MONO, Pt(size)
            dim = j == 1 or piece.lstrip().startswith("#")
            run.font.color.rgb = CODE_DIM if dim else (CODE_HI if command else CODE_FG)
    return y + height


def table(slide, x, y, w, rows, widths, size=14, row_h=0.46, mono_first=False):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(row_h * len(rows)))
    tbl = shape.table
    tbl_pr = shape._element.graphic.graphicData.tbl.tblPr
    tbl_pr.set("bandRow", "0")
    tbl_pr.set("firstRow", "0")
    for j, cw in enumerate(widths):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(row_h)
        for j, value in enumerate(row):
            cell = tbl.cell(i, j)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left, cell.margin_right = Inches(0.14), Inches(0.1)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if i == 0 else (WHITE if i % 2 else PAPER)
            par = cell.text_frame.paragraphs[0]
            if i == 0:
                add_runs(par, str(value), size * 0.92, WHITE, bold=True)
            else:
                mono = mono_first and j == 0
                add_runs(par, str(value), size * (0.9 if mono else 1), INK, font=MONO if mono else SANS, bold=(j == 0 and not mono))
    return y + row_h * len(rows)


def callout(slide, x, y, w, h, label, body, kind="predict", size=17):
    colour, tint = {"predict": (ORANGE, TINT_ORANGE), "take": (TEAL, TINT_TEAL), "warn": (RED, TINT_RED), "info": (BLUE, TINT_BLUE)}[kind]
    rect(slide, x, y, w, h, fill=tint, radius=min(0.2, 0.1 / h))
    rect(slide, x, y + 0.14, 0.07, h - 0.28, fill=colour)
    text(slide, x + 0.28, y + 0.15, w - 0.5, 0.25, label.upper(), size=10.5, color=colour, bold=True)
    text(slide, x + 0.28, y + 0.46, w - 0.5, h - 0.52, body, size=size, color=INK, spacing=4)


def stat(slide, x, y, w, h, value, label, colour=BLUE, vsize=28):
    rect(slide, x, y, w, h, fill=WHITE, line=LINE, radius=min(0.2, 0.1 / h))
    rect(slide, x + 0.22, y + 0.2, 0.5, 0.06, fill=colour)
    text(slide, x + 0.22, y + 0.32, w - 0.35, 0.6, value, size=vsize, color=colour, bold=True)
    text(slide, x + 0.22, y + 0.32 + vsize / 72 * 1.5, w - 0.35, 0.7, label.split("\n"), size=13, color=MUTED, spacing=1)


def card(slide, x, y, w, h, title, body, colour=BLUE, number=None, size=16):
    rect(slide, x, y, w, h, fill=WHITE, line=LINE, radius=min(0.2, 0.12 / h))
    rect(slide, x + 0.25, y, w - 0.5, 0.08, fill=colour)
    if number is not None:
        rect(slide, x + 0.25, y + 0.32, 0.5, 0.5, fill=colour, shape=MSO_SHAPE.OVAL)
        text(slide, x + 0.25, y + 0.32, 0.5, 0.5, str(number), size=17, color=WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        text(slide, x + 0.9, y + 0.32, w - 1.1, 0.5, title, size=17, color=INK, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        ty = y + 1.02
    else:
        text(slide, x + 0.25, y + 0.3, w - 0.5, 0.4, title, size=18, color=colour, bold=True)
        ty = y + 0.85
    text(slide, x + 0.25, ty, w - 0.5, h - (ty - y) - 0.15, body, size=size, color=INK, spacing=6)


def pill_list(slide, items, colour, symbol=None, y0=1.65, size=17.5):
    for k, item in enumerate(items):
        y = y0 + k * 0.83
        rect(slide, 0.6, y, 12.1, 0.7, fill=WHITE, line=LINE, radius=0.3)
        rect(slide, 0.75, y + 0.12, 0.46, 0.46, fill=colour, shape=MSO_SHAPE.OVAL)
        text(slide, 0.75, y + 0.12, 0.46, 0.46, symbol or str(k + 1), size=15, color=WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        text(slide, 1.45, y, 11, 0.7, item, size=size, anchor=MSO_ANCHOR.MIDDLE)


# ------------------------------------------------------------------ slide templates
def new_slide(title, notes=None):
    slide = prs.slides.add_slide(BLANK)
    state["page"] += 1
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PAPER
    text(slide, 0.6, 0.36, 9, 0.28, state["part"].upper(), size=11, color=ORANGE, bold=True)
    text(slide, 0.6, 0.64, W - 1.2, 0.7, title, size=30, color=NAVY, bold=True)
    text(slide, 0.6, H - 0.42, 6, 0.25, "Hands-on molecular DFT with ORCA", size=10, color=MUTED)
    text(slide, W - 1.6, H - 0.42, 1.0, 0.25, str(state["page"]), size=10, color=MUTED, align=PP_ALIGN.RIGHT)
    rect(slide, 0, H - 0.07, W, 0.07, fill=LINE)
    rect(slide, 0, H - 0.07, W * state["page"] / state["total"], 0.07, fill=ORANGE)
    if notes:
        slide.notes_slide.notes_text_frame.text = notes
    return slide


def dark_slide():
    slide = prs.slides.add_slide(BLANK)
    state["page"] += 1
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = NAVY
    rect(slide, 8.6, -2.2, 7.5, 7.5, fill=TEAL, alpha=16, shape=MSO_SHAPE.OVAL)
    rect(slide, 10.4, 2.6, 5.6, 5.6, fill=BLUE, alpha=22, shape=MSO_SHAPE.OVAL)
    rect(slide, 7.9, 4.9, 3.0, 3.0, fill=ORANGE, alpha=14, shape=MSO_SHAPE.OVAL)
    return slide


def section(number, title, subtitle, items, runtime):
    state["part"] = f"Part {number} · {title}"
    slide = dark_slide()
    text(slide, 0.9, 1.1, 4, 2.0, f"{number:02d}", size=115, color=ORANGE, bold=True, line_spacing=0.9)
    rect(slide, 0.95, 3.4, 1.2, 0.07, fill=ORANGE)
    text(slide, 0.9, 3.65, 9.5, 0.9, title, size=42, color=WHITE, bold=True)
    text(slide, 0.9, 4.55, 9.5, 0.5, subtitle, size=20, color=SOFT)
    text(slide, 0.9, 5.4, 9.5, 1.3, items, size=15, color=SOFTER, spacing=4)
    pill = rect(slide, W - 3.3, 0.7, 2.5, 0.5, fill=NAVY2, radius=0.5)
    pill.line.color.rgb = RGBColor(0x3A, 0x5A, 0x78)
    pill.line.width = Pt(0.75)
    text(slide, W - 3.3, 0.7, 2.5, 0.5, f"run time  {runtime}", size=12.5, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


# ================================================================== slides
s = dark_slide()
text(s, 0.9, 1.0, 8, 0.3, "DFT MINI-COURSE  ·  LESSON 1", size=13, color=ORANGE, bold=True)
text(s, 0.9, 1.9, 9.5, 2.3, ["Hands-on molecular DFT", "with ORCA"], size=54, color=WHITE, bold=True, spacing=0, line_spacing=1.0)
rect(s, 0.95, 4.3, 1.4, 0.08, fill=ORANGE)
text(s, 0.9, 4.6, 8.6, 0.9, "From convergence tests to spectra, orbitals, excited states and reaction barriers", size=21, color=SOFT)
text(s, 0.9, 6.45, 9, 0.3, "ORCA 6.1  ·  PBE0  ·  every number on these slides was computed for this course", size=12.5, color=SOFTER)
state["part"] = "Overview"

s = new_slide("What we do today", notes="All commands are in COMMANDS.md / COMMANDS.pdf; the same steps are in ORCA_Lesson.ipynb. "
              "Start the two long jobs now, each in its own terminal: benzene (block 3.5) and the NEB (blocks 7.1-7.2).")
parts = [("Convergence tests", "basis, grid, SCF threshold", "H₂O", "45 s", BLUE),
         ("SCF, forces, geometry", "energy, gradient, optimization", "H₂O", "25 s", BLUE),
         ("Vibrations", "vDOS, IR and Raman", "H₂O · CO₂ · benzene", "8 min", TEAL),
         ("Electronic structure", "levels, pDOS, density, orbitals", "H₂O · benzene", "30 s", TEAL),
         ("Excited states", "TDDFT, UV/Vis spectrum", "formaldehyde", "25 s", ORANGE),
         ("More ORCA", "solvent, open shell, bond scan", "H₂O · NO · HCl", "1 min", ORANGE),
         ("Reaction path", "NEB, transition state, barrier", "HCN → HNC", NEB_TIME, RED)]
for k, (title, sub, system, time, colour) in enumerate(parts):
    x, y = 0.6 + (k % 4) * 3.07, 1.65 + (k // 4) * 2.45
    rect(s, x, y, 2.9, 2.25, fill=WHITE, line=LINE, radius=0.06)
    rect(s, x + 0.22, y, 2.46, 0.08, fill=colour)
    text(s, x + 0.22, y + 0.25, 1.2, 0.6, f"{k + 1:02d}", size=30, color=colour, bold=True)
    text(s, x + 1.5, y + 0.38, 1.2, 0.3, time, size=11, color=MUTED, align=PP_ALIGN.RIGHT)
    text(s, x + 0.22, y + 0.98, 2.5, 0.4, title, size=16, color=INK, bold=True)
    text(s, x + 0.22, y + 1.34, 2.5, 0.5, sub, size=12, color=MUTED)
    text(s, x + 0.22, y + 1.82, 2.5, 0.3, system, size=12, color=colour, bold=True)
callout(s, 0.6 + 3 * 3.07, 1.65 + 2.45, 2.9, 2.25, "every step", ["**run**", "→ **find** the number in the output", "→ **plot**"], kind="take", size=14.5)

s = new_slide("After this lesson you can")
pill_list(s, ["Write and run an ORCA input, and check that it finished correctly.",
              "Design a convergence test for the quantity you want to report.",
              "Extract energies, forces, levels and frequencies from the raw output.",
              "Build and read a pDOS, a vDOS, an IR, a Raman and a UV/Vis spectrum.",
              "Export and view the electron density, the HOMO and the LUMO.",
              "Find a transition state and a barrier with a nudged elastic band."], NAVY)

s = new_slide("How ORCA works")
flow = [("name.inp", ["your input:", "method, basis, geometry"], BLUE), ("orca name.inp > name.out", ["one command,", "one folder per calculation"], NAVY),
        ("name.out", ["text: everything", "you need to read"], TEAL)]
for k, (head, sub, colour) in enumerate(flow):
    x = 0.6 + k * 4.25
    rect(s, x, 1.7, 3.6, 1.55, fill=WHITE, line=LINE, radius=0.08)
    rect(s, x + 0.25, 1.7, 3.1, 0.08, fill=colour)
    text(s, x + 0.2, 1.98, 3.2, 0.4, head, size=14 if k == 1 else 18, color=colour, bold=True, font=MONO, align=PP_ALIGN.CENTER)
    text(s, x + 0.2, 2.5, 3.2, 0.7, sub, size=13, color=MUTED, align=PP_ALIGN.CENTER, spacing=1)
    if k < 2:
        text(s, x + 3.6, 2.12, 0.65, 0.6, "→", size=30, color=ORANGE, bold=True, align=PP_ALIGN.CENTER)
table(s, 0.6, 3.65, 7.4, [["File", "Content"], ["name.gbw", "orbitals (binary): restart, cube files"], ["name.xyz", "final geometry, Å"],
                          ["name.engrad", "energy and gradient"], ["name.hess", "Hessian, frequencies, normal modes"]],
      widths=[2.2, 5.2], size=14, row_h=0.47, mono_first=True)
callout(s, 8.4, 3.65, 4.3, 1.2, "always check the last line", ["`ORCA TERMINATED NORMALLY`"], kind="warn", size=14.5)
callout(s, 8.4, 5.0, 4.3, 1.0, "helper used today", ["`bash scripts/run.sh folder/name.inp`"], kind="info", size=12.5)

s = new_slide("Anatomy of an input")
code(s, 0.6, 1.7, 7.3, ["! PBE0 def2-TZVP RIJCOSX def2/J DEFGRID3 TightSCF SP", "%maxcore 1000", "", "* xyz 0 1",
                        "O   0.000000  0.000000  0.000000", "H   0.757000  0.000000  0.586000", "H  -0.757000  0.000000  0.586000", "*"],
     size=14.5, label="water_sp.inp")
for k, (head, body, colour) in enumerate([("!  keyword line", "functional, basis, approximations, grid, SCF threshold, job type", BLUE),
                                          ("%block … end", "detailed options: memory, properties, scans, NEB", TEAL),
                                          ("* xyz 0 1 … *", "coordinates in Å, charge 0, multiplicity 2S+1 = 1", ORANGE)]):
    y = 1.7 + k * 1.2
    rect(s, 8.2, y, 4.5, 1.05, fill=WHITE, line=LINE, radius=0.1)
    rect(s, 8.2, y + 0.15, 0.07, 0.75, fill=colour)
    text(s, 8.45, y + 0.13, 4.1, 0.3, head, size=14, color=colour, bold=True, font=MONO)
    text(s, 8.45, y + 0.47, 4.1, 0.55, body, size=12.5, color=INK)
text(s, 0.6, 5.45, 12.1, 1.3, ["**PBE0**: hybrid functional, 25 % exact exchange.   **def2-TZVP**: orbital basis set.",
                              "**RIJCOSX def2/J**: fast Coulomb and exchange integrals.   **SP**: single point, the nuclei do not move."],
     size=15.5, bullets=True, spacing=8)

s = new_slide("Map of an ORCA output", notes="Full walk-through with excerpts: OUTPUT_GUIDE.pdf. Line numbers are those of "
              "reference/2_scf_geometry/a_single_point/water_sp.out (1051 lines).")
table(s, 0.6, 1.6, 12.1, [["Line", "Search for", "What you read there"],
                          ["197", "INPUT FILE", "your input, copied: proof of what was run"],
                          ["219", "CARTESIAN COORDINATES (ANGSTROEM)", "geometry used"],
                          ["248", "BASIS SET INFORMATION", "primitives → contracted functions, per element"],
                          ["360", "DFT GRID GENERATION", "integration grid, number of points"],
                          ["451", "SCF SETTINGS", "functional, charge, multiplicity, electrons, thresholds"],
                          ["573", "ORCA LEAN-SCF", "SCF iterations → SCF CONVERGED AFTER n CYCLES"],
                          ["611", "TOTAL SCF ENERGY", "energy and its components (Eh and eV)"],
                          ["648", "ORBITAL ENERGIES", "Kohn–Sham levels and occupations"],
                          ["671", "MULLIKEN / LOEWDIN / MAYER", "atomic charges, bond orders"],
                          ["809", "FINAL SINGLE POINT ENERGY", "the energy to quote"],
                          ["823", "CARTESIAN GRADIENT", "gradient = − forces (Eh/bohr)"],
                          ["910", "DIPOLE MOMENT", "dipole in a.u. and Debye"],
                          ["end", "ORCA TERMINATED NORMALLY", "must be the last line"]], widths=[0.9, 5.2, 6.0], size=12.5, row_h=0.37)

s = new_slide("Extra blocks for other job types")
table(s, 0.6, 1.65, 12.1, [["Job", "Search for", "What you read there"],
                           ["Opt", "Geometry convergence", "tests on energy, gradient and step with YES / NO"],
                           ["Opt", "THE OPTIMIZATION HAS CONVERGED", "must be there; the last FINAL SINGLE POINT ENERGY is the result"],
                           ["Freq", "VIBRATIONAL FREQUENCIES", "3N values in cm⁻¹; first 6 (or 5) are zero; negative = imaginary"],
                           ["Freq", "IR SPECTRUM / RAMAN SPECTRUM", "intensity in km/mol / activity in Å⁴/amu"],
                           ["TDDFT", "EXCITED STATES (SINGLETS)", "energy of each state and its orbital transitions"],
                           ["TDDFT", "ABSORPTION SPECTRUM VIA TRANSITION …", "eV, nm and oscillator strength: the UV/Vis spectrum"],
                           ["NEB", "PATH SUMMARY FOR NEB-TS", "energy of every image and of the transition state"]],
      widths=[1.2, 4.9, 6.0], size=14, row_h=0.52)
text(s, 0.6, 6.15, 12.1, 0.4, "Full guide with real excerpts of every block:  `OUTPUT_GUIDE.pdf`", size=14.5, color=MUTED)

# ================================================================== part 1
section(1, "Convergence tests", "Which basis set, grid and SCF threshold do I need?",
        ["Gaussian basis sets instead of a plane-wave cutoff", "Three controlled series on water", "Converge the quantity you report"], "45 s")

s = new_slide("Gaussians, not plane waves")
end = table(s, 0.6, 1.7, 12.1, [["ORCA keyword", "Controls", "Plane-wave analogue"],
                                ["def2-SVP → def2-TZVP → def2-QZVP", "flexibility of the orbitals", "wavefunction cutoff"],
                                ["DEFGRID1 → DEFGRID3", "integration grid for XC (and COSX)", "density cutoff / FFT grid"],
                                ["LooseSCF → VeryTightSCF", "SCF stopping threshold", "conv_thr"]],
            widths=[4.8, 4.3, 3.0], size=15.5, row_h=0.6, mono_first=True)
text(s, 0.6, end + 0.45, 12.1, 2.2, ["There is no cutoff to increase smoothly: a basis set is a **discrete choice**.",
                                    "A larger basis usually lowers the total energy (variational). A finer grid can move it either way.",
                                    "SVP, TZVP, QZVP = 2, 3, 4 functions per valence orbital, plus polarization functions."],
     size=17.5, bullets=True, spacing=12)

s = new_slide("What a Gaussian basis function looks like", notes="Details in BASIS_SET_NOTES.md. Figure made by scripts/plot_basis.py "
              "from the exponents printed by ORCA with ! PrintBasis.")
picture(s, "basis_O_contraction.png", 0.6, 1.65, 8.5, 5.05)
callout(s, 9.35, 1.65, 3.35, 2.4, "contraction", ["One basis function = fixed sum of several Gaussians e^(−αr²). All integrals are analytic."], kind="info", size=14)
callout(s, 9.35, 4.3, 3.35, 2.4, "why several", ["One Gaussian has no cusp at the nucleus and decays too fast."], kind="take", size=14)

s = new_slide("def2-SVP → def2-TZVP → def2-QZVP on oxygen")
picture(s, "basis_O_radial.png", 0.6, 1.65, 12.1, 3.75)
for k, (value, label, colour) in enumerate([("24", ["basis functions", "for H₂O, SVP"], BLUE), ("43", ["with def2-TZVP"], TEAL), ("117", ["with def2-QZVP"], ORANGE)]):
    rect(s, 0.6 + k * 2.55, 5.6, 2.4, 1.05, fill=WHITE, line=LINE, radius=0.1)
    text(s, 0.8 + k * 2.55, 5.66, 0.95, 0.9, value, size=26, color=colour, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 1.72 + k * 2.55, 5.66, 1.25, 0.9, label, size=10.5, color=MUTED, anchor=MSO_ANCHOR.MIDDLE, spacing=0)
text(s, 8.4, 5.68, 4.3, 1.0, "More functions per valence orbital, and more polarization shells (d, then f, then g).", size=14)

s = new_slide("The test", notes="Ask for the prediction before running. Run blocks 1.3 and 1.4 of the command sheet (45 s).")
text(s, 0.6, 1.7, 7.0, 2.8, ["H₂O, PBE0, fixed geometry.", "**One knob changes per series**, the others stay fixed.",
                             "Reference = the most expensive case of each series.",
                             "Basis series: also a linear H₂O, to follow an energy **difference**:  ΔE = E(linear) − E(bent)"],
     size=17, bullets=True, spacing=12)
callout(s, 8.0, 1.7, 4.7, 1.75, "predict", ["Which converges faster with the basis: **E** or **ΔE**?"], size=18)
code(s, 0.6, 4.9, 12.1, ["$ bash scripts/run.sh 1_convergence/*/*/*.inp      # 13 jobs, 45 s", "$ python3 scripts/convergence.py                   # table + figure"],
     size=15, label="terminal")

s = new_slide("Result: difference from the reference")
picture(s, "convergence.png", 0.6, 1.65, 12.1, 5.05)

s = new_slide("Decision")
stat(s, 0.6, 1.7, 2.85, 1.75, "+2998 meV", "total energy, def2-SVP\nagainst def2-QZVP", RED, vsize=25)
stat(s, 3.65, 1.7, 2.85, 1.75, "+24.5 meV", "E(linear) − E(bent)\nsame comparison", TEAL, vsize=25)
stat(s, 6.7, 1.7, 2.85, 1.75, "0.06 meV", "DEFGRID2 against\nDEFGRID3", BLUE, vsize=25)
stat(s, 9.75, 1.7, 2.95, 1.75, "3·10⁻⁶ meV", "TightSCF against\nVeryTightSCF", BLUE, vsize=25)
text(s, 0.6, 3.85, 7.3, 2.7, ["The error on the energy **difference** is 20 to 100 times smaller than on the total energy.",
                             "Grid and SCF errors are already below 1 meV at `DEFGRID2` and `NormalSCF`.",
                             "The largest basis is a reference, **not** the exact limit."], size=18.5, bullets=True, spacing=14)
callout(s, 8.3, 3.85, 4.4, 1.5, "we continue with", ["`def2-TZVP  DEFGRID3  TightSCF`"], kind="take", size=14.5)

# ================================================================== part 2
section(2, "SCF energy, forces, geometry", "Single point, gradient and optimization of water",
        ["Read the SCF iterations and the final energy", "Gradient and forces with EnGrad", "Follow a geometry optimization"], "25 s")

s = new_slide("SCF energy in the output")
code(s, 0.6, 1.7, 12.1, ["Iteration    Energy (Eh)           Delta-E    RMSDP     MaxDP",
                         "    1    -76.2812699055770338     0.00e+00  5.12e-03  5.46e-02",
                         "    2    -76.3267664579926759    -4.55e-02  3.07e-03  3.19e-02",
                         "   ...",
                         "          *           SCF CONVERGED AFTER   9 CYCLES          *",
                         "",
                         "FINAL SINGLE POINT ENERGY       -76.372161132656          <- the number to quote"], size=13.5, label="water_sp.out")
code(s, 0.6, 4.75, 12.1, ['$ grep "SCF CONVERGED AFTER\\|FINAL SINGLE POINT ENERGY" water_sp.out'], size=14, label="terminal")
text(s, 0.6, 5.95, 12.1, 0.9, ["Energies are in hartree:  **1 Eh = 27.2114 eV**.   Only differences between runs with the same settings have a meaning."],
     size=17, bullets=True)

s = new_slide("Forces")
code(s, 0.6, 1.7, 5.9, ["CARTESIAN GRADIENT", "", " 1  O  :  -0.007243994  -0.050598378  ...", " 2  H  :   0.028249079  -0.004781686  ...",
                        " 3  H  :  -0.021005085   0.055380064  ..."], size=12.5, label="water_sp.out")
text(s, 0.6, 4.15, 5.9, 2.2, ["Keyword `EnGrad`.", "ORCA prints the **gradient** ∂E/∂R in Eh/bohr.", "Force = − gradient.", "1 Eh/bohr = 51.42 eV/Å."],
     size=15.5, bullets=True, spacing=9)
picture(s, "water_sp_forces.png", 6.8, 1.7, 5.9, 3.3)
stat(s, 6.8, 5.15, 2.85, 1.5, "3.05 eV/Å", "largest force: H of the\nstretched bond", RED, vsize=24)
stat(s, 9.85, 5.15, 2.85, 1.5, "0", "sum of the forces\non the three atoms", TEAL, vsize=24)

s = new_slide("Geometry optimization")
picture(s, "water_opt_opt.png", 0.6, 1.65, 12.1, 3.2)
text(s, 0.6, 5.15, 7.6, 1.6, ["Loop:  SCF → gradient → move the atoms, until gradient and step are small.",
                             "Check the line `THE OPTIMIZATION HAS CONVERGED`."], size=15.5, bullets=True, spacing=9)
stat(s, 8.5, 5.05, 2.0, 1.6, "0.9595 Å", "O–H bond\nPBE0/def2-TZVP", BLUE, vsize=20)
stat(s, 10.7, 5.05, 2.0, 1.6, "105.07°", "H–O–H angle", TEAL, vsize=20)

# ================================================================== part 3
section(3, "Vibrations", "vDOS, IR and Raman spectra",
        ["Harmonic frequencies from the Hessian", "Which modes are IR active, which Raman active", "Is the Raman spectrum converged with the basis?"], "8 min")

s = new_slide("From the Hessian to three spectra")
card(s, 0.6, 1.7, 3.9, 2.6, "vDOS", ["Every mode counts 1.", "No selection rule.", "g(ω) = Σₖ δ(ω − ωₖ)"], colour=MUTED)
card(s, 4.72, 1.7, 3.9, 2.6, "IR", ["The mode must change the **dipole moment** μ.", "Intensity in km/mol."], colour=RED)
card(s, 8.84, 1.7, 3.86, 2.6, "Raman", ["The mode must change the **polarizability** α.", "Activity in Å⁴/amu."], colour=BLUE)
code(s, 0.6, 4.6, 12.1, ["! PBE0 def2-TZVP RIJCOSX def2/J DEFGRID3 TightSCF TightOpt Freq", "%elprop Polar 1 end        # polarizability → Raman activities"],
     size=14.5, label="input")
text(s, 0.6, 6.25, 12.1, 0.4, "Each mode is drawn as a Gaussian. Its width is a plotting choice, not a physical linewidth.", size=14, color=MUTED)

s = new_slide("Water: 3 modes", notes="Modes 0-5 in the output are zero: translations and rotations. No imaginary frequency: minimum.")
picture(s, "water_freq_spectra.png", 0.6, 1.65, 6.9, 5.05)
table(s, 7.8, 1.65, 4.9, [["mode", "cm⁻¹", "IR", "Raman"], ["bend", "1622.9", "81.9", "4.7"], ["sym. stretch", "3850.7", "6.2", "75.9"],
                          ["antisym. stretch", "3957.9", "49.6", "34.0"]], widths=[1.9, 1.0, 1.0, 1.0], size=12.5, row_h=0.46)
text(s, 7.8, 3.58, 4.9, 0.3, "IR in km/mol, Raman activity in Å⁴/amu", size=10.5, color=MUTED)
text(s, 7.8, 4.05, 4.9, 1.2, ["All modes are IR and Raman active.", "Harmonic values: real spectra are anharmonic."], size=14.5, bullets=True, spacing=7)
callout(s, 7.8, 5.3, 4.9, 1.4, "warning", ["Raman activities are not converged with def2-TZVP: see the exercise."], kind="warn", size=13.5)

s = new_slide("CO₂: predict first", notes="Let students answer before showing the run. Mutual exclusion: with a centre of symmetry no mode is active in both.")
callout(s, 0.6, 1.65, 5.3, 2.05, "predict", ["4 modes. The molecule has a centre of symmetry.", "**Which modes are in IR? Which in Raman?**"], size=15)
table(s, 0.6, 3.95, 5.3, [["cm⁻¹", "IR km/mol", "Raman Å⁴/amu"], ["687.2 (×2) bend", "32.7", "0.0"], ["1394.0 sym.", "0.0", "17.1"], ["2453.4 antisym.", "660.6", "0.0"]],
      widths=[2.3, 1.4, 1.6], size=13, row_h=0.48)
text(s, 0.6, 6.1, 5.3, 0.6, "No mode is active in both: **mutual exclusion**.", size=15)
picture(s, "co2_freq_spectra.png", 6.2, 1.65, 6.5, 5.05)

s = new_slide("Benzene: 30 modes", notes="Many vDOS peaks are in neither spectrum (silent modes). For a crystal the vDOS needs phonons "
              "on a q-grid over the Brillouin zone: a Gamma-only calculation is not enough.")
picture(s, "benzene_freq_spectra.png", 0.6, 1.65, 6.9, 5.05)
stat(s, 7.8, 1.65, 1.5, 1.5, "30", "modes in\nthe vDOS", MUTED, vsize=24)
stat(s, 9.5, 1.65, 1.5, 1.5, "4", "lines\nin IR", RED, vsize=24)
stat(s, 11.2, 1.65, 1.5, 1.5, "7", "lines\nin Raman", BLUE, vsize=24)
text(s, 7.8, 3.45, 4.9, 2.1, ["No mode is in both: centre of symmetry.", "11 modes are in neither: **silent modes**.", "A measured IR or Raman spectrum is not the vDOS."],
     size=14.5, bullets=True, spacing=8)
callout(s, 7.8, 5.55, 4.9, 1.15, "solids", ["The vDOS needs phonons over the whole Brillouin zone."], kind="info", size=13)

s = new_slide("Exercise: is the Raman spectrum converged?", notes="Command sheet block 3.6. Ask for the prediction first.")
callout(s, 0.6, 1.65, 12.1, 1.15, "predict", ["Same water job with diffuse functions (`def2-TZVPD`, 43 → 58 functions). What changes more: the frequencies or the Raman activities?"], size=15)
end = table(s, 0.6, 3.05, 12.1, [["H₂O, PBE0", "def2-TZVP", "def2-TZVPD"],
                                 ["frequencies (cm⁻¹)", "1622.9 / 3850.7 / 3957.9", "1630.9 / 3849.0 / 3952.6"],
                                 ["IR intensity (km/mol)", "81.9 / 6.2 / 49.6", "78.8 / 5.2 / 65.3"],
                                 ["Raman activity (Å⁴/amu)", "4.74 / 75.9 / 34.0", "0.62 / 98.5 / 25.5"],
                                 ["isotropic polarizability (a.u.)", "6.58", "9.60"]], widths=[4.5, 3.8, 3.8], size=15, row_h=0.5)
callout(s, 0.6, end + 0.25, 12.1, 1.15, "take home", ["A basis is converged **for a property**, not in general. Which modes are active is fixed by symmetry; how strong they are is not converged."],
        kind="take", size=14.5)

# ================================================================== part 4
section(4, "Electronic structure", "Energy levels, pDOS, density, HOMO and LUMO",
        ["Discrete levels and their atomic character", "Cube files with orca_plot", "3D views in VESTA or Avogadro"], "30 s")

s = new_slide("Levels and pDOS of a molecule")
text(s, 0.6, 1.7, 7.2, 3.4, ["A molecule has **discrete** Kohn–Sham levels εᵢ.", "A DOS is the same levels drawn with a Gaussian g of chosen width.",
                             "w(i,A): Löwdin weight of atom/shell A in orbital i, printed by ORCA.", "Energy zero = vacuum level."],
     size=18, bullets=True, spacing=13)
rect(s, 8.1, 1.7, 4.6, 1.75, fill=WHITE, line=LINE, radius=0.07)
text(s, 8.3, 1.8, 4.2, 1.55, ["DOS(E) = Σᵢ 2 g(E − εᵢ)", "pDOS_A(E) = Σᵢ 2 w(i,A) g(E − εᵢ)"], size=15.5, color=NAVY, bold=True, spacing=12, anchor=MSO_ANCHOR.MIDDLE)
callout(s, 8.1, 3.7, 4.6, 1.3, "careful", ["The Kohn–Sham gap is not the optical gap."], kind="warn", size=14.5)
code(s, 0.6, 5.3, 12.1, ["%output", "  Print[P_ReducedOrbPopMO_L] 1     # atom and shell weights of every orbital", "end"], size=13.5, label="input")

s = new_slide("Water: levels and pDOS")
picture(s, "water_orbitals_levels_pdos.png", 0.6, 1.65, 8.0, 5.05)
stat(s, 8.9, 1.65, 3.8, 1.5, "95 % O-p", "HOMO: oxygen lone pair", BLUE, vsize=24)
stat(s, 8.9, 3.35, 3.8, 1.65, "78 % H-s", "LUMO: positive energy,\nnot a bound state", RED, vsize=24)
stat(s, 8.9, 5.2, 3.8, 1.5, "9.75 eV", "Kohn–Sham gap", TEAL, vsize=24)

s = new_slide("Water: density, HOMO, LUMO", notes="Open the cube files live in VESTA: open -a VESTA file.cube, then Properties > Isosurfaces.")
for k, (name, label) in enumerate((("density", "electron density"), ("HOMO", "HOMO"), ("LUMO", "LUMO"))):
    x = 0.6 + 4.1 * k
    picture(s, f"water_orbitals_{name}.png", x, 1.65, 3.9, 3.5)
    text(s, x, 5.22, 3.9, 0.3, label, size=13, color=MUTED, bold=True, align=PP_ALIGN.CENTER)
code(s, 0.6, 5.65, 12.1, ["$ bash scripts/make_cubes.sh 4_electronic_structure/a_water/water_orbitals.out     # orca_plot → cube files",
                          "$ open -a VESTA 4_electronic_structure/a_water/water_orbitals_HOMO.cube"], size=12.5)

s = new_slide("Benzene: π orbitals")
picture(s, "benzene_orbitals_levels_pdos.png", 0.6, 1.65, 7.6, 5.05)
picture(s, "benzene_orbitals_HOMO.png", 8.45, 1.65, 4.25, 3.3)
text(s, 8.45, 5.15, 4.25, 1.6, ["HOMO and LUMO are **degenerate pairs**.", "Both are 90–96 % C-p: π and π*.", "Kohn–Sham gap 7.17 eV (def2-SVP)."], size=13.5, bullets=True, spacing=6)

# ================================================================== part 5
section(5, "Excited states", "TDDFT and the UV/Vis spectrum of formaldehyde",
        ["Vertical excitation energies and oscillator strengths", "Bright and dark states", "Excitation energy against Kohn–Sham gap"], "25 s")

s = new_slide("TDDFT in one slide")
text(s, 0.6, 1.7, 6.6, 3.3, ["Ground-state DFT gives orbital energies εᵢ.", "Light absorption = response of the density to an oscillating field: **TDDFT**.",
                             "Result: excited states with energy Eₙ and oscillator strength fₙ.", "**Vertical** excitation: the nuclei do not move.",
                             "TDA = Tamm–Dancoff approximation (simpler, usually close)."], size=17, bullets=True, spacing=11)
code(s, 7.5, 1.7, 5.2, ["! PBE0 def2-TZVP ... SP", "%tddft", "  NRoots 6     # number of states", "  TDA true", "end"], size=14, label="input")
code(s, 0.6, 5.25, 12.1, ["STATE  1:  E=   0.146835 au      3.996 eV    32226.6 cm**-1",
                          "     7a ->   8a  :     0.995616          <- orbital 7 (HOMO) to orbital 8 (LUMO), weight 99.6 %"], size=13, label="output")

s = new_slide("Formaldehyde: UV/Vis spectrum")
picture(s, "formaldehyde_tddft_uvvis.png", 0.6, 1.65, 7.4, 4.1)
table(s, 8.25, 1.65, 4.45, [["state", "eV", "f", "character"], ["1", "3.996", "0.000", "HOMO → LUMO"], ["2", "8.220", "0.109", "HOMO → LUMO+1"],
                            ["3", "9.174", "0.000", "HOMO−2 → LUMO"], ["4", "9.348", "0.037", "HOMO → LUMO+2"]],
      widths=[0.7, 0.85, 0.8, 2.1], size=12, row_h=0.44)
callout(s, 8.25, 4.1, 4.45, 1.65, "dark state", ["State 1 has f = 0: it does not absorb light."], kind="warn", size=14)
text(s, 0.6, 5.95, 12.1, 0.8, ["Sticks = oscillator strength f. Curve = Gaussian broadening (plotting choice).",
                              "Full TDDFT instead of TDA: state 1 at 3.963 eV, f(state 2) = 0.100."], size=14, bullets=True, spacing=5)

s = new_slide("State 1 is n → π*", notes="HOMO: oxygen lone pair in the molecular plane. LUMO: pi* perpendicular to the plane. "
              "States above about 8 eV are Rydberg-like and need diffuse functions: not tested here.")
picture(s, "formaldehyde_tddft_HOMO.png", 0.6, 1.65, 4.1, 4.1)
picture(s, "formaldehyde_tddft_LUMO.png", 4.9, 1.65, 4.1, 4.1)
text(s, 0.6, 5.88, 4.1, 0.3, "HOMO: lone pair n on oxygen", size=13, color=MUTED, bold=True, align=PP_ALIGN.CENTER)
text(s, 4.9, 5.88, 4.1, 0.3, "LUMO: π* of C=O", size=13, color=MUTED, bold=True, align=PP_ALIGN.CENTER)
stat(s, 9.3, 1.65, 3.4, 1.5, "6.50 eV", "Kohn–Sham gap", MUTED, vsize=24)
stat(s, 9.3, 3.35, 3.4, 1.5, "4.00 eV", "first excitation (TDDFT)", ORANGE, vsize=24)
callout(s, 9.3, 5.05, 3.4, 1.4, "take home", ["The gap is not the excitation energy."], kind="take", size=14)

# ================================================================== part 6
section(6, "More ORCA", "Three short runs", ["Implicit solvent", "Open-shell molecule", "Potential energy curve"], "1 min")

s = new_slide("Three short runs")
card(s, 0.6, 1.7, 3.9, 3.4, "Implicit solvent", ["`CPCM(Water)`", "H₂O in a dielectric continuum.", "Dipole **2.07 → 2.39 D**", "Energy **−0.29 eV**"], colour=BLUE, number=1)
card(s, 4.72, 1.7, 3.9, 3.4, "Open shell", ["`UKS`, multiplicity 2", "NO radical: separate spin-up and spin-down orbitals.", "<S²> = **0.754** (ideal 0.75)"], colour=TEAL, number=2)
card(s, 8.84, 1.7, 3.86, 3.4, "Bond scan", ["`%geom Scan`", "HCl from 1.08 to 1.48 Å.", "Lowest point at **1.28 Å** (step 0.05 Å)"], colour=ORANGE, number=3)
code(s, 0.6, 5.45, 12.1, ["$ bash scripts/run.sh 6_more_orca/*/*.inp"], size=15, label="terminal")

# ================================================================== part 7
section(7, "Reaction path", "Nudged elastic band for HCN → HNC",
        ["Two minima, one band of images between them", "Transition state and barrier", "One imaginary frequency"], NEB_TIME)

s = new_slide("The nudged elastic band in three steps", notes="Start blocks 7.1 and 7.2 at the beginning of the lesson. "
              "Atom order must be the same in reactant and product.")
card(s, 0.6, 1.7, 3.9, 2.75, "Two minima", ["Optimize reactant **HCN** and product **HNC**.", "Same atom order in both files."], colour=BLUE, number=1, size=14.5)
card(s, 4.72, 1.7, 3.9, 2.75, "The band", ["`NImages` structures between them, joined by springs.", "Relax until the band lies on the minimum energy path."], colour=TEAL, number=2, size=14.5)
card(s, 8.84, 1.7, 3.86, 2.75, "The top", ["`NEB-TS` refines the highest image to the **transition state**.", "`Freq` checks it."], colour=RED, number=3, size=14.5)
code(s, 0.6, 4.7, 12.1, ["! PBE0 def2-SVP RIJCOSX def2/J TightSCF NEB-TS Freq", "%neb", '  NEB_END_XYZFILE "../b_product_HNC/hnc_opt.xyz"     # product = last image',
                         "  NImages 5", "end", "* xyzfile 0 1 ../a_reactant_HCN/hcn_opt.xyz               # reactant = first image"], size=12.5, label="hcn_hnc_neb.inp")

s = new_slide("HCN → HNC: minimum energy path", notes="Grey: first guess from interpolated geometries. Blue: converged band. "
              "Star: transition state after the extra optimization.")
picture(s, "hcn_hnc_neb_neb.png", 0.6, 1.65, 8.3, 5.05)
stat(s, 9.2, 1.65, 3.5, 1.55, "2.05 eV", "forward barrier\nHCN → transition state", RED, vsize=26)
stat(s, 9.2, 3.4, 3.5, 1.55, "+0.58 eV", "reaction energy\nE(HNC) − E(HCN)", BLUE, vsize=26)
callout(s, 9.2, 5.15, 3.5, 1.55, "notice", ["The guessed path (grey) gives 3.2 eV: an unrelaxed path overestimates the barrier."], kind="take", size=12.5)

s = new_slide("Is it really a transition state?")
code(s, 0.6, 1.7, 7.1, ["Image     E(Eh)   dE(kcal/mol)  max(|Fp|)  RMS(Fp)", "  0     -93.23689     0.00       0.00000   0.00000",
                        "  2     -93.17111    41.28       0.00208   0.00132", "  3     -93.16150    47.31       0.00138   0.00083 <= CI",
                        " TS     -93.16150    47.31       0.00018   0.00008 <= TS", "  6     -93.21548    13.44       0.00001   0.00001",
                        "", "     6:   -1129.54 cm**-1  ***imaginary mode***", "     7:    2123.73 cm**-1"], size=12, label="hcn_hnc_neb.out (selected lines)")
stat(s, 8.0, 1.7, 2.25, 1.5, "1", "imaginary\nfrequency", RED, vsize=26)
stat(s, 10.45, 1.7, 2.25, 1.5, "73°", "H–C–N angle\nat the top", TEAL, vsize=26)
text(s, 8.0, 3.5, 4.7, 1.9, ["A minimum has no imaginary mode; a transition state has **exactly one**.", "That mode is the reaction: H moving from C to N.",
                            "H–C 1.18 Å, H–N 1.41 Å at the top."], size=14, bullets=True, spacing=7)
callout(s, 0.6, 5.5, 12.1, 1.2, "before comparing with experiment", ["Electronic energy with a small basis: zero-point energy, temperature and a larger basis are not included here."],
        kind="warn", size=14)

# ================================================================== closing
state["part"] = "Wrap-up"
s = new_slide("Checklist before you trust a number")
pill_list(s, ["`ORCA TERMINATED NORMALLY` is the last line.", "`SCF CONVERGED` is present.", "Optimization: `THE OPTIMIZATION HAS CONVERGED`.",
              "Minimum: no imaginary frequency. Transition state: exactly one.", "The quantity you report is converged with basis, grid and SCF threshold.",
              "Every number has a unit: Eh, eV, Å, cm⁻¹."], TEAL, symbol="✓")

s = new_slide("Sources")
text(s, 0.6, 1.75, 12.1, 4.5, ["ORCA 6.1 manual:  https://www.faccts.de/docs/orca/6.1/manual/",
                              "ORCA 6.1 tutorials:  https://www.faccts.de/docs/orca/6.1/tutorials/",
                              "Method references (functional, basis sets, RIJCOSX, NEB): the file `name.bibtex` written by every ORCA run.",
                              "All numbers and figures on these slides were computed for this course with ORCA 6.1.1 (PBE0, one core).",
                              "Inputs: `ORCA_Lesson/`      Outputs of the instructor's runs: `ORCA_Lesson/reference/`",
                              "No experimental value is quoted here: look them up (for example NIST CCCBDB) and cite the source."],
     size=18.5, bullets=True, spacing=16)

out = HERE / "ORCA_Lesson.pptx"
prs.save(out)
print(f"Written {out} ({state['page']} slides; progress bar assumes {state['total']})")
