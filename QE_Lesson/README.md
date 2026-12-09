# Quantum ESPRESSO: from molecular DFT to simple lattices

Hands-on companion to `../ORCA_Lesson`, in scientific English. Core: 90 minutes.
The final example is **adsorption** of hydrogen at a surface, not absorption into bulk.

## Start here

| I want to… | Open |
|---|---|
| run a part and plot it | the folder of that part: every folder has ready `pw.in` files and its own plot script |
| show slides (27, same design as the ORCA lesson) | `slides/QE_Lesson.pptx` (editable), `slides/QE_Lesson.pdf` |
| read the procedure and the physics | `STUDENT_GUIDE.md`, `INSTRUCTOR_NOTES.md` |
| see finished outputs without running | `reference/runs/` (same folders, with `pw.out`, tables and figures) |
| know what was verified | `VALIDATION.md` |

Use the `DFT` conda environment (numpy, matplotlib, ase). Quantum ESPRESSO 7.1 executables
(`pw.x`, `bands.x`, `projwfc.x`) must be in `PATH`, or set `PW_BIN`, `BANDS_BIN`, `PROJWFC_BIN`.
One core is enough: the whole lesson takes about 3 minutes of computing.

```bash
cd ~/projects/DFT-mini-course/QE_Lesson
conda activate DFT
which pw.x bands.x projwfc.x
```

Part 1, cutoff (12 jobs, 50 s), then the plot from inside the folder:

```bash
bash scripts/run.sh 1_cutoff/ecut_*/pw.in 1_cutoff/rho_*/pw.in
cd 1_cutoff && python plot_cutoff.py && cd ..
```

Part 2, k-points (7 jobs, 50 s):

```bash
bash scripts/run.sh 2_kpoints/k_*/pw.in
cd 2_kpoints && python plot_kpoints.py && cd ..
```

Part 3, bands and projected DOS (6 steps, 30 s):

```bash
bash scripts/electronic.sh
cd 3_electronic_structure && python plot_bands_pdos.py && cd ..
```

Part 4, adsorption energy (3 jobs, 1 min):

```bash
bash scripts/run.sh 4_adsorption/*/pw.in
cd 4_adsorption && python adsorption_energy.py && cd ..
```

Everything at once: `bash scripts/run_all.sh`. To plot the stored outputs instead of your own,
give the reference folder to the script, for example `python plot_cutoff.py ../reference/runs/1_cutoff`.

`scripts/run.sh` does `cd <folder> && pw.x -in pw.in > pw.out` for each input. It skips a job
whose output already ends with `JOB DONE.`; `--force` reruns it and moves the old output to
`old_<date>/` (nothing is deleted). It picks `pw.x`, `bands.x` or `projwfc.x` from the first namelist.
If Matplotlib is slow to start on this Mac, set `export MPLCONFIGDIR=$PWD/.mplconfig` first.

| Folder | Content | Plot script in the folder |
|---|---|---|
| `1_cutoff/ecut_20 … ecut_80` | Si, 2 atoms: `ecutwfc` series with `ecutrho` = 8 × `ecutwfc`, 6×6×6 k-points | `plot_cutoff.py` |
| `1_cutoff/rho_200 … rho_600` | `ecutrho` series at `ecutwfc` = 50 Ry | `plot_cutoff.py` |
| `2_kpoints/k_2 … k_14` | N×N×N grids at 60/480 Ry | `plot_kpoints.py` |
| `3_electronic_structure/` | bands along L–Γ–X–W and Si s/p projected DOS | `plot_bands_pdos.py` |
| `4_adsorption/` | Al(111) slab, slab + 2 H, H₂ | `adsorption_energy.py` |
| `structures/`, `figures/` | input geometries (CIF, extxyz) and all figures (PNG + PDF) | `scripts/plot_structures.py` |
| `pseudo/` | the three UPF pseudopotential files, with checksums | `plot_pseudo.py`: local potential, pseudo and all-electron wavefunctions, projectors, charge → `figures/pseudo_<element>.png` |
| `reference/runs/` | the same four folders with outputs, tables and figures (9 December 2026) | |
| `reference/original_runs_2026-12-08/` | the first set of runs, kept unchanged | |
| `scripts/prepare.py` | regenerates every `pw.in` and the structure files from ASE | |

The plot scripts print a table (energy, difference from the last case in meV per atom, pressure,
run time) and write CSV + PNG + PDF next to the outputs they read. They stop with a clear message
if an output is missing or not converged: nothing is interpolated.

## Pseudopotentials and sources

PBE PSLibrary 1.0.0 UPF files originate from the official QE repository:
<https://pseudopotentials.quantum-espresso.org/upf_files/>.
`pseudo/manifest.json` records exact URLs and SHA256 checksums. UPF headers retain
creator, generation input and cutoff suggestions. Si uses USPP, Al and H use PAW.
Do not compare their absolute total energies with all-electron ORCA values.
PSLibrary declares GNU GPL v2 or later: https://github.com/dalcorso/pslibrary .
The upstream license is included as `pseudo/LICENSE`; original UPF metadata is intact.

The bundled local INPUT_PW.html was inspected but contains an empty body.
Keyword documentation was therefore checked against online
QE 7.5 [pw.x](https://www.quantum-espresso.org/Doc/INPUT_PW.html),
[bands.x](https://www.quantum-espresso.org/Doc/INPUT_BANDS.html),
[projwfc.x](https://www.quantum-espresso.org/Doc/INPUT_PROJWFC.html).
Only long-established keywords shared with the installed release are used.
Methods: Giannozzi et al., J. Phys.: Condens. Matter **21**, 395502 (2009),
https://doi.org/10.1088/0953-8984/21/39/395502;
Dal Corso, Comput. Mater. Sci. **95**, 337–350 (2014),
https://doi.org/10.1016/j.commatsci.2014.07.043.

## Results of the reference runs (9 December 2026)

| Quantity | Value | Reference point |
|---|---:|---|
| energy error at `ecutwfc` = 40 / 50 / 60 Ry | 0.92 / 0.28 / 0.14 meV per atom | 80 Ry |
| energy error at `ecutrho` = 200 Ry (`ecutwfc` 50) | 0.08 meV per atom | 600 Ry |
| energy error at 8³ / 10³ / 12³ k-points | 1.93 / 0.35 / 0.06 meV per atom | 14³ |
| pressure at 60/480 Ry, 14³ | 20.15 kbar | lattice parameter 5.43 Å is imposed, not optimized |
| Kohn–Sham gap of Si on the L–Γ–X–W path | 0.57 eV | PBE, not the measured gap |
| adsorption energy of H on Al(111), atop, fixed geometry | +0.371 eV per H | relative to ½ H₂ |

Limits that belong with these numbers: the references are the largest cutoff and densest grid
that were run, not exact limits; the cutoff series was done at 6×6×6 k-points and the k series
at 60/480 Ry (the two tests are not fully independent); the pDOS on a 10³ grid with 0.01 Ry
broadening is not converged in its fine structure; the adsorption energy is an unrelaxed,
3-layer, electronic-energy example (no zero-point energy, one coverage, one site).
The first set of runs (8 December) gave the same energies for every input that did not change.
No experimental value is quoted.

`3_electronic_structure/plot_pdos.py` plots the projected DOS alone (any prefix, any number of atoms;
`--per-atom`, `--emin`, `--emax`) and checks that the DOS integrates to the number of electrons.
