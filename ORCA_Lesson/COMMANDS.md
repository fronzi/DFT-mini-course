---
title: "Hands-on molecular DFT with ORCA — live command sheet"
---

Copy and paste the grey blocks into the terminal, from top to bottom.
Copy from `COMMANDS.md` (VS Code preview) when you can: in the PDF, long commands are wrapped on two lines (marked ↪) and must be joined.
All commands start from the folder `ORCA_Lesson`. Tested with ORCA 6.1.1 on one core (Apple Silicon laptop).
The values under **Check** come from the instructor's runs stored in `reference/`. Your last digits can differ slightly.

| Part | Content | Folder | Run time |
|---|---|---|---|
| 0 | Setup | | 1 min |
| 1 | Convergence tests: basis, grid, SCF threshold | `1_convergence/` | 45 s |
| 2 | SCF energy, forces, geometry optimization | `2_scf_geometry/` | 25 s |
| 3 | Vibrations: vDOS, IR, Raman | `3_vibrations/` | 40 s + 2 min + 4 min + 1 min |
| 4 | Levels, pDOS, density, HOMO, LUMO | `4_electronic_structure/` | 30 s |
| 5 | Excited states: TDDFT, UV/Vis spectrum | `5_tddft/` | 25 s |
| 6 | More ORCA: solvent, open shell, bond scan | `6_more_orca/` | 1 min |
| 7 | Reaction path and barrier: NEB | `7_neb/` | 16 s + 9 min |

Tip: two runs are long. Start both at the beginning of the lesson, each in its own terminal: benzene (block 3.5) and the NEB (blocks 7.1 and 7.2).

Companion documents: `OUTPUT_GUIDE.pdf` (what every block of the output means) and the notebook `ORCA_Lesson.ipynb` (same steps, plots inline).

# 0. Setup

```bash
cd ~/projects/DFT-mini-course/ORCA_Lesson
```

```bash
which orca
```

```bash
python3 -c "import numpy, matplotlib, ase; print('python OK')"
```

If `which orca` prints nothing, tell the scripts where ORCA is (edit the path):

```bash
export ORCA_BIN=$HOME/Applications/ORCA/orca
```

Two rules for the whole lesson:

- One calculation = one folder. ORCA writes many files next to the input.
- The helper `scripts/run.sh` only does `cd <folder>` and `orca name.inp > name.out`. It skips jobs that are already finished. Use `--force` to rerun (old files are moved to `old_<date>/`, never deleted).

If a run fails in class, add `reference/` in front of the path in any analysis command.

# 1. Convergence tests

**Question:** which basis set, grid and SCF threshold do I need for the quantity I want?

ORCA uses atom-centred Gaussian basis functions. There is no plane-wave cutoff. The knobs are:

| ORCA keyword | Controls | Plane-wave analogue |
|---|---|---|
| `def2-SVP`, `def2-TZVP`, `def2-QZVP` | flexibility of the orbitals | wavefunction cutoff |
| `DEFGRID1`, `2`, `3` | numerical integration grid (XC and COSX) | density cutoff / FFT grid |
| `LooseSCF` … `VeryTightSCF` | SCF stopping threshold | `conv_thr` |

System: H₂O at fixed geometry, PBE0. One knob changes per series.

## 1.1 Look at one input

```bash
cat 1_convergence/basis/2_def2-TZVP/bent.inp
```

| Piece | Meaning |
|---|---|
| `!` line | method and job keywords |
| `PBE0` | hybrid functional (25 % exact exchange) |
| `def2-TZVP` | orbital basis set |
| `RIJCOSX def2/J` | fast approximations for Coulomb (RI-J, needs the auxiliary basis `def2/J`) and exchange (COSX) |
| `DEFGRID3` | integration grid |
| `VeryTightSCF` | SCF threshold preset |
| `SP` | single point: energy at fixed geometry |
| `NoAutoStart` | do not read orbitals from an old `.gbw` file |
| `%maxcore 1000` | memory per core, MB |
| `* xyz 0 1` | Cartesian coordinates in Å, charge 0, spin multiplicity 2S+1 = 1 |

## 1.2 Run one job by hand

```bash
cd 1_convergence/basis/2_def2-TZVP
```

```bash
orca bent.inp > bent.out
```

```bash
tail -n 3 bent.out
```

```bash
grep -n "Number of basis functions\|SCF CONVERGED AFTER\|FINAL SINGLE POINT ENERGY" bent.out
```

```bash
cd ../../..
```

**Check:** `ORCA TERMINATED NORMALLY`; 43 basis functions; `FINAL SINGLE POINT ENERGY  -76.377454175` Eh.

## 1.3 Run all the series (13 jobs, about 45 s)

```bash
bash scripts/run.sh 1_convergence/*/*/*.inp
```

## 1.4 Collect and plot

```bash
python3 scripts/convergence.py
```

```bash
open 1_convergence/convergence.png
```

**Check** (reference = last row of each series):

| Basis | N basis | E (Eh) | ΔE (meV) | E(linear) − E(bent) (eV) | Δ (meV) |
|---|---:|---:|---:|---:|---:|
| def2-SVP | 24 | −76.276360920 | +2998.4 | 1.3622 | +24.5 |
| def2-TZVP | 43 | −76.377454175 | +247.5 | 1.3259 | −11.7 |
| def2-QZVP | 117 | −76.386550403 | 0 | 1.3376 | 0 |

| Grid / SCF | ΔE (meV) |
|---|---:|
| DEFGRID1 | −0.80 |
| DEFGRID2 | −0.06 |
| LooseSCF | +2.87 |
| NormalSCF | −0.48 |
| TightSCF | +0.000003 |

**Say:**

- The total energy moves by 3 eV with the basis. The energy difference moves by 0.02 eV. Converge the quantity you report, not the total energy.
- The basis is the main error. Grid and SCF threshold are below 1 meV already at `DEFGRID2` and `NormalSCF`.
- The largest basis is a reference, not the exact limit. Three points show a trend; they do not prove convergence.
- The HOMO–LUMO gap changes by 0.2 eV from TZVP to QZVP. The LUMO of water has positive energy: it is an unbound state and it keeps changing when the basis grows.
- Choice for the lesson: `def2-TZVP DEFGRID3 TightSCF`.

# 2. SCF energy, forces and geometry optimization

## 2.1 Single point with forces (4 s)

Distorted water: O–H = 0.990 and 1.032 Å. `EnGrad` = energy + gradient.

```bash
cat 2_scf_geometry/a_single_point/water_sp.inp
```

```bash
bash scripts/run.sh 2_scf_geometry/a_single_point/water_sp.inp
```

## 2.2 Read the SCF energy in the output

```bash
grep -n -A 22 "Iteration    Energy (Eh)" 2_scf_geometry/a_single_point/water_sp.out | head -n 26
```

```bash
grep -n "SCF CONVERGED AFTER\|FINAL SINGLE POINT ENERGY" 2_scf_geometry/a_single_point/water_sp.out
```

**Check:** 9 cycles; `FINAL SINGLE POINT ENERGY  -76.372161133` Eh.

## 2.3 Read the electronic levels

```bash
grep -n -A 12 "^ORBITAL ENERGIES" 2_scf_geometry/a_single_point/water_sp.out
```

Columns: orbital number (from 0), occupation, energy in Eh, energy in eV.
**Check:** 5 occupied orbitals; HOMO = orbital 4, −8.7700 eV; LUMO = orbital 5, +0.5804 eV.

## 2.4 Read the forces

```bash
grep -n -A 6 "^CARTESIAN GRADIENT" 2_scf_geometry/a_single_point/water_sp.out
```

ORCA prints the gradient ∂E/∂R in Eh/bohr. Force = −gradient. 1 Eh/bohr = 51.422 eV/Å.
The same numbers are in the file `water_sp.engrad`.

```bash
python3 scripts/energy_forces.py 2_scf_geometry/a_single_point/water_sp.out
```

```bash
open 2_scf_geometry/a_single_point/water_sp_scf.png
```

**Check:** largest force component 2.848 eV/Å (on H2, the stretched bond); sum of forces = 0.

## 2.5 Geometry optimization (20 s)

```bash
bash scripts/run.sh 2_scf_geometry/b_optimization/water_opt.inp
```

```bash
grep -n "THE OPTIMIZATION HAS CONVERGED" 2_scf_geometry/b_optimization/water_opt.out
```

```bash
grep -A 7 "Geometry convergence" 2_scf_geometry/b_optimization/water_opt.out | tail -n 8
```

```bash
python3 scripts/optimization.py 2_scf_geometry/b_optimization/water_opt.out
```

```bash
open 2_scf_geometry/b_optimization/water_opt_opt.png
```

**Check:** 6 cycles; energy goes down by 144.7 meV; final O–H = 0.9595 Å (both), H–O–H = 105.07°.

## 2.6 Look at the structure

Final geometry and trajectory are plain XYZ files (Å):

```bash
cat 2_scf_geometry/b_optimization/water_opt.xyz
```

```bash
open -a Avogadro2 2_scf_geometry/b_optimization/water_opt_trj.xyz
```

or, with ASE:

```bash
ase gui 2_scf_geometry/b_optimization/water_opt_trj.xyz
```

**Exercise:** measure the two O–H distances and the angle in the first and in the last frame.

# 3. Vibrations: vDOS, IR and Raman

`Freq` = harmonic frequencies at the optimized geometry. `%elprop Polar 1 end` adds the Raman activities.
Optimization and frequencies must use the same method, basis and grid, so they are in one input.

## 3.1 Water (40 s)

```bash
cat 3_vibrations/a_water/water_freq.inp
```

```bash
bash scripts/run.sh 3_vibrations/a_water/water_freq.inp
```

```bash
grep -A 13 "^VIBRATIONAL FREQUENCIES" 3_vibrations/a_water/water_freq.out
```

```bash
grep -A 8 "^IR SPECTRUM" 3_vibrations/a_water/water_freq.out
```

```bash
grep -A 7 "^RAMAN SPECTRUM" 3_vibrations/a_water/water_freq.out
```

**Check:**

| Mode | cm⁻¹ | IR (km/mol) | Raman activity (Å⁴/amu) |
|---|---:|---:|---:|
| 6 bend | 1622.89 | 81.92 | 4.74 |
| 7 symmetric stretch | 3850.65 | 6.20 | 75.95 |
| 8 antisymmetric stretch | 3957.91 | 49.57 | 33.98 |

Modes 0–5 are zero: 3 translations + 3 rotations. No negative frequency: the geometry is a minimum.

## 3.2 Plot vDOS, IR and Raman

```bash
python3 scripts/spectra.py 3_vibrations/a_water/water_freq.out
```

```bash
open 3_vibrations/a_water/water_freq_spectra.png
```

- vDOS: each mode counts 1. No selection rule.
- IR and Raman: each mode is weighted by its intensity.
- The peak width (`--fwhm`, default 20 cm⁻¹) is a plotting choice.

## 3.3 Animate a mode

```bash
cd 3_vibrations/a_water
```

```bash
orca_pltvib water_freq.hess 6
```

```bash
open -a Avogadro2 water_freq.hess.v006.xyz
```

```bash
cd ../..
```

## 3.4 CO₂: IR against Raman (2 min)

Prediction first: CO₂ has a centre of symmetry. Which modes are IR active? Which are Raman active?

```bash
bash scripts/run.sh 3_vibrations/b_co2/co2_freq.inp
```

```bash
python3 scripts/spectra.py 3_vibrations/b_co2/co2_freq.out
```

```bash
open 3_vibrations/b_co2/co2_freq_spectra.png
```

**Check:**

| Mode | cm⁻¹ | IR (km/mol) | Raman activity (Å⁴/amu) |
|---|---:|---:|---:|
| 5, 6 bend (degenerate) | 687.19 | 32.67 | 0.00 |
| 7 symmetric stretch | 1393.97 | 0.00 | 17.12 |
| 8 antisymmetric stretch | 2453.44 | 660.58 | 0.00 |

No mode is active in both: mutual exclusion. The vDOS shows all four.

## 3.5 Benzene: 30 modes (about 4 min, def2-SVP, DEFGRID2)

Start it early, in a second terminal:

```bash
bash scripts/run.sh 3_vibrations/c_benzene/benzene_freq.inp
```

```bash
python3 scripts/spectra.py 3_vibrations/c_benzene/benzene_freq.out --fwhm 15
```

```bash
open 3_vibrations/c_benzene/benzene_freq_spectra.png
```

If the run is not finished, use the stored output:

```bash
python3 scripts/spectra.py reference/3_vibrations/c_benzene/benzene_freq.out --fwhm 15
```

**Say:** the vDOS has many peaks that are in neither spectrum (silent modes). For a crystal the vDOS needs phonons over the whole Brillouin zone, not only at Γ.

## 3.6 Exercise: is the Raman spectrum converged? (1 min)

Same water job with diffuse functions: `def2-TZVPD` instead of `def2-TZVP`.
Prediction first: what changes more, the frequencies or the Raman activities?

```bash
diff 3_vibrations/a_water/water_freq.inp 3_vibrations/d_water_diffuse/water_freq_TZVPD.inp
```

```bash
bash scripts/run.sh 3_vibrations/d_water_diffuse/water_freq_TZVPD.inp
```

```bash
python3 scripts/spectra.py 3_vibrations/d_water_diffuse/water_freq_TZVPD.out
```

**Check:**

| | def2-TZVP | def2-TZVPD |
|---|---:|---:|
| frequencies (cm⁻¹) | 1622.9 / 3850.7 / 3957.9 | 1630.9 / 3849.0 / 3952.6 |
| IR (km/mol) | 81.9 / 6.2 / 49.6 | 78.8 / 5.2 / 65.3 |
| Raman activity (Å⁴/amu) | 4.74 / 75.9 / 34.0 | 0.62 / 98.5 / 25.5 |

Raman spectra of all the jobs of this folder, and the two basis sets on one plot (script inside the folder):

```bash
cd 3_vibrations
```

```bash
python plot_raman.py
```

```bash
open raman_basis_comparison.png a_water/water_freq_raman.png
```

```bash
cd ..
```

With `python plot_raman.py --laser 532` the activities become relative intensities for a 532 nm laser at 298 K. Stored outputs: `python plot_raman.py ../reference/3_vibrations`.

**Say:** frequencies move by less than 10 cm⁻¹. Raman activities change by up to a factor of 7.6. Raman depends on the polarizability, which needs diffuse functions. The Raman intensities of blocks 3.1–3.5 are **not** converged with the basis; which modes are active is fixed by symmetry and does not change. We did not test a still larger basis.

# 4. Levels, pDOS, density, HOMO and LUMO

## 4.1 Run (3 s)

The extra `%output` line prints the weight of each atom and shell in every orbital (Löwdin analysis).

```bash
cat 4_electronic_structure/a_water/water_orbitals.inp
```

```bash
bash scripts/run.sh 4_electronic_structure/a_water/water_orbitals.inp
```

```bash
grep -A 14 "LOEWDIN REDUCED ORBITAL POPULATIONS PER MO" 4_electronic_structure/a_water/water_orbitals.out
```

Read one column: orbital number, energy (Eh), occupation, then the percentage on each atom and shell.

## 4.2 Level diagram and pDOS

```bash
python3 scripts/levels_pdos.py 4_electronic_structure/a_water/water_orbitals.out
```

```bash
open 4_electronic_structure/a_water/water_orbitals_levels_pdos.png
```

**Check:** HOMO = orbital 4, 95 % O-p. LUMO = orbital 5, 78 % H-s. Kohn–Sham gap 9.75 eV.

**Say:**

- A molecule has discrete levels. The "DOS" is the same levels drawn with a Gaussian width (0.5 eV here).
- Energy zero = vacuum. Total DOS integrates to 2 electrons per orbital.
- The Kohn–Sham gap is not the optical gap and not the fundamental gap.

## 4.3 Export density, HOMO and LUMO

`orca_plot` reads the orbitals from the `.gbw` file. The script types the menu answers for you:

```bash
bash scripts/make_cubes.sh 4_electronic_structure/a_water/water_orbitals.out
```

To see the menu yourself (type `12` to exit):

```bash
orca_plot 4_electronic_structure/a_water/water_orbitals.gbw -i
```

Files written (Gaussian cube format, atomic units):

| File | Content | Unit |
|---|---|---|
| `water_orbitals_density.cube` | total electron density | electrons/bohr³ |
| `water_orbitals_HOMO.cube` | HOMO wavefunction, with sign | bohr^(−3/2) |
| `water_orbitals_LUMO.cube` | LUMO wavefunction, with sign | bohr^(−3/2) |

## 4.4 Open the cube files

Quick pictures without a viewer:

```bash
python3 scripts/plot_cube.py 4_electronic_structure/a_water/*.cube
```

```bash
open 4_electronic_structure/a_water/water_orbitals_HOMO.png
```

**Check:** density integral 9.96 electrons (10 expected; the rest is lost near the O nucleus on this grid). Orbital norm 1.000.

3D view in VESTA (menu names from VESTA 3; the steps were not clicked through when this sheet was written):

```bash
open -a VESTA 4_electronic_structure/a_water/water_orbitals_HOMO.cube
```

1. The molecule and a yellow/blue surface appear. Yellow = positive lobe, blue = negative lobe.
2. Menu **Properties → Isosurfaces…** Set the level to `0.05`. Press **OK**.
3. For the density file use level `0.05` too. Smaller level = larger surface.

3D view in Avogadro 2:

```bash
open -a Avogadro2 4_electronic_structure/a_water/water_orbitals_LUMO.cube
```

Then menu **Analysis → Create Surfaces…**, isosurface value `0.05`, **Calculate**.

## 4.5 Benzene (25 s)

```bash
bash scripts/run.sh 4_electronic_structure/b_benzene/benzene_orbitals.inp
```

```bash
python3 scripts/levels_pdos.py 4_electronic_structure/b_benzene/benzene_orbitals.out --emin -30 --emax 8
```

```bash
bash scripts/make_cubes.sh 4_electronic_structure/b_benzene/benzene_orbitals.out
```

```bash
python3 scripts/plot_cube.py 4_electronic_structure/b_benzene/*HOMO.cube 4_electronic_structure/b_benzene/*LUMO.cube --iso 0.03 --view 35 -60
```

```bash
open 4_electronic_structure/b_benzene/benzene_orbitals_levels_pdos.png 4_electronic_structure/b_benzene/benzene_orbitals_HOMO.png
```

**Check:** HOMO = orbitals 19 and 20 (degenerate pair, −7.26 eV, 96 % C-p: π). LUMO = orbitals 21 and 22 (−0.09 eV, π*). Kohn–Sham gap 7.17 eV.

# 5. Excited states: TDDFT and the UV/Vis spectrum

Ground-state DFT gives orbital energies. Light absorption needs a response calculation: TDDFT.
`%tddft` computes the lowest `NRoots` excited states at the fixed geometry (vertical excitations).

## 5.1 Run (10 s)

```bash
cat 5_tddft/a_formaldehyde_tda/formaldehyde_tddft.inp
```

```bash
bash scripts/run.sh 5_tddft/a_formaldehyde_tda/formaldehyde_tddft.inp
```

## 5.2 Read the excited states

```bash
grep -A 12 "EXCITED STATES (SINGLETS)" 5_tddft/a_formaldehyde_tda/formaldehyde_tddft.out
```

`STATE 1: E = … 3.996 eV`, then `7a -> 8a : 0.9956`: 99.6 % of state 1 is one electron moved from orbital 7 to orbital 8.

```bash
grep -A 11 "ABSORPTION SPECTRUM VIA TRANSITION ELECTRIC DIPOLE MOMENTS" 5_tddft/a_formaldehyde_tda/formaldehyde_tddft.out
```

Columns: energy (eV, cm⁻¹), wavelength (nm), oscillator strength `fosc` (intensity, no unit), transition dipole.

## 5.3 Table and spectrum

```bash
python3 scripts/uvvis.py 5_tddft/a_formaldehyde_tda/formaldehyde_tddft.out
```

```bash
open 5_tddft/a_formaldehyde_tda/formaldehyde_tddft_uvvis.png
```

**Check:**

| State | E (eV) | nm | f | Main character |
|---:|---:|---:|---:|---|
| 1 | 3.996 | 310.3 | 0.0000 | HOMO → LUMO (n → π\*) |
| 2 | 8.220 | 150.8 | 0.1093 | HOMO → LUMO+1 |
| 3 | 9.174 | 135.2 | 0.0005 | HOMO−2 → LUMO |
| 4 | 9.348 | 132.6 | 0.0366 | HOMO → LUMO+2 |
| 5 | 9.652 | 128.5 | 0.0024 | HOMO → LUMO+3, HOMO−1 → LUMO |
| 6 | 10.212 | 121.4 | 0.0000 | HOMO−3 → LUMO |

## 5.4 Look at the orbitals of state 1

```bash
bash scripts/make_cubes.sh 5_tddft/a_formaldehyde_tda/formaldehyde_tddft.out
```

```bash
python3 scripts/plot_cube.py 5_tddft/a_formaldehyde_tda/*HOMO.cube 5_tddft/a_formaldehyde_tda/*LUMO.cube --view 20 20
```

```bash
open 5_tddft/a_formaldehyde_tda/formaldehyde_tddft_HOMO.png 5_tddft/a_formaldehyde_tda/formaldehyde_tddft_LUMO.png
```

**Say:**

- HOMO = oxygen lone pair in the molecular plane (n). LUMO = π\* perpendicular to the plane.
- n → π\* has zero oscillator strength: a dark state. The spectrum starts with state 2.
- Kohn–Sham gap of this calculation: 6.50 eV. First excitation: 4.00 eV. They are different quantities.
- States above about 8 eV are diffuse (Rydberg-like). Without diffuse basis functions their energies are not reliable.

## 5.5 Exercise: full TDDFT instead of TDA (12 s)

The Tamm–Dancoff approximation (TDA) drops the de-excitation part of the response. Prediction: large or small change?

```bash
diff 5_tddft/a_formaldehyde_tda/formaldehyde_tddft.inp 5_tddft/b_formaldehyde_full_tddft/formaldehyde_full.inp
```

```bash
bash scripts/run.sh 5_tddft/b_formaldehyde_full_tddft/formaldehyde_full.inp
```

```bash
python3 scripts/uvvis.py 5_tddft/b_formaldehyde_full_tddft/formaldehyde_full.out
```

Both spectra on one plot (script inside the folder):

```bash
cd 5_tddft
```

```bash
python plot_uvvis.py
```

```bash
open uvvis_comparison.png
```

```bash
cd ..
```

**Check:** state 1 at 3.963 eV (TDA 3.996); state 2 at 8.198 eV with f = 0.1003 (TDA 8.220, f = 0.1093). Differences below 0.1 eV, except state 5 (9.421 against 9.652 eV).

# 6. More ORCA in three short runs (about 1 min)

```bash
bash scripts/run.sh 6_more_orca/*/*.inp
```

## 6.1 Implicit solvent: `CPCM(Water)`

```bash
grep "FINAL SINGLE POINT ENERGY\|Magnitude (Debye)" 4_electronic_structure/a_water/water_orbitals.out 6_more_orca/a_solvent_cpcm/water_cpcm.out
```

**Check:** dipole 2.067 D (gas) → 2.387 D (CPCM); energy −76.377474 → −76.388178 Eh (−0.291 eV), same geometry.

## 6.2 Open shell: NO radical, `UKS`

```bash
grep "Expectation value of <S\*\*2>\|Ideal value" 6_more_orca/b_open_shell_NO/no_doublet.out
```

**Check:** <S²> = 0.7536 (ideal 0.75). The output has separate `SPIN UP ORBITALS` and `SPIN DOWN ORBITALS` tables.

## 6.3 Bond scan: HCl

```bash
cat 6_more_orca/c_bond_scan_HCl/hcl_scan.relaxscanact.dat
```

Columns: H–Cl distance (Å), energy (Eh). **Check:** lowest sampled point at 1.28 Å (step 0.05 Å).

# 7. Reaction path and barrier: NEB

**Question:** how high is the barrier between two minima, and what is the structure on top of it?
Reaction: HCN → HNC. A nudged elastic band (NEB) is a chain of structures ("images") between reactant and product,
relaxed until it follows the minimum energy path. `NEB-TS` then refines the highest image to the transition state.
Basis def2-SVP: a NEB needs hundreds of gradients.

## 7.1 The two minima (8 s each)

```bash
bash scripts/run.sh 7_neb/a_reactant_HCN/hcn_opt.inp 7_neb/b_product_HNC/hnc_opt.inp
```

```bash
grep "FINAL SINGLE POINT ENERGY" 7_neb/a_reactant_HCN/hcn_opt.out 7_neb/b_product_HNC/hnc_opt.out | tail -n 3
```

**Check:** HCN −93.236892738 Eh (last value of the first file); HNC −93.215479767 Eh. Both linear. Same atom order (H, C, N) in the two files.

## 7.2 The NEB (about 9 min: start it early, in a second terminal)

```bash
cat 7_neb/c_neb_ts/hcn_hnc_neb.inp
```

| Piece | Meaning |
|---|---|
| `NEB-TS` | NEB with climbing image, then transition-state optimization |
| `Freq` | frequencies at the transition state |
| `* xyzfile 0 1 …hcn_opt.xyz` | first image = optimized reactant |
| `NEB_END_XYZFILE` | last image = optimized product |
| `NImages 5` | images between the two ends |

```bash
bash scripts/run.sh 7_neb/c_neb_ts/hcn_hnc_neb.inp
```

While it runs, follow the band (HEI = highest energy image; forces must go down):

```bash
grep "LBFGS  " 7_neb/c_neb_ts/hcn_hnc_neb.out
```

## 7.3 Read the result

```bash
grep -A 12 "PATH SUMMARY FOR NEB-TS" 7_neb/c_neb_ts/hcn_hnc_neb.out
```

```bash
grep "THE NEB OPTIMIZATION HAS CONVERGED\|THE TS OPTIMIZATION HAS CONVERGED\|imaginary mode" 7_neb/c_neb_ts/hcn_hnc_neb.out
```

Columns: image, energy (Eh), energy above the reactant (kcal/mol), remaining forces. `CI` = climbing image, `TS` = optimized transition state.

## 7.4 Energy profile and structures

```bash
python3 scripts/neb.py 7_neb/c_neb_ts/hcn_hnc_neb.out
```

```bash
open 7_neb/c_neb_ts/hcn_hnc_neb_neb.png
```

If the run is not finished:

```bash
python3 scripts/neb.py reference/7_neb/c_neb_ts/hcn_hnc_neb.out
```

**Check:**

| Quantity | Value |
|---|---:|
| forward barrier HCN → TS | 2.0515 eV (47.31 kcal/mol) |
| reverse barrier HNC → TS | 1.4687 eV |
| reaction energy E(HNC) − E(HCN) | +0.5827 eV |
| imaginary frequency at the TS | 1129.5i cm⁻¹ (one only) |
| TS geometry | H–C 1.184 Å, H–N 1.411 Å, C–N 1.186 Å, angle H–C–N 73.1° |
| NEB iterations | 23, then 3 TS-optimization steps |

## 7.5 Look at the path and at the imaginary mode

```bash
open -a Avogadro2 7_neb/c_neb_ts/hcn_hnc_neb_MEP_trj.xyz
```

```bash
cd 7_neb/c_neb_ts
```

```bash
orca_pltvib hcn_hnc_neb.hess 6
```

```bash
open -a Avogadro2 hcn_hnc_neb.hess.v006.xyz
```

```bash
cd ../..
```

**Say:**

- The first guess (interpolated geometries, grey curve) has a barrier above 3 eV. Relaxing the band lowers it to 2.05 eV: a barrier from a guessed path is only an upper bound.
- A transition state is a maximum along **one** direction and a minimum along all the others: exactly one imaginary frequency. The mode is the hydrogen moving from C to N.
- At the top the hydrogen sits on the side of the C–N bond, closer to carbon (1.18 Å) than to nitrogen (1.41 Å).
- These are electronic energies with def2-SVP: no zero-point energy, no temperature, small basis. A second NEB with 8 images gave the same barrier (47.31 kcal/mol).

# Extra: pictures of the basis sets

Radial functions of def2-SVP, def2-TZVP and def2-QZVP, drawn from the exponents that ORCA prints with `! PrintBasis`:

```bash
python3 scripts/plot_basis.py
```

```bash
open figures/basis_O_radial.png figures/basis_O_contraction.png
```

To see the exponents and coefficients themselves:

```bash
grep -A 45 "BASIS SET IN INPUT FORMAT" reference/extra_basis_notes/print_basis/water_printbasis.out
```

# Checklist before you trust a number

1. `ORCA TERMINATED NORMALLY` is the last line.
2. `SCF CONVERGED AFTER … CYCLES` is present.
3. Optimization: `THE OPTIMIZATION HAS CONVERGED`.
4. Minimum: no negative (imaginary) frequency.
5. The reported quantity is converged with basis, grid and SCF threshold.
6. Every number has a unit: Eh, eV, Å, cm⁻¹.

```bash
grep -L "ORCA TERMINATED NORMALLY" */*/*.out */*/*/*.out
```

This lists the outputs that did **not** finish. No output = all fine.
