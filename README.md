# DFT mini-course

Short course on density functional theory, built around a Kohn–Sham DFT
implementation written from scratch in Python (NumPy and SciPy only) so that
every step of the calculation is visible in the code.

## Lesson 1 — Kohn–Sham DFT from scratch

| File | Content |
|---|---|
| `lesson1/lesson1_slides.pdf` | Lecture slides: Hohenberg–Kohn theorems, the Kohn–Sham construction, exchange–correlation, the self-consistent field cycle. |
| `lesson1/DFT_from_scratch_with_illustrations.ipynb` | Worked implementation: Slater-type orbital basis, numerical grid integration, LDA exchange–correlation, canonical orthogonalisation and an explicit SCF loop, with a figure for each stage (`lesson1/pics/`). |
| `lesson1/lesson1_addendum/lesson1_KS_DFT.pdf` | Derivation notes for the Kohn–Sham equations. |
| `lesson1/lesson1_addendum/KS_equations_exaples.pdf` | Worked examples. |

The stand-alone version of the notebook, with a longer narrative, is in
[fronzi/DFT-from-scratch-tutorial](https://github.com/fronzi/DFT-from-scratch-tutorial).

## Hands-on lessons with ORCA and Quantum ESPRESSO

Two practical lessons with ready-to-run inputs, plot scripts, slides and stored outputs.

| Folder | Content | Start with |
|---|---|---|
| [`ORCA_Lesson/`](ORCA_Lesson/) | Molecular DFT with ORCA 6.1: convergence tests, SCF energy and forces, geometry optimization, vibrations (vDOS, IR, Raman), orbitals and pDOS, TDDFT (UV/Vis), NEB. | `ORCA_Lesson/README.md`, `ORCA_Lesson/COMMANDS.md` |
| [`QE_Lesson/`](QE_Lesson/) | Periodic DFT with Quantum ESPRESSO 7.1: cutoff and k-point convergence, bands and projected DOS of silicon, adsorption energy of H on Al(111). | `QE_Lesson/README.md` |

Each lesson folder keeps the outputs of the instructor's runs (`reference/`), so every table
and figure can be reproduced without running the calculations. ORCA and Quantum ESPRESSO are
not included: install them separately. Python needs `numpy`, `matplotlib` and `ase`
(`ORCA_Lesson/environment.yml`).

Not in the repository, because they are large and can be regenerated: ORCA cube files
(`bash scripts/make_cubes.sh <output>`) and Quantum ESPRESSO scratch folders `tmp/` (rerun
the corresponding step). In the stored ORCA outputs the host name and the home directory of
the machine were replaced by `workstation.local` and `/Users/user`; nothing else was edited.

## Running the notebook

```bash
pip install numpy scipy matplotlib jupyter
jupyter notebook lesson1/DFT_from_scratch_with_illustrations.ipynb
```

## Status

Lesson 1 and the two hands-on lessons (ORCA, Quantum ESPRESSO) are complete; further lessons will be added as they are taught.

## Author

Marco Fronzi, School of Physics, The University of Sydney — marco.fronzi@sydney.edu.au
