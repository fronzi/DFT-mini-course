# Validation record — 8 December 2026

## ORCA content check

Inspected ORCA_Lesson README, instructor notes, script names and directory layout.
Existing molecular basis/grid/SCF, geometry, spectra, orbital/pDOS, TDDFT and NEB
content informed the progression. ORCA computations were not rerun or revalidated.

## Quantum ESPRESSO execution

Actually executed local ARM64 QE 7.1, one MPI process and one OpenMP thread, using
`/Users/user/materiapps/espresso/espresso-7.1-1/bin/pw.x` and its bands/projwfc tools.
Python environment: DFT, Python 3.13, ASE 3.29.0, NumPy 2.5.5, Matplotlib 3.11.2.
No new electronic-structure program or Python package was installed.

Completed: five ecutwfc SCFs, four independent ecutrho SCFs, five k-mesh SCFs,
three adsorption-reference SCFs, two electronic-structure branch SCFs, a bands
calculation, NSCF, bands.x and projwfc.x. Raw `pw.out` and `post.out` remain next
to delivered inputs. CSV and PNG/PDF plots derive from these actual outputs.
Scratch save directories are retained for optional further postprocessing.

The SCF parser requires electronic convergence, a final `!` energy and JOB DONE.
Bands/NSCF use completion checks without imposing an SCF convergence message.
The first runner incorrectly imposed an SCF-only check on bands; corrected runner
and successful postprocessing supersede that diagnostic in electronic.log.
An initial analysis attempt while adsorption was still running correctly rejected
incomplete output. The final analysis used completed outputs.
Some QE outputs report IEEE floating-point flags at termination. Energies are finite
and SCFs completed, but those flags have not been diagnosed at compiler/runtime level.

## Numerical results and limits

Cutoff at fixed 6³ mesh: 40 Ry differs from 60 Ry by 0.777157 meV/atom;
50 Ry differs by 0.136261 meV/atom. This does not establish convergence of the
combined cutoff/k limit. At 50 Ry, ecutrho=400 versus 500 Ry differs by
0.005170 meV/atom. These are computed differences against finite sampled references.

At fixed 60/480 Ry, 8³ differs from 10³ by 1.583022 meV/atom. None of the
smaller meshes shown establishes the proposed 1 meV/atom target against 10³.
Convergence of 10³ itself against denser meshes is not verified.

Final corrected atop adsorption example:

| Quantity | Actual energy (Ry/cell) |
|---|---:|
| Clean Al(111) slab | -118.45905576 |
| Same slab with two H on opposite atop sites | -120.73760272 |
| Singlet H₂ in cubic box | -2.33310695 |

Using 13.605693122994 eV/Ry gives **+0.3711632404 eV/H** relative to ½H₂.
This is the finite-smearing, fixed-geometry electronic value; equilibrium energy,
ZPE, entropy and research-grade slab/k/cutoff/coverage convergence are not computed.
Raw `!` lines were checked against extracted values and the balanced formula.

An initial geometry placed the lower H at the upper H lateral coordinate, which
is a different site on the lower ABC layer. It gave +0.6054457248 eV/H and was
superseded. Its exact input/output and derived table remain in
`reference/superseded_geometry/`, excluded from the final analysis. The corrected
prepare.py explicitly checks inversion symmetry modulo cell translations.

## Structure and electronic plots

ASE export/readback checks species, coordinates, cell and PBC for all four structures.
QE input geometries and UPF relative paths were parsed with ASE. SHA256 values
were compared with manifest.json. Static structural figures were generated and
inspected. Interactive ASE GUI/VESTA operation was not tested.

The Si path coordinates were checked against ASE's fcc special points:
L=(½,½,½), Γ=(0,0,0), X=(½,0,½), W=(½,¼,¾).
Bands and pDOS share the bands-branch SCF occupied reference, 6.2076 eV.
pDOS plots sum atom-resolved LDOS columns for s and p across both Si atoms,
with Gaussian 0.01 Ry broadening, states/eV per primitive cell. Numerical plot
sources are in figures/*.csv. Dense-mesh convergence of these spectra is not verified.

## Tool and document checks

Parser tests cover complete synthetic text, truncated text and nonconverged text;
test strings are explicitly synthetic and are not scientific reference results.
Shell syntax and delivered QE input structure/pseudopotential paths were checked.
The notebook is provided unexecuted; its analysis commands were executed separately.

The default Matplotlib font discovery stalled; a readable existing font cache was
copied to local .mplconfig for these runs. On affected machines set
`MPLCONFIGDIR=$PWD/.mplconfig` from QE_Lesson. This is an environment workaround.
The bundled local QE INPUT_PW.html was empty. Online official manuals are version
7.5; delivered long-established keywords were successfully read by QE 7.1.

The Tectonic PDF build could not write its external cache. Guide PDFs use the
ReportLab fallback from the same editable Markdown. Slide PDF is a local copy of
the rendered editable Spaces presentation. No PowerPoint desktop verification
was performed. Rebuild scripts document their dependencies and paths.

Guide PDFs (three student pages, one instructor page) and all slide layouts were
rendered and visually inspected. Structural panels and convergence charts were
reviewed after correction; chart smoothing was disabled to show sampled values.
Final local slide PDF contains 23 pages.

## Update — 9 December 2026

Restructured so that every part is ready to launch and plotted from its own folder.

- Outputs of 8 December moved, unchanged, to `reference/original_runs_2026-12-08/` (inputs, `pw.out`,
  scratch, tables, figures, and the scripts that produced them).
- Inputs regenerated with `scripts/prepare.py`: the Si series now print the stress (`tstress=.true.`)
  and are longer (`ecutwfc` to 80 Ry, `ecutrho` to 600 Ry, k grids to 14³). No other keyword changed.
- All 28 steps (19 SCF for the series, 2 + 2 + 2 for bands and pDOS, 3 for adsorption) were run again
  with QE 7.1, one core, into `reference/runs/`; every output ends with `JOB DONE.` and every SCF
  reports convergence. Total wall time 188 s.
- Reproducibility check (nothing fitted): the energies of all inputs that also existed on 8 December
  are identical to the last printed digit (for example `ecut_40`: −22.83795744 Ry; adsorption
  +0.3711632 eV/H).
- New numbers: energy error 0.92 / 0.28 / 0.14 / 0.06 meV per atom at 40 / 50 / 60 / 70 Ry against
  80 Ry; 1.93 / 0.35 / 0.06 meV per atom at 8³ / 10³ / 12³ against 14³. The earlier statement that
  no grid met 1 meV/atom is superseded: 10³ does, against 14³. The 14³ reference itself is not
  verified against a denser grid.
- Pressure at fixed a = 5.43 Å: 20.9 kbar (6³, 80 Ry) and 20.15 kbar (14³, 60 Ry); it is not zero
  because the lattice parameter is an input, not the PBE equilibrium value. The 2³ grid gives 99 kbar.
- New plot scripts inside the folders (`plot_cutoff.py`, `plot_kpoints.py`, `plot_bands_pdos.py`,
  `adsorption_energy.py`) and `scripts/plot_structures.py` were run on `reference/runs/`; every
  figure was rendered and inspected. `scripts/run.sh` now skips finished jobs and never overwrites.
- Slides rebuilt as `slides/QE_Lesson.pptx` (27 slides), exported to PDF with PowerPoint, every
  page inspected. Old deck kept in `slides/old/`.
- Not done: the notebook `QE_Lesson.ipynb` was not re-executed (its commands still exist);
  `INSTRUCTOR_NOTES.md` was not rewritten; the guide PDFs were not rebuilt after the edits to
  `STUDENT_GUIDE.md`; VESTA / ASE GUI steps were not tested.
- Live test: a clean copy of the lesson (no outputs) was run with `bash scripts/run_all.sh`, then the
  four plot scripts were launched from inside their folders; all finished and gave the numbers above.
  A second `run.sh` call on a finished job was skipped, as intended.
