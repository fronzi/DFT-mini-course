# ORCA lesson: hands-on molecular DFT

Live lesson for PhD students. Order: convergence tests → SCF, forces, geometry → vibrational spectra →
orbitals, pDOS, densities → TDDFT → more ORCA → reaction path (NEB). Every folder is ready to run. All run times are for one core.

## Start here

| I want to… | Open |
|---|---|
| copy and paste the commands during the lesson | `COMMANDS.md` / `COMMANDS.pdf` |
| run and plot everything from VS Code | `ORCA_Lesson.ipynb` |
| show slides (41) | `slides/ORCA_Lesson.pptx` (editable), `slides/ORCA_Lesson.pdf`; rebuild with `python slides/build_slides.py` |
| explain what each block of the output means | `OUTPUT_GUIDE.md` / `.pdf` |
| read how basis sets are built (instructor background) | `BASIS_SET_NOTES.md` / `.pdf` |
| prepare the lesson: timing, answers, what was verified | `INSTRUCTOR_NOTES.md` |
| non-obvious things students can notice in the results (instructor) | `THINGS_TO_NOTICE.md` / `.pdf` |

First commands:

```bash
cd ~/projects/DFT-mini-course/ORCA_Lesson
```

```bash
which orca && python3 -c "import numpy, matplotlib, ase; print('python OK')"
```

```bash
bash scripts/run.sh 1_convergence/*/*/*.inp && python3 scripts/convergence.py && open 1_convergence/convergence.png
```

## Requirements

- ORCA 6.1.1 (free for academic use; install from the official site with your own account). `orca` in `PATH`, or `export ORCA_BIN=/full/path/to/orca`. Serial runs only: no MPI needed.
- Python 3.10+ with `numpy`, `matplotlib`, `ase`. Notebook: also `ipykernel`. Rebuilding the slides: `python-pptx`.
  Everything is in the conda env `DFT`: `conda env create -f environment.yml` (or `conda env update -n DFT -f environment.yml`;
  pip: `python -m pip install -r requirements.txt`). `environment.lock.yml` is the exact export of the tested env.
  In VS Code choose the kernel *DFT*.
- Optional viewers: VESTA and Avogadro 2 (cube files, structures, vibrations).

## Folder map

| Path | Content | Run time |
|---|---|---|
| `1_convergence/` | water, fixed geometry: `basis/` (3 bases × bent and linear), `grid/` (3), `scf/` (4) | 45 s |
| `2_scf_geometry/a_single_point/` | energy + forces on distorted water (`EnGrad`) | 4 s |
| `2_scf_geometry/b_optimization/` | geometry optimization (`TightOpt`) | 20 s |
| `3_vibrations/a_water/` | `Freq` + IR + Raman | 40 s |
| `3_vibrations/b_co2/` | IR against Raman, mutual exclusion | 2 min |
| `3_vibrations/c_benzene/` | 30 modes, vDOS against spectra (def2-SVP, DEFGRID2) | 4 min |
| `3_vibrations/d_water_diffuse/` | exercise: Raman with diffuse functions (def2-TZVPD) | 1 min |
| `4_electronic_structure/a_water/`, `b_benzene/` | levels, pDOS, cube files of density, HOMO, LUMO | 3 s, 25 s |
| `5_tddft/a_formaldehyde_tda/`, `b_formaldehyde_full_tddft/` | excited states and UV/Vis spectrum | 10 s, 12 s |
| `6_more_orca/` | implicit solvent (CPCM), open-shell NO, HCl bond scan | 1 min |
| `7_neb/a_reactant_HCN/`, `b_product_HNC/` | the two minima of HCN → HNC (def2-SVP) | 8 s each |
| `7_neb/c_neb_ts/` | NEB, transition state and its frequencies (`NEB-TS Freq`, 5 images) | 9 min |
| `scripts/` | runner and analysis (see below) | |
| `figures/` | figures used in slides and notes (PNG + PDF) | |
| `reference/` | the same folders **with outputs** from the instructor's runs: fallback if a run fails in class | |
| `tests/test_scripts.py` | 16 fast checks of the analysis code against raw ORCA files | 2 s |

## Scripts

| Script | Does | Writes |
|---|---|---|
| `run.sh a.inp [b.inp …]` | `cd` to each folder and `orca name.inp > name.out`; skips finished jobs; `--force` reruns and keeps the old files in `old_<date>/` | `name.out` and ORCA files |
| `run_all.sh` | runs every input of the lesson in order (about 20 minutes) | |
| `make_all_figures.sh [reference]` | regenerates every figure from finished outputs | all PNG/PDF |
| `convergence.py [folder]` | table and plot of the three series | `convergence.csv/.png/.pdf` |
| `energy_forces.py x.out` | SCF energy, HOMO/LUMO, forces in eV/Å | `x_scf.png`, `x_forces.png` |
| `optimization.py x.out` | energy and gradient per cycle, bond lengths and angle | `x_opt.png` |
| `spectra.py x.out [--fwhm 20]` | vDOS, IR and Raman | `x_spectra.png`, `x_modes.csv` |
| `levels_pdos.py x.out` | level diagram and Löwdin pDOS | `x_levels_pdos.png`, `x_levels.csv`, `x_pdos.csv` |
| `make_cubes.sh x.out [N]` | drives `orca_plot`: density, HOMO, LUMO | `x_density.cube`, `x_HOMO.cube`, `x_LUMO.cube` |
| `plot_cube.py a.cube […] [--iso 0.05]` | quick isosurface picture, integral check | `a.png` |
| `uvvis.py x.out [--fwhm 0.3]` | excited states table and UV/Vis spectrum | `x_uvvis.png`, `x_states.csv` |
| `neb.py x.out` | NEB energy profile, barriers, structures of the images | `x_neb.png`, `x_neb.csv` |
| `3_vibrations/plot_raman.py` | run **inside** `3_vibrations`: Raman spectrum of every job there, plus def2-TZVP against def2-TZVPD; `--laser 532` converts activities to relative intensities | `<job>_raman.png/.csv`, `raman_basis_comparison.png` |
| `3_vibrations/plot_ir.py` | run **inside** `3_vibrations`: IR spectrum of every job there (sticks in km/mol + broadened curve), plus def2-TZVP against def2-TZVPD; `--transmittance` draws the bands pointing down | `<job>_ir.png/.csv`, `ir_basis_comparison.png` |
| `5_tddft/plot_uvvis.py` | run **inside** `5_tddft`: UV/Vis spectrum of every TDDFT job there, plus TDA against full TDDFT | `<job>_uvvis.png`, `uvvis_comparison.png` |
| `plot_basis.py [--element O]` | radial functions of def2-SVP/TZVP/QZVP | `figures/basis_*.png` |
| `orca_parse.py` | the parsers used by all scripts (import only) | |

Every plotting script also writes a vector PDF next to the PNG. Add `reference/` in front of a path to analyse the stored outputs.

## Method used everywhere

PBE0, RIJCOSX with `def2/J`, def2-TZVP, `DEFGRID3`, `TightSCF`, closed shell, gas phase, unless the folder name or the
first comment line of the input says otherwise (benzene and NEB: def2-SVP; benzene frequencies and NEB: `DEFGRID2`,
the ORCA default; convergence series: the knob under test; NO: `UKS`).

## Caveats that belong with the figures

- **Convergence plot**: differences are taken against the most expensive case of each series, not against an exact limit. Gap values have 0.1 meV resolution.
- **Spectra, pDOS, UV/Vis**: all peak widths are Gaussian plotting choices (20 cm⁻¹, 0.5 eV, 0.3 eV), not physical linewidths. Frequencies are harmonic.
- **Raman activities** with def2-TZVP are not converged with the basis: with def2-TZVPD they change by up to a factor 7.6 for water (`3_vibrations/d_water_diffuse/`). The def2-TZVPD values were not checked against a larger basis.
- **Empty orbitals with positive energy** (LUMO of water) are not bound states; their energy and the Kohn–Sham gap depend on the basis.
- **TDDFT states above about 8 eV** in formaldehyde are likely Rydberg-like and would need diffuse functions; not tested.
- **Isosurface pictures** from `plot_cube.py` are quick previews (shell of grid points). Use VESTA or Avogadro for real 3D views.
- **NEB barrier** (2.05 eV for HCN → HNC): electronic energy, def2-SVP, no zero-point or thermal correction; not converged with the basis (not tested).
- No experimental value is quoted anywhere in this folder.

## Provenance

All numbers in the documents come from the runs in `reference/` (ORCA 6.1.1, macOS arm64, one core, 17–18 November 2026).
Older ORCA material of the course (`../lesson1_orca/`, `../ORCA_Hands_On_Lab/`) is untouched; this folder supersedes it.
ORCA documentation: <https://www.faccts.de/docs/orca/6.1/manual/>.
