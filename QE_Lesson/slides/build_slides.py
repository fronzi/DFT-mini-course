#!/usr/bin/env python3
"""Rebuild slides/QE_Lesson.pptx from the figures in ../figures (same design as the ORCA lesson).

    conda activate DFT                 # needs python-pptx and pillow
    python slides/build_slides.py

The .pptx is directly editable in PowerPoint or Keynote; this script is only needed to rebuild it.
All numbers on the slides come from the runs stored in reference/runs/ (Quantum ESPRESSO 7.1).
If you rerun and numbers change, edit them here or directly in PowerPoint.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import slide_kit as kit
from slide_kit import *          # noqa: F401,F403  (colours and building blocks)

kit.FOOTER = "Hands-on periodic DFT with Quantum ESPRESSO"
kit.state["total"] = 27
state = kit.state

# ================================================================== slides
s = dark_slide()
text(s, 0.9, 1.0, 8, 0.3, "DFT MINI-COURSE  ·  LESSON 2", size=13, color=ORANGE, bold=True)
text(s, 0.9, 1.9, 9.8, 2.3, ["Hands-on periodic DFT", "with Quantum ESPRESSO"], size=52, color=WHITE, bold=True, spacing=0, line_spacing=1.0)
rect(s, 0.95, 4.3, 1.4, 0.08, fill=ORANGE)
text(s, 0.9, 4.6, 8.6, 0.9, "From cutoff and k-point convergence to bands, projected DOS and adsorption on a surface", size=21, color=SOFT)
text(s, 0.9, 6.45, 9, 0.3, "Quantum ESPRESSO 7.1  ·  PBE  ·  every number on these slides was computed for this course", size=12.5, color=SOFTER)
state["part"] = "Overview"

s = new_slide("What we do today", notes="Every folder has a ready pw.in. Plot scripts are inside the folders: python plot_cutoff.py, "
              "python plot_kpoints.py. Stored outputs are in reference/runs/.")
parts = [("Cutoff convergence", "ecutwfc and ecutrho", "Si, 2 atoms", "50 s", BLUE),
         ("k-point convergence", "Brillouin-zone sampling", "Si, 2 atoms", "50 s", TEAL),
         ("Electronic structure", "bands and projected DOS", "Si, 2 atoms", "30 s", ORANGE),
         ("Adsorption energy", "slab, molecule, three energies", "H on Al(111)", "1 min", RED)]
for k, (title, sub, system, time, colour) in enumerate(parts):
    x = 0.6 + k * 3.07
    rect(s, x, 1.65, 2.9, 2.25, fill=WHITE, line=LINE, radius=0.06)
    rect(s, x + 0.22, 1.65, 2.46, 0.08, fill=colour)
    text(s, x + 0.22, 1.9, 1.2, 0.6, f"{k + 1:02d}", size=30, color=colour, bold=True)
    text(s, x + 1.5, 2.03, 1.2, 0.3, time, size=11, color=MUTED, align=PP_ALIGN.RIGHT)
    text(s, x + 0.22, 2.63, 2.5, 0.4, title, size=16, color=INK, bold=True)
    text(s, x + 0.22, 2.99, 2.5, 0.5, sub, size=12, color=MUTED)
    text(s, x + 0.22, 3.47, 2.5, 0.3, system, size=12, color=colour, bold=True)
callout(s, 0.6, 4.2, 5.95, 2.3, "every step", ["**run** → **find** the number in the output → **plot**", "Plot scripts are inside each folder."], kind="take", size=16)
callout(s, 6.75, 4.2, 5.95, 2.3, "from the ORCA lesson", ["Same questions, new knobs: a **cutoff** instead of a basis-set name, and **k-points** because the system is periodic."],
        kind="info", size=15)

s = new_slide("After this lesson you can")
pill_list(s, ["Write a pw.x input for a crystal and check that the run finished and converged.",
              "Converge the plane-wave cutoffs and the k-point grid for the quantity you report.",
              "Extract energy, pressure, forces and the highest occupied level from the output.",
              "Compute and plot a band structure and a projected DOS on a common energy axis.",
              "Build an adsorption energy from three calculations, and state what it leaves out."], NAVY)

s = new_slide("How Quantum ESPRESSO works")
flow = [("pw.in", ["namelists and cards:", "cell, atoms, cutoffs, k-points"], BLUE), ("pw.x -in pw.in > pw.out", ["one command,", "one folder per calculation"], NAVY),
        ("pw.out", ["text: energy, forces,", "pressure, eigenvalues"], TEAL)]
for k, (head, sub, colour) in enumerate(flow):
    x = 0.6 + k * 4.25
    rect(s, x, 1.7, 3.6, 1.55, fill=WHITE, line=LINE, radius=0.08)
    rect(s, x + 0.25, 1.7, 3.1, 0.08, fill=colour)
    text(s, x + 0.2, 1.98, 3.2, 0.4, head, size=14 if k == 1 else 18, color=colour, bold=True, font=MONO, align=PP_ALIGN.CENTER)
    text(s, x + 0.2, 2.5, 3.2, 0.7, sub, size=13, color=MUTED, align=PP_ALIGN.CENTER, spacing=1)
    if k < 2:
        text(s, x + 3.6, 2.12, 0.65, 0.6, "→", size=30, color=ORANGE, bold=True, align=PP_ALIGN.CENTER)
table(s, 0.6, 3.65, 7.4, [["File or program", "Role"], ["tmp/prefix.save/", "density and wavefunctions: needed by the next step"],
                          ["../pseudo/*.UPF", "pseudopotentials, one per element"], ["bands.x, projwfc.x", "post-processing after pw.x"],
                          ["plot_*.py", "plot scripts inside each folder"]],
      widths=[2.6, 4.8], size=13.5, row_h=0.47, mono_first=True)
callout(s, 8.4, 3.65, 4.3, 1.45, "always check two lines", ["`convergence has been achieved`", "`JOB DONE.`"], kind="warn", size=13.5)
callout(s, 8.4, 5.25, 4.3, 1.0, "helper used today", ["`bash scripts/run.sh folder/pw.in`"], kind="info", size=12.5)

s = new_slide("Anatomy of a pw.x input")
code(s, 0.6, 1.7, 7.3, ["&CONTROL", "  calculation='scf', prefix='sample', outdir='./tmp',", "  pseudo_dir='../../pseudo', tprnfor=.true., tstress=.true.,", "/",
                        "&SYSTEM", "  ibrav=0, nat=2, ntyp=1, input_dft='PBE',", "  ecutwfc=40, ecutrho=320, occupations='fixed',", "/",
                        "&ELECTRONS", "  conv_thr=1.0d-9, mixing_beta=0.3,", "/",
                        "ATOMIC_SPECIES", "Si 28.085 Si.pbe-n-rrkjus_psl.1.0.0.UPF", "CELL_PARAMETERS angstrom   (3 lattice vectors)",
                        "ATOMIC_POSITIONS angstrom  (2 Si atoms)", "K_POINTS automatic", "6 6 6 0 0 0"], size=11.5, label="1_cutoff/ecut_40/pw.in (shortened)")
for k, (head, body, colour) in enumerate([("&CONTROL", "what to compute, where to write, forces and pressure on", BLUE),
                                          ("&SYSTEM", "the physics: atoms, functional, **cutoffs in Ry**, occupations", TEAL),
                                          ("&ELECTRONS", "SCF threshold (Ry) and density mixing", ORANGE),
                                          ("cards", "species and UPF file, cell, positions, **k-point grid**", RED)]):
    y = 1.7 + k * 1.22
    rect(s, 8.2, y, 4.5, 1.07, fill=WHITE, line=LINE, radius=0.1)
    rect(s, 8.2, y + 0.15, 0.07, 0.77, fill=colour)
    text(s, 8.45, y + 0.13, 4.1, 0.3, head, size=14, color=colour, bold=True, font=MONO)
    text(s, 8.45, y + 0.47, 4.1, 0.55, body, size=12.5, color=INK)

s = new_slide("From ORCA to Quantum ESPRESSO")
table(s, 0.6, 1.65, 12.1, [["ORCA (molecule)", "Quantum ESPRESSO (crystal)", "Why it changes"],
                           ["def2-SVP / TZVP / QZVP", "ecutwfc, ecutrho (Ry)", "plane waves: one number sets the size of the basis"],
                           ["DEFGRID", "FFT grid, set by ecutrho", "the density lives on a regular grid"],
                           ["coordinates only", "CELL_PARAMETERS + positions", "the cell defines the periodic repetition"],
                           ["no k-points", "K_POINTS", "electrons in a crystal depend on the crystal momentum k"],
                           ["all electrons", "pseudopotential (UPF file)", "core electrons are replaced by an effective potential"],
                           ["TightSCF", "conv_thr (Ry)", "SCF stopping threshold"],
                           ["charge, multiplicity", "tot_charge, nspin, occupations", "metals need fractional occupations (smearing)"]],
      widths=[3.3, 3.9, 4.9], size=13.5, row_h=0.56)
text(s, 0.6, 6.3, 12.1, 0.4, "Total energies of the two codes cannot be compared: pseudopotentials remove the core electrons.", size=14, color=MUTED)

s = new_slide("Map of a pw.x output", notes="Line numbers are those of reference/runs/1_cutoff/ecut_40/pw.out (1150 lines).")
table(s, 0.6, 1.6, 12.1, [["Line", "Search for", "What you read there"],
                          ["2", "Program PWSCF", "version and date"],
                          ["52", "number of atoms/cell", "summary of the input: atoms, electrons, cutoffs, functional"],
                          ["78", "PseudoPot. # 1", "pseudopotential file actually read"],
                          ["641", "number of k points", "k-points left after symmetry, with their weights"],
                          ["678", "Dense  grid", "number of G-vectors and FFT dimensions"],
                          ["733", "iteration #", "SCF iterations with total energy and estimated accuracy"],
                          ["862", "End of self-consistent calculation", "eigenvalues at every k-point follow"],
                          ["976", "highest occupied level", "valence-band maximum (insulators) or Fermi energy (metals)"],
                          ["978", "!    total energy", "the energy to quote, Ry per cell"],
                          ["987", "convergence has been achieved", "must be there"],
                          ["989", "Forces acting on atoms", "forces in Ry/bohr (zero by symmetry in Si)"],
                          ["1017", "total   stress", "stress tensor and pressure P in kbar"],
                          ["1148", "JOB DONE.", "must be the last line"]], widths=[0.9, 4.6, 6.6], size=12.5, row_h=0.37)

# ================================================================== part 1
section(1, "Cutoff convergence", "How many plane waves do I need?",
        ["Two cutoffs: wavefunctions and density", "A controlled series on bulk silicon", "Energy and pressure do not converge at the same rate"], "50 s")

s = new_slide("Plane waves and the cutoff")
text(s, 0.6, 1.7, 7.2, 3.6, ["Each orbital is a sum of plane waves:  ψ(r) = Σ c(G) exp[i(k+G)·r]",
                             "Keep only the plane waves with kinetic energy below `ecutwfc`.",
                             "The density needs a second, larger cutoff: `ecutrho`.",
                             "One number controls the basis: increase it until the result stops changing."],
     size=17, bullets=True, spacing=13)
stat(s, 8.1, 1.7, 2.2, 1.55, "645", "plane waves\nat 20 Ry", BLUE, vsize=26)
stat(s, 10.5, 1.7, 2.2, 1.55, "4279", "plane waves\nat 80 Ry", RED, vsize=26)
callout(s, 8.1, 3.5, 4.6, 1.75, "pseudopotential file", ["The Si UPF header suggests at least 44 Ry and 175 Ry. A suggestion to test, not a result."], kind="info", size=13.5)
code(s, 0.6, 5.55, 12.1, ["  ecutwfc=40, ecutrho=320,        # Ry;  in this series ecutrho = 8 × ecutwfc"], size=14, label="&SYSTEM")

s = new_slide("The crystal: silicon", notes="Open structures/si.cif in VESTA or ase gui structures/si.extxyz. "
              "The lattice parameter 5.43 A is imposed: it is not the PBE equilibrium value, which is why the pressure is not zero.")
picture(s, "si.png", 0.6, 1.65, 6.3, 5.05)
stat(s, 7.2, 1.65, 2.6, 1.5, "2", "atoms in the\nprimitive cell", BLUE, vsize=26)
stat(s, 10.1, 1.65, 2.6, 1.5, "5.43 Å", "lattice parameter\n(imposed input)", TEAL, vsize=26)
text(s, 7.2, 3.45, 5.5, 2.0, ["Diamond structure: each Si has 4 neighbours at a√3/4 = 2.351 Å.", "The cell vectors are not orthogonal.",
                             "Exercise: open `structures/si.cif` and measure the bond length."], size=14.5, bullets=True, spacing=8)
callout(s, 7.2, 5.55, 5.5, 1.15, "notice", ["The lattice parameter is not optimized: the pressure will not be zero."], kind="take", size=13.5)

s = new_slide("The test", notes="Ask for the prediction before running. About 50 s for the 12 jobs.")
text(s, 0.6, 1.7, 7.0, 2.8, ["Si, PBE, fixed geometry, 6×6×6 k-points.", "Series 1: `ecutwfc` = 20 … 80 Ry, with `ecutrho` = 8 × `ecutwfc`.",
                             "Series 2: `ecutrho` = 200 … 600 Ry, at `ecutwfc` = 50 Ry.", "Reference = the largest cutoff of each series."],
     size=17, bullets=True, spacing=12)
callout(s, 8.0, 1.7, 4.7, 1.9, "predict", ["Does the energy go **up or down** when the cutoff grows? And the pressure?"], size=17)
code(s, 0.6, 4.75, 12.1, ["$ bash scripts/run.sh 1_cutoff/ecut_*/pw.in 1_cutoff/rho_*/pw.in      # 12 jobs, 50 s",
                          "$ cd 1_cutoff", "$ python plot_cutoff.py                                             # table + two figures"], size=14, label="terminal")

s = new_slide("Result: wavefunction cutoff")
picture(s, "ecut_convergence.png", 0.6, 1.65, 12.1, 4.0)
text(s, 0.6, 5.85, 12.1, 0.9, ["The energy only goes **down**: plane waves are a variational basis, like a growing Gaussian basis.",
                              "Below 1 meV/atom from 40 Ry (0.92 meV); 0.28 meV at 50 Ry. Reference: 80 Ry, not the exact limit."], size=14.5, bullets=True, spacing=5)

s = new_slide("Result: density cutoff")
picture(s, "rho_convergence.png", 0.6, 1.65, 12.1, 4.0)
text(s, 0.6, 5.85, 12.1, 0.9, ["At 50 Ry the energy changes by less than 0.1 meV/atom between `ecutrho` = 200 and 600 Ry.",
                              "This pseudopotential is ultrasoft: with other types the density cutoff matters much more. Always test it."], size=14.5, bullets=True, spacing=5)

s = new_slide("Decision")
stat(s, 0.6, 1.7, 2.85, 1.75, "14 meV", "per atom, error at 20 Ry\nagainst 80 Ry", RED, vsize=25)
stat(s, 3.65, 1.7, 2.85, 1.75, "0.28 meV", "per atom, error at 50 Ry", TEAL, vsize=25)
stat(s, 6.7, 1.7, 2.85, 1.75, "1.7 kbar", "pressure error at 20 Ry", RED, vsize=25)
stat(s, 9.75, 1.7, 2.95, 1.75, "6 ×", "run time, 20 → 80 Ry\n(1.4 s → 8.4 s)", BLUE, vsize=25)
text(s, 0.6, 3.85, 7.3, 2.7, ["Choose the tolerance first, then the cutoff: 1 meV/atom → 40 Ry; 0.3 meV/atom → 50 Ry.",
                             "The pressure needs its own check: it is a derivative of the energy.",
                             "This test was done at one k-point grid. Check the choice again at the final grid."], size=16.5, bullets=True, spacing=11)
callout(s, 8.3, 3.85, 4.4, 1.5, "we continue with", ["`ecutwfc=60, ecutrho=480`"], kind="take", size=14.5)

# ================================================================== part 2
section(2, "k-point convergence", "How finely must I sample the Brillouin zone?",
        ["Why a crystal needs k-points", "A series of N × N × N grids", "Symmetry reduces the work"], "50 s")

s = new_slide("Why k-points")
card(s, 0.6, 1.7, 3.9, 2.9, "Bloch states", ["In a crystal each orbital has a crystal momentum **k**.", "Energy and density are averages over all k in the Brillouin zone."], colour=BLUE, size=14.5)
card(s, 4.72, 1.7, 3.9, 2.9, "A grid", ["The average is replaced by a sum over a regular **N × N × N** grid.", "More points = better average."], colour=TEAL, size=14.5)
card(s, 8.84, 1.7, 3.86, 2.9, "Symmetry", ["Equivalent points are computed once.", "14 × 14 × 14 = 2744 points become **104**."], colour=ORANGE, size=14.5)
code(s, 0.6, 4.9, 12.1, ["K_POINTS automatic", "8 8 8 0 0 0            # grid N1 N2 N3, then shifts (0 = grid contains the Gamma point)"], size=14, label="pw.in")
text(s, 0.6, 6.3, 12.1, 0.4, "A molecule in ORCA has no k-points: there is nothing to average over.", size=14, color=MUTED)

s = new_slide("The test", notes="About 50 s for the 7 jobs.")
text(s, 0.6, 1.7, 7.0, 2.8, ["Same silicon cell, `ecutwfc` = 60 Ry, `ecutrho` = 480 Ry.", "Only the grid changes: N = 2, 4, 6, 8, 10, 12, 14.",
                             "Reference = the 14 × 14 × 14 grid."], size=17, bullets=True, spacing=12)
callout(s, 8.0, 1.7, 4.7, 2.1, "predict", ["Is the energy error **always positive**, as it was for the cutoff? Does it have to fall smoothly?"], size=16)
code(s, 0.6, 4.75, 12.1, ["$ bash scripts/run.sh 2_kpoints/k_*/pw.in      # 7 jobs, 50 s", "$ cd 2_kpoints", "$ python plot_kpoints.py                       # table + figure"],
     size=14, label="terminal")

s = new_slide("Result: k-point grid")
picture(s, "k_convergence.png", 0.6, 1.65, 12.1, 4.0)
text(s, 0.6, 5.85, 12.1, 0.9, ["2 × 2 × 2 is wrong by 1.3 eV/atom and 79 kbar: an unconverged grid is a different material.",
                              "Below 1 meV/atom from 10 × 10 × 10 (0.35 meV); 8 × 8 × 8 gives 1.9 meV."], size=14.5, bullets=True, spacing=5)

s = new_slide("Decision")
stat(s, 0.6, 1.7, 2.85, 1.75, "1.9 meV", "per atom, 8 × 8 × 8\nagainst 14 × 14 × 14", RED, vsize=25)
stat(s, 3.65, 1.7, 2.85, 1.75, "0.35 meV", "per atom, 10 × 10 × 10", TEAL, vsize=25)
stat(s, 6.7, 1.7, 2.85, 1.75, "0.06 meV", "per atom, 12 × 12 × 12", TEAL, vsize=25)
stat(s, 9.75, 1.7, 2.95, 1.75, "104", "k-points actually used\nat 14 × 14 × 14", BLUE, vsize=25)
text(s, 0.6, 3.85, 7.3, 2.7, ["The k-point error is **not variational**: it can have either sign and need not fall smoothly.",
                             "Here the k-point error is larger than the cutoff error: 8 × 8 × 8 is worse than 40 Ry.",
                             "The reference is the densest grid that was run, not the exact limit."], size=16.5, bullets=True, spacing=11)
callout(s, 8.3, 3.85, 4.4, 2.0, "rule", ["Converge cutoff and k-points **together** for the quantity you report. Metals need denser grids."], kind="take", size=14)

# ================================================================== part 3
section(3, "Electronic structure", "Bands and projected DOS of silicon",
        ["A self-consistent density first", "Then eigenvalues along a path, or on a dense grid", "One energy zero for both plots"], "30 s")

s = new_slide("Two branches, three steps each")
card(s, 0.6, 1.7, 3.9, 2.75, "SCF", ["`calculation='scf'`", "8 × 8 × 8 grid.", "Gives the density, saved in `tmp/`."], colour=BLUE, number=1, size=14)
card(s, 4.72, 1.7, 3.9, 2.75, "Fixed density", ["`'bands'` along **L–Γ–X–W**", "or `'nscf'` on a 10 × 10 × 10 grid.", "The density is not updated."], colour=TEAL, number=2, size=14)
card(s, 8.84, 1.7, 3.86, 2.75, "Post-processing", ["`bands.x` → bands to plot", "`projwfc.x` → DOS projected on Si s and p"], colour=ORANGE, number=3, size=14)
code(s, 0.6, 4.75, 12.1, ["$ bash scripts/electronic.sh              # the six steps, in order (30 s)", "$ cd 3_electronic_structure", "$ python plot_bands_pdos.py"],
     size=14, label="terminal")
text(s, 0.6, 6.3, 12.1, 0.4, "A path shows how the levels change with k. A uniform grid gives the weights needed to count states (DOS).", size=14, color=MUTED)

s = new_slide("Silicon: bands and projected DOS", notes="Energy zero: highest occupied level of the SCF, 6.2076 eV. "
              "pDOS on a 10x10x10 grid with 0.01 Ry broadening: its fine structure is not converged.")
picture(s, "si_bands_pdos.png", 0.6, 1.65, 8.3, 5.05)
stat(s, 9.2, 1.65, 3.5, 1.5, "0.57 eV", "Kohn–Sham gap\non this path", RED, vsize=26)
text(s, 9.2, 3.4, 3.5, 2.0, ["Top of the valence band at **Γ**.", "Bottom of the conduction band between Γ and X: an **indirect** gap.",
                            "Lowest band: Si s. Upper valence bands: Si p."], size=13.5, bullets=True, spacing=7)
callout(s, 9.2, 5.35, 3.5, 1.35, "careful", ["The Kohn–Sham gap is not the measured gap."], kind="warn", size=13)

# ================================================================== part 4
section(4, "Adsorption energy", "Hydrogen on the Al(111) surface",
        ["A surface is a slab with vacuum", "A metal needs smearing", "Three total energies, one difference"], "1 min")

s = new_slide("The model: a slab", notes="Open structures/al111_2h.cif in VESTA. H on both faces keeps the slab symmetric, so there is no net dipole.")
picture(s, "al111_clean.png", 0.6, 1.65, 3.9, 3.6)
picture(s, "al111_2h.png", 4.7, 1.65, 3.9, 3.6)
text(s, 0.6, 5.3, 3.9, 0.3, "clean slab", size=13, color=MUTED, bold=True, align=PP_ALIGN.CENTER)
text(s, 4.7, 5.3, 3.9, 0.3, "slab with 2 H", size=13, color=MUTED, bold=True, align=PP_ALIGN.CENTER)
text(s, 8.9, 1.7, 3.8, 3.6, ["3 Al layers, then vacuum: the cell is 20.7 Å long.", "One H on **each** face, 1.6 Å above an Al atom.",
                            "k-points 6 × 6 × 1: no sampling across the vacuum.", "H₂ alone in a 12 Å box, Γ point only."], size=14, bullets=True, spacing=8)
code(s, 0.6, 5.75, 12.1, ["  occupations='smearing', smearing='mv', degauss=0.02,      # a metal has partly filled bands"], size=13, label="&SYSTEM, slab inputs")

s = new_slide("Three energies, one difference")
table(s, 0.6, 1.65, 7.2, [["Calculation", "Total energy (Ry)"], ["clean Al(111) slab", "−118.45905576"], ["slab + 2 H", "−120.73760272"], ["H₂ molecule", "−2.33310695"]],
      widths=[3.6, 3.6], size=15, row_h=0.52)
rect(s, 0.6, 3.95, 7.2, 1.05, fill=WHITE, line=LINE, radius=0.1)
text(s, 0.8, 3.95, 6.8, 1.05, "E_ads = [ E(slab + 2H) − E(slab) − E(H₂) ] / 2", size=17, color=NAVY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
code(s, 0.6, 5.25, 7.2, ["$ bash scripts/run.sh 4_adsorption/*/pw.in", "$ cd 4_adsorption", "$ python adsorption_energy.py"], size=13, label="terminal")
stat(s, 8.1, 1.65, 4.6, 1.6, "+0.37 eV", "per H atom, relative to ½ H₂", RED, vsize=30)
callout(s, 8.1, 3.45, 4.6, 3.25, "what this number is not", ["Positive: not favourable **in this model**.", "The geometry is fixed and not relaxed, the slab is thin, and there is no zero-point energy.",
                                                           "It shows the workflow, not the physics of H on Al."], kind="warn", size=13.5)

# ================================================================== closing
state["part"] = "Wrap-up"
s = new_slide("Checklist before you trust a number")
pill_list(s, ["`JOB DONE.` is the last line.", "`convergence has been achieved` is present.", "The cutoffs are converged for the quantity you report.",
              "The k-point grid is converged for the same quantity.", "Energy differences use the same cutoffs, pseudopotentials and smearing.",
              "Every number has a unit: Ry, eV, kbar, Å."], TEAL, symbol="✓")

s = new_slide("Sources")
text(s, 0.6, 1.75, 12.1, 4.6, ["Quantum ESPRESSO input documentation:  https://www.quantum-espresso.org/Doc/INPUT_PW.html",
                              "P. Giannozzi et al., J. Phys.: Condens. Matter 21, 395502 (2009).",
                              "Pseudopotentials: PSLibrary 1.0.0 (A. Dal Corso), files and checksums in `pseudo/manifest.json`.",
                              "All numbers and figures on these slides were computed for this course with Quantum ESPRESSO 7.1 (PBE, one core).",
                              "Inputs: `QE_Lesson/`      Outputs of the instructor's runs: `QE_Lesson/reference/runs/`",
                              "No experimental value is quoted here: look them up and cite the source."],
     size=17.5, bullets=True, spacing=15)

out = Path(__file__).resolve().parent / "QE_Lesson.pptx"
prs.save(out)
print(f"Written {out} ({state['page']} slides; progress bar assumes {state['total']})")
