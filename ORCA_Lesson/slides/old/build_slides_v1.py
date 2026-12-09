#!/usr/bin/env python3
"""Rebuild slides/ORCA_Lesson.pptx from the figures in ../figures.

    pip install python-pptx          # only needed to rebuild; the .pptx is directly editable
    python3 slides/build_slides.py

All numbers on the slides come from the runs stored in reference/ (ORCA 6.1.1).
If you rerun and numbers change, edit them here or directly in PowerPoint.
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
FIG = HERE.parent / "figures"
TEAL, DARK, GREY, LIGHT = RGBColor(0x0B, 0x5C, 0x6B), RGBColor(0x22, 0x22, 0x22), RGBColor(0x66, 0x66, 0x66), RGBColor(0xF2, 0xF5, 0xF6)
W, H = 13.333, 7.5

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
BLANK = prs.slide_layouts[6]
page = [0]


def text_box(slide, x, y, w, h, lines, size=20, color=DARK, font="Helvetica Neue", bold=False, fill=None, spacing=6):
    """lines: list of strings; a line starting with '- ' is a bullet, with '**' is bold."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is not None:
        box.fill.solid()
        box.fill.fore_color.rgb = fill
    frame = box.text_frame
    frame.word_wrap = True
    for k, line in enumerate(lines):
        par = frame.paragraphs[0] if k == 0 else frame.add_paragraph()
        par.space_after = Pt(spacing)
        is_bold = bold or line.startswith("**")
        text = line[2:] if line.startswith("**") else line
        if text.startswith("- "):
            text = "•  " + text[2:]
        run = par.add_run()
        run.text = text
        run.font.size, run.font.name, run.font.bold = Pt(size), font, is_bold
        run.font.color.rgb = color
    return box


def new_slide(title, notes=None):
    slide = prs.slides.add_slide(BLANK)
    page[0] += 1
    bar = slide.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()
    text_box(slide, 0.6, 0.35, W - 1.2, 0.9, [title], size=32, color=TEAL, bold=True)
    text_box(slide, W - 1.2, H - 0.5, 0.8, 0.3, [str(page[0])], size=11, color=GREY)
    if notes:
        slide.notes_slide.notes_text_frame.text = notes
    return slide


def code_box(slide, x, y, w, lines, size=15):
    h = 0.3 + len(lines) * size * 1.38 / 72
    text_box(slide, x, y, w, h, lines, size=size, font="Menlo", fill=LIGHT, spacing=0)
    return y + h


def picture(slide, name, x, y, w, h):
    """Place figures/<name> inside the box (x, y, w, h), keeping its aspect ratio, centred."""
    path = FIG / name
    iw, ih = Image.open(path).size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    slide.shapes.add_picture(str(path), Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))


def table(slide, x, y, w, rows, col_widths=None, size=16, row_h=0.45):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(row_h * len(rows)))
    tbl = shape.table
    for j, cw in enumerate(col_widths or []):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            cell = tbl.cell(i, j)
            cell.text = str(value)
            par = cell.text_frame.paragraphs[0]
            par.runs[0].font.size = Pt(size)
            par.runs[0].font.name = "Menlo" if (j == 0 and i > 0 and str(value).isascii() and any(c in str(value) for c in "%(_")) else "Helvetica Neue"
            par.runs[0].font.bold = i == 0
            par.runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if i == 0 else DARK
            cell.fill.solid()
            cell.fill.fore_color.rgb = TEAL if i == 0 else (LIGHT if i % 2 else RGBColor(0xFF, 0xFF, 0xFF))
    return y + row_h * len(rows)


def section(title, subtitle):
    slide = prs.slides.add_slide(BLANK)
    page[0] += 1
    bg = slide.shapes.add_shape(1, 0, 0, prs.slide_width, prs.slide_height)
    bg.fill.solid()
    bg.fill.fore_color.rgb = TEAL
    bg.line.fill.background()
    text_box(slide, 0.9, 2.6, W - 1.8, 1.2, [title], size=44, color=RGBColor(0xFF, 0xFF, 0xFF), bold=True)
    text_box(slide, 0.9, 3.9, W - 1.8, 1.0, [subtitle], size=24, color=RGBColor(0xDD, 0xEE, 0xF0))


# ---------------------------------------------------------------- title
section("Hands-on molecular DFT with ORCA", "From convergence tests to spectra, orbitals and densities  ·  DFT mini-course, Lesson 1")

s = new_slide("What we do today", notes="All commands are in COMMANDS.md / COMMANDS.pdf; the same steps are in ORCA_Lesson.ipynb. "
              "Start the benzene job (command sheet, block 3.5) in a second terminal now: it is the only long run.")
end = table(s, 0.6, 1.5, 12.1, [
    ["Part", "Question", "System"],
    ["1", "Which numerical settings do I need?", "H₂O"],
    ["2", "SCF energy, forces, geometry optimization", "H₂O"],
    ["3", "Vibrations: vDOS, IR and Raman", "H₂O, CO₂, benzene"],
    ["4", "Levels, pDOS, density, HOMO, LUMO", "H₂O, benzene"],
    ["5", "Excited states: TDDFT and UV/Vis spectrum", "formaldehyde"],
    ["6", "More ORCA: solvent, open shell, bond scan", "three short runs"]],
    col_widths=[1.0, 7.6, 3.5], size=19, row_h=0.55)
text_box(s, 0.6, end + 0.5, 12, 0.6, ["Every step:   run   →   find the number in the output   →   plot"], size=24, color=TEAL, bold=True)

s = new_slide("After this lesson you can")
text_box(s, 0.8, 1.6, 11.8, 5, [
    "- Write and run an ORCA input, and check that it finished correctly.",
    "- Design a convergence test for the quantity you want to report.",
    "- Extract energies, forces, levels and frequencies from the raw output.",
    "- Build and read a pDOS, a vDOS, an IR and a Raman spectrum.",
    "- Export and view the electron density, the HOMO and the LUMO."], size=24, spacing=16)

s = new_slide("How ORCA works")
code_box(s, 0.8, 1.6, 11.7, [
    "name.inp   →   orca name.inp > name.out   →   name.out      text: read this",
    "                                              name.gbw      orbitals (binary)",
    "                                              name.xyz      final geometry",
    "                                              name.engrad   energy + gradient",
    "                                              name.hess     Hessian and modes"], size=16)
text_box(s, 0.8, 4.3, 11.8, 2.5, [
    "- One calculation = one folder.",
    "- Always check the last line of the output:  ORCA TERMINATED NORMALLY",
    "- Helper used today:  bash scripts/run.sh folder/name.inp"], size=22, spacing=12)

s = new_slide("Anatomy of an input")
code_box(s, 0.8, 1.5, 7.4, [
    "! PBE0 def2-TZVP RIJCOSX def2/J DEFGRID3 TightSCF SP",
    "%maxcore 1000",
    "",
    "* xyz 0 1",
    "O   0.000000  0.000000  0.000000",
    "H   0.757000  0.000000  0.586000",
    "H  -0.757000  0.000000  0.586000",
    "*"], size=15)
text_box(s, 8.5, 1.5, 4.4, 5.2, [
    "**!  line", "functional, basis, approximations, grid, SCF threshold, job type",
    "**%block … end", "detailed options (memory, properties, scans)",
    "*** xyz 0 1", "coordinates in Å, charge 0, multiplicity 2S+1 = 1"], size=18, spacing=8)
text_box(s, 0.8, 4.6, 7.4, 2, [
    "- PBE0: hybrid functional, 25 % exact exchange.",
    "- RIJCOSX def2/J: fast Coulomb and exchange integrals.",
    "- SP: single point, the nuclei do not move."], size=18, spacing=8)

s = new_slide("Map of an ORCA output", notes="Full walk-through with excerpts: OUTPUT_GUIDE.pdf. Line numbers are those of "
              "reference/2_scf_geometry/a_single_point/water_sp.out (1051 lines).")
table(s, 0.6, 1.35, 12.1, [
    ["Line", "Search for", "What you read there"],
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
    ["end", "ORCA TERMINATED NORMALLY", "must be the last line"]],
    col_widths=[0.9, 5.2, 6.0], size=13, row_h=0.39)

s = new_slide("Extra blocks for other job types")
table(s, 0.6, 1.5, 12.1, [
    ["Job", "Search for", "What you read there"],
    ["Opt", "Geometry convergence", "5 tests (energy, gradient, step) with YES / NO"],
    ["Opt", "THE OPTIMIZATION HAS CONVERGED", "must be there; the last FINAL SINGLE POINT ENERGY is the result"],
    ["Freq", "VIBRATIONAL FREQUENCIES", "3N values in cm⁻¹; first 6 (or 5) are zero; negative = imaginary"],
    ["Freq", "IR SPECTRUM / RAMAN SPECTRUM", "intensity in km/mol / activity in Å⁴/amu"],
    ["Freq", "THERMOCHEMISTRY AT 298.15K", "zero-point energy, enthalpy, Gibbs energy"],
    ["TDDFT", "EXCITED STATES (SINGLETS)", "energy of each state and its orbital transitions"],
    ["TDDFT", "ABSORPTION SPECTRUM VIA TRANSITION …", "eV, nm and oscillator strength: the UV/Vis spectrum"]],
    col_widths=[1.2, 4.9, 6.0], size=15, row_h=0.55)
text_box(s, 0.8, 6.1, 11.8, 0.8, ["Files next to the output:  .gbw orbitals   .xyz geometry   .engrad gradient   .hess modes   .bibtex references"], size=16, color=GREY)

# ---------------------------------------------------------------- part 1
section("Part 1 · Convergence tests", "Which basis set, grid and SCF threshold do I need?")

s = new_slide("Gaussians, not plane waves")
end = table(s, 0.6, 1.5, 12.1, [
    ["ORCA keyword", "Controls", "Plane-wave analogue"],
    ["def2-SVP → def2-TZVP → def2-QZVP", "flexibility of the orbitals", "wavefunction cutoff"],
    ["DEFGRID1 → DEFGRID3", "integration grid for XC (and COSX)", "density cutoff / FFT grid"],
    ["LooseSCF → VeryTightSCF", "SCF stopping threshold", "conv_thr"]],
    col_widths=[4.8, 4.3, 3.0], size=17, row_h=0.6)
text_box(s, 0.8, end + 0.5, 11.8, 2.5, [
    "- There is no cutoff to increase smoothly: a basis set is a discrete choice.",
    "- A larger basis usually lowers the total energy (variational). A finer grid can move it either way.",
    "- SVP, TZVP, QZVP = 2, 3, 4 functions per valence orbital, plus polarization."], size=20, spacing=12)

s = new_slide("What a Gaussian basis function looks like", notes="Details in BASIS_SET_NOTES.md. Figure made by scripts/plot_basis.py "
              "from the exponents printed by ORCA with ! PrintBasis.")
picture(s, "basis_O_contraction.png", 0.3, 1.3, 12.7, 4.6)
text_box(s, 0.8, 5.9, 11.8, 1.3, [
    "- One basis function = fixed sum of several Gaussians e^(−αr²) (a contraction). Integrals are analytic.",
    "- One Gaussian has no cusp at the nucleus and decays too fast: several are needed per orbital."], size=17, spacing=6)

s = new_slide("def2-SVP → def2-TZVP → def2-QZVP on oxygen")
picture(s, "basis_O_radial.png", 0.3, 1.3, 12.7, 4.3)
text_box(s, 0.8, 5.7, 11.8, 1.5, [
    "- More functions per valence orbital (2, 3, 4 = S, T, Q) and more polarization shells (d, then f, then g).",
    "- H₂O: 24, 43 and 117 basis functions. Diffuse functions (def2-TZVPD) add one more spread-out shell per type."], size=17, spacing=6)

s = new_slide("The test", notes="Ask for the prediction before running. Run block 1.3 and 1.4 of the command sheet (45 s).")
text_box(s, 0.8, 1.5, 11.8, 3.2, [
    "- H₂O, PBE0, fixed geometry. One knob changes per series, the others stay fixed.",
    "- Reference = the most expensive case of each series.",
    "- Basis series: also a linear H₂O, to follow an energy difference:",
    "      ΔE = E(linear) − E(bent)"], size=22, spacing=12)
text_box(s, 0.8, 4.2, 11.8, 0.7, ["Predict: which converges faster with the basis, E or ΔE?"], size=24, color=TEAL, bold=True)
code_box(s, 0.8, 5.2, 11.7, ["bash scripts/run.sh 1_convergence/*/*/*.inp", "python3 scripts/convergence.py"], size=17)

s = new_slide("Result: difference from the reference")
picture(s, "convergence.png", 0.4, 1.4, 12.5, 5.6)

s = new_slide("Decision")
end = table(s, 0.6, 1.5, 12.1, [
    ["Basis", "basis functions", "ΔE total (meV)", "Δ [E(linear) − E(bent)] (meV)"],
    ["def2-SVP", "24", "+2998", "+24.5"],
    ["def2-TZVP", "43", "+248", "−11.7"],
    ["def2-QZVP", "117", "0 (reference)", "0 (reference)"]], col_widths=[3.0, 2.6, 2.9, 3.6], size=18, row_h=0.55)
text_box(s, 0.8, end + 0.4, 11.8, 3, [
    "- The error on the energy difference is 20 to 100 times smaller than on the total energy.",
    "- Grid and SCF errors are already below 1 meV at DEFGRID2 and NormalSCF.",
    "- The largest basis is a reference, not the exact limit.",
    "- We continue with:  def2-TZVP  DEFGRID3  TightSCF"], size=20, spacing=10)

# ---------------------------------------------------------------- part 2
section("Part 2 · SCF energy, forces, geometry", "Single point, gradient and optimization of water")

s = new_slide("SCF energy in the output")
code_box(s, 0.8, 1.5, 11.7, [
    "Iteration    Energy (Eh)           Delta-E    RMSDP     MaxDP",
    "    1    -76.2812699055770338     0.00e+00  5.12e-03  5.46e-02",
    "    2    -76.3267664579926759    -4.55e-02  3.07e-03  3.19e-02",
    "   ...",
    "          *           SCF CONVERGED AFTER   9 CYCLES          *",
    "",
    "FINAL SINGLE POINT ENERGY       -76.372161132656"], size=15)
code_box(s, 0.8, 4.4, 11.7, ['grep "SCF CONVERGED AFTER\\|FINAL SINGLE POINT ENERGY" water_sp.out'], size=15)
text_box(s, 0.8, 5.3, 11.8, 1.5, [
    "- Energies are in hartree:  1 Eh = 27.2114 eV.",
    "- Distorted water molecule (not a minimum), file 2_scf_geometry/a_single_point/water_sp.out"], size=18, spacing=8)

s = new_slide("Forces")
code_box(s, 0.6, 1.4, 6.3, [
    "CARTESIAN GRADIENT",
    "",
    " 1  O  :  -0.007243994  -0.050598378  ...",
    " 2  H  :   0.028249079  -0.004781686  ...",
    " 3  H  :  -0.021005085   0.055380064  ..."], size=14)
text_box(s, 7.2, 1.4, 5.8, 2.2, [
    "- Keyword EnGrad. ORCA prints the gradient ∂E/∂R in Eh/bohr.",
    "- Force = − gradient.     1 Eh/bohr = 51.42 eV/Å.",
    "- Largest force: 3.05 eV/Å on the H of the stretched bond."], size=16, spacing=8)
picture(s, "water_sp_forces.png", 1.8, 3.3, 9.7, 4.0)

s = new_slide("Geometry optimization")
picture(s, "water_opt_opt.png", 0.4, 1.3, 12.5, 3.6)
text_box(s, 0.8, 5.0, 11.8, 2, [
    "- Loop:  SCF → gradient → move the atoms, until gradient and step are small.",
    "- Check the line  THE OPTIMIZATION HAS CONVERGED.",
    "- Our result (PBE0/def2-TZVP):  O–H = 0.9595 Å,  H–O–H = 105.07°,  energy lowered by 145 meV."], size=18, spacing=8)

# ---------------------------------------------------------------- part 3
section("Part 3 · Vibrations", "vDOS, IR and Raman spectra")

s = new_slide("From the Hessian to three spectra")
text_box(s, 0.8, 1.5, 11.8, 3.6, [
    "- Freq: Hessian at the minimum → harmonic modes ωₖ.",
    "- vDOS: every mode counts 1.      g(ω) = Σₖ δ(ω − ωₖ)",
    "- IR: the mode must change the dipole moment μ.",
    "- Raman: the mode must change the polarizability α.",
    "- Spectrum:  I(ω) = Σₖ Iₖ δ(ω − ωₖ),  with Iₖ = IR intensity or Raman activity."], size=21, spacing=12)
code_box(s, 0.8, 4.9, 11.7, ["! PBE0 def2-TZVP ... TightOpt Freq", "%elprop Polar 1 end        # polarizability → Raman activities"], size=16)
text_box(s, 0.8, 6.1, 11.8, 0.8, ["The δ is drawn as a Gaussian. Its width is a plotting choice, not a physical linewidth."], size=17, color=GREY)

s = new_slide("Water: 3 modes", notes="Modes 0-5 in the output are zero: translations and rotations. No imaginary frequency: minimum.")
picture(s, "water_freq_spectra.png", 0.3, 1.3, 7.3, 6.0)
table(s, 7.8, 1.8, 5.2, [
    ["mode", "cm⁻¹", "IR km/mol", "Raman Å⁴/amu"],
    ["bend", "1622.9", "81.9", "4.7"],
    ["sym. stretch", "3850.7", "6.2", "75.9"],
    ["antisym. stretch", "3957.9", "49.6", "34.0"]], col_widths=[1.9, 1.0, 1.1, 1.2], size=12, row_h=0.5)
text_box(s, 7.8, 4.2, 5.2, 2.8, ["- All modes are IR and Raman active.", "- Harmonic values: real spectra are anharmonic.",
                                 "- Warning: with diffuse functions (def2-TZVPD) the Raman activities become 0.6 / 98.5 / 25.5. "
                                 "Frequencies change by less than 10 cm⁻¹."], size=16, spacing=8)

s = new_slide("CO₂: predict first", notes="Let students answer before showing the run. Mutual exclusion: with a centre of symmetry no mode is active in both.")
text_box(s, 0.6, 1.5, 5.6, 2.2, [
    "- 4 modes: bend (×2), symmetric stretch, antisymmetric stretch.",
    "- The molecule has a centre of symmetry.",
    "**Which modes are in IR? Which in Raman?"], size=18, spacing=8)
table(s, 0.6, 4.2, 5.6, [
    ["cm⁻¹", "IR km/mol", "Raman Å⁴/amu"],
    ["687.2 (×2)", "32.7", "0.0"],
    ["1394.0", "0.0", "17.1"],
    ["2453.4", "660.6", "0.0"]], col_widths=[2.0, 1.8, 1.8], size=15, row_h=0.5)
picture(s, "co2_freq_spectra.png", 6.4, 1.3, 6.7, 6.0)

s = new_slide("Benzene: 30 modes", notes="Many vDOS peaks are in neither spectrum (silent modes). For a crystal the vDOS needs phonons "
              "on a q-grid over the Brillouin zone: a Gamma-only calculation is not enough.")
picture(s, "benzene_freq_spectra.png", 0.3, 1.3, 7.3, 6.0)
text_box(s, 7.8, 1.8, 5.2, 4.5, [
    "- The vDOS shows all 30 modes.",
    "- IR shows 4 lines, Raman 7.",
    "- No mode is in both: centre of symmetry.",
    "- Some modes are in neither: silent modes.",
    "- A measured IR or Raman spectrum is not the vDOS."], size=18, spacing=10)

s = new_slide("Exercise: is the Raman spectrum converged?", notes="Command sheet block 3.6. Ask for the prediction first.")
text_box(s, 0.8, 1.4, 11.8, 1.2, ["- Same water job, basis def2-TZVPD: diffuse functions added (43 → 58 basis functions).",
                                 "**Predict: what changes more, the frequencies or the Raman activities?"], size=20, spacing=10)
end = table(s, 0.8, 2.9, 11.7, [
    ["H₂O, PBE0", "def2-TZVP", "def2-TZVPD"],
    ["frequencies (cm⁻¹)", "1622.9 / 3850.7 / 3957.9", "1630.9 / 3849.0 / 3952.6"],
    ["IR intensity (km/mol)", "81.9 / 6.2 / 49.6", "78.8 / 5.2 / 65.3"],
    ["Raman activity (Å⁴/amu)", "4.74 / 75.9 / 34.0", "0.62 / 98.5 / 25.5"],
    ["isotropic polarizability (a.u.)", "6.58", "9.60"]], col_widths=[4.3, 3.7, 3.7], size=17, row_h=0.55)
text_box(s, 0.8, end + 0.3, 11.8, 1.6, [
    "- Raman = derivative of the polarizability: it needs the tail of the density.",
    "- Which modes are active is fixed by symmetry. How strong they are is not converged with def2-TZVP.",
    "- A basis is converged for a property, not in general."], size=18, spacing=8)

# ---------------------------------------------------------------- part 4
section("Part 4 · Electronic structure", "Energy levels, pDOS, density, HOMO and LUMO")

s = new_slide("Levels and pDOS of a molecule")
text_box(s, 0.8, 1.5, 11.8, 4, [
    "- A molecule has discrete Kohn–Sham levels εᵢ.",
    "- A DOS is the same levels drawn with a Gaussian g of chosen width:",
    "      DOS(E) = Σᵢ 2 g(E − εᵢ)          pDOS_A(E) = Σᵢ 2 w(i,A) g(E − εᵢ)",
    "- w(i,A): Löwdin weight of atom/shell A in orbital i, printed by ORCA.",
    "- Energy zero = vacuum level.",
    "- The Kohn–Sham gap is not the optical gap and not the fundamental gap."], size=20, spacing=12)
code_box(s, 0.8, 5.5, 11.7, ["%output", "  Print[P_ReducedOrbPopMO_L] 1", "end"], size=15)

s = new_slide("Water: levels and pDOS")
picture(s, "water_orbitals_levels_pdos.png", 0.3, 1.3, 8.6, 6.0)
text_box(s, 9.0, 1.8, 4.1, 4.5, [
    "- HOMO: 95 % O-p (lone pair).",
    "- LUMO: 78 % H-s, positive energy: not a bound state.",
    "- Kohn–Sham gap 9.75 eV.",
    "- Width 0.5 eV: plotting choice."], size=17, spacing=10)

s = new_slide("Water: density, HOMO, LUMO", notes="Open the cube files live in VESTA: open -a VESTA file.cube, then Properties > Isosurfaces.")
for k, name in enumerate(("density", "HOMO", "LUMO")):
    picture(s, f"water_orbitals_{name}.png", 0.3 + 4.3 * k, 1.3, 4.2, 4.2)
code_box(s, 0.8, 5.6, 11.7, ["bash scripts/make_cubes.sh 4_electronic_structure/a_water/water_orbitals.out",
                            "open -a VESTA 4_electronic_structure/a_water/water_orbitals_HOMO.cube"], size=14)
text_box(s, 0.8, 6.6, 11.8, 0.5, ["orca_plot reads name.gbw and writes cube files (atomic units). The density integrates to 9.96 electrons."], size=15, color=GREY)

s = new_slide("Benzene: π orbitals")
picture(s, "benzene_orbitals_levels_pdos.png", 0.3, 1.3, 8.0, 6.0)
picture(s, "benzene_orbitals_HOMO.png", 8.5, 1.3, 4.5, 4.0)
text_box(s, 8.5, 5.3, 4.5, 1.8, ["- HOMO and LUMO are degenerate pairs.", "- Both are 90–96 % C-p: π and π*.", "- Kohn–Sham gap 7.17 eV (def2-SVP)."], size=15, spacing=6)

# ---------------------------------------------------------------- part 5
section("Part 5 · Excited states", "TDDFT and the UV/Vis spectrum of formaldehyde")

s = new_slide("TDDFT in one slide")
text_box(s, 0.8, 1.4, 6.6, 4, [
    "- Ground-state DFT: orbital energies εᵢ.",
    "- Light absorption: response of the density to an oscillating field = TDDFT.",
    "- Result: excited states n with energy Eₙ and oscillator strength fₙ.",
    "- Vertical excitation: the nuclei do not move.",
    "- TDA = Tamm–Dancoff approximation (simpler, usually close)."], size=18, spacing=10)
code_box(s, 7.7, 1.5, 5.2, [
    "! PBE0 def2-TZVP ... SP",
    "%tddft",
    "  NRoots 6     # number of states",
    "  TDA true",
    "end"], size=15)
code_box(s, 0.8, 5.0, 12.1, [
    "STATE  1:  E=   0.146835 au      3.996 eV    32226.6 cm**-1",
    "     7a ->   8a  :     0.995616          <- orbital 7 (HOMO) to orbital 8 (LUMO), weight 99.6 %"], size=14)

s = new_slide("Formaldehyde: UV/Vis spectrum")
picture(s, "formaldehyde_tddft_uvvis.png", 0.3, 1.3, 7.4, 4.4)
table(s, 7.9, 1.5, 5.1, [
    ["state", "eV", "f", "character"],
    ["1", "3.996", "0.000", "HOMO → LUMO"],
    ["2", "8.220", "0.109", "HOMO → LUMO+1"],
    ["3", "9.174", "0.000", "HOMO−2 → LUMO"],
    ["4", "9.348", "0.037", "HOMO → LUMO+2"]], col_widths=[0.8, 0.9, 0.9, 2.5], size=13, row_h=0.45)
text_box(s, 0.8, 5.8, 12, 1.4, [
    "- Sticks = oscillator strength f. Curve = Gaussian broadening (plotting choice).",
    "- State 1 has f = 0: a dark state. Full TDDFT instead of TDA: 3.963 eV, f(state 2) = 0.100."], size=17, spacing=6)

s = new_slide("State 1 is n → π*", notes="HOMO: oxygen lone pair in the molecular plane. LUMO: pi* perpendicular to the plane. "
              "States above about 8 eV are Rydberg-like and need diffuse functions: not tested here.")
picture(s, "formaldehyde_tddft_HOMO.png", 0.5, 1.3, 4.6, 4.6)
picture(s, "formaldehyde_tddft_LUMO.png", 5.0, 1.3, 4.6, 4.6)
text_box(s, 9.7, 1.8, 3.4, 4.5, [
    "- HOMO: lone pair n on O.",
    "- LUMO: π* of C=O.",
    "- Kohn–Sham gap: 6.50 eV.",
    "- First excitation: 4.00 eV.",
    "**The gap is not the excitation energy."], size=17, spacing=10)

# ---------------------------------------------------------------- part 6
section("Part 6 · More ORCA", "Three short runs")

s = new_slide("Three short runs")
table(s, 0.6, 1.6, 12.1, [
    ["Keyword", "System", "Result of our run"],
    ["CPCM(Water)", "H₂O in implicit water", "dipole 2.07 → 2.39 D,  ΔE = −0.29 eV"],
    ["UKS, multiplicity 2", "NO radical", "⟨S²⟩ = 0.754 (ideal 0.75)"],
    ["%geom Scan", "HCl bond scan", "lowest scan point at 1.28 Å (step 0.05 Å)"]],
    col_widths=[3.0, 3.4, 5.7], size=17, row_h=0.7)
code_box(s, 0.6, 5.0, 12.1, ["bash scripts/run.sh 6_more_orca/*/*.inp"], size=16)

s = new_slide("Checklist before you trust a number")
text_box(s, 0.8, 1.6, 11.8, 5, [
    "1.  ORCA TERMINATED NORMALLY is the last line.",
    "2.  SCF CONVERGED is present.",
    "3.  Optimization: THE OPTIMIZATION HAS CONVERGED.",
    "4.  Minimum: no imaginary frequency.",
    "5.  The quantity you report is converged with basis, grid and SCF threshold.",
    "6.  Every number has a unit: Eh, eV, Å, cm⁻¹."], size=23, spacing=14)

s = new_slide("Sources")
text_box(s, 0.8, 1.6, 11.8, 5, [
    "- ORCA 6.1 manual:  https://www.faccts.de/docs/orca/6.1/manual/",
    "- ORCA 6.1 tutorials:  https://www.faccts.de/docs/orca/6.1/tutorials/",
    "- Method references (functional, basis sets, RIJCOSX): the file name.bibtex written by every ORCA run.",
    "- All numbers and figures on these slides were computed for this course with ORCA 6.1.1 (PBE0, one core).",
    "- Inputs: ORCA_Lesson/      Outputs of the instructor's runs: ORCA_Lesson/reference/",
    "- No experimental value is quoted here: look them up (e.g. NIST CCCBDB) and cite the source."], size=18, spacing=12)

out = HERE / "ORCA_Lesson.pptx"
prs.save(out)
print(f"Written {out} ({page[0]} slides)")
