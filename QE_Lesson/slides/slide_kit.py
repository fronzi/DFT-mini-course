"""Slide building blocks shared by the lesson decks (same look as the ORCA lesson).

Imported by build_slides.py. It defines the colours, the text, code, table, card, stat and
callout helpers, and the three slide templates (content slide, dark slide, section slide).
Needs python-pptx and pillow (both in the conda env DFT).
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
FOOTER = "Hands-on DFT"            # set by the deck that imports this module
W, H = 13.333, 7.5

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
state = dict(page=0, part="", total=1)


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
    text(slide, 0.6, H - 0.42, 6, 0.25, FOOTER, size=10, color=MUTED)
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


