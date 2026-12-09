---
title: "What is inside an ORCA output"
---

An ORCA output is long, but it always has the same order. This guide walks through one real file from top to bottom:
`reference/2_scf_geometry/a_single_point/water_sp.out` (1051 lines, ORCA 6.1.1). Line numbers refer to that file.
Then it lists the extra blocks of optimization, frequency, TDDFT and NEB jobs.

To find a block, search for its title:

```bash
grep -n "ORBITAL ENERGIES" reference/2_scf_geometry/a_single_point/water_sp.out
```

```bash
less +/"ORBITAL ENERGIES" reference/2_scf_geometry/a_single_point/water_sp.out
```

# 1. Map of a single-point output

| Line | Search for | What it is |
|---:|---|---|
| 1 | `O   R   C   A` | Banner. `Program Version` = version to cite. |
| 190 | `WARNINGS` | ORCA tells you what it changed or assumed. Read it. |
| 197 | `INPUT FILE` | Your input, copied with line numbers. Proof of what was run. |
| 219 | `CARTESIAN COORDINATES (ANGSTROEM)` | Geometry used, in Å. A second table is in bohr. |
| 248 | `BASIS SET INFORMATION` | Primitives and contracted functions per element. |
| 259 | `AUXILIARY/J BASIS SET INFORMATION` | The `def2/J` fitting basis for RI. |
| 295 | `SHARK INTEGRAL PACKAGE` | Integral setup. Contains `Number of basis functions`. |
| 360 | `DFT GRID GENERATION` | Integration grid for the XC energy; `Total number of grid points`. |
| 380 | `COSX GRID GENERATION` | Three grids for the exact-exchange part (hybrids only). |
| 451 | `SCF SETTINGS` | Functional, charge, multiplicity, number of electrons, thresholds. |
| 573 | `ORCA LEAN-SCF` | The SCF iterations. |
| 599 | `SCF CONVERGED AFTER` | Success box. Must be there. |
| 611 | `TOTAL SCF ENERGY` | Energy and its components. |
| 636 | `SCF CONVERGENCE` | Final changes against the tolerances. |
| 648 | `ORBITAL ENERGIES` | Kohn–Sham levels and occupations. |
| 671 | `MULLIKEN POPULATION ANALYSIS` | Atomic charges, method 1. |
| 715 | `LOEWDIN POPULATION ANALYSIS` | Atomic charges, method 2. |
| 758 | `MAYER POPULATION ANALYSIS` | Bond orders. |
| 809 | `FINAL SINGLE POINT ENERGY` | The number to quote. |
| 813 | `ORCA SCF GRADIENT CALCULATION` | Only with `EnGrad`, `Opt`, `Freq`: forces. |
| 855 | `ORCA PROPERTY CALCULATIONS` | Dipole moment and other properties. |
| 948 | `SUGGESTED CITATIONS FOR THIS RUN` | Papers to cite for the methods you used. |
| end | `ORCA TERMINATED NORMALLY`, `TOTAL RUN TIME` | Must be the last lines. |

# 2. The blocks one by one

## 2.1 Input echo and geometry

```text
CARTESIAN COORDINATES (ANGSTROEM)
```

- Check that the geometry is the one you meant: number of atoms, units, order.
- Atoms are numbered from 0. This numbering is used everywhere (bonds, scans, charges).

## 2.2 Basis set

```text
 Group   1 Type O   : 11s6p2d1f contracted to 5s3p2d1f pattern {62111/411/11/1}
 Group   2 Type H   : 5s1p contracted to 3s1p pattern {311/1}
Number of basis functions                   ...     43
```

- `11s6p2d1f` = primitive Gaussians; `5s3p2d1f` = contracted functions actually used.
- `Number of basis functions` = size of all matrices. Cost grows quickly with it.
- A wrong basis keyword shows up here.

## 2.3 Grids

```text
DFT GRID GENERATION
Total number of grid points                  ...    32861
```

- Controlled by `DEFGRID1/2/3`. More points = more accurate XC integration.
- `N(Total)` in the energy block (see 2.6) tests the grid: it must equal the number of electrons.

## 2.4 SCF settings

```text
 Hartree-Fock type      HFTyp           .... RHF
 Total Charge           Charge          ....    0
 Multiplicity           Mult            ....    1
 Number of Electrons    NEL             ....   10
 Nuclear Repulsion      ENuc            ....      8.7069365800 Eh
   Fraction HF Exchange ScalHFX         ....  0.250000
 Energy Change          TolE            ....  1.000e-08 Eh
```

- `RHF` = closed shell (restricted). `UHF` = separate spin-up and spin-down orbitals (`UKS` jobs).
- Check charge, multiplicity and number of electrons. A wrong charge is the most common input error.
- `ScalHFX 0.25` = 25 % exact exchange: this is PBE0.
- `TolE` = SCF energy threshold set by `TightSCF`.

## 2.5 SCF iterations

```text
Iteration    Energy (Eh)           Delta-E    RMSDP     MaxDP     DIISErr   Damp  Time(sec)
    1    -76.2812699055770338     0.00e+00  5.12e-03  5.46e-02  3.22e-01  0.700   0.2
    2    -76.3267664579926759    -4.55e-02  3.07e-03  3.19e-02  1.31e-01  0.700   0.1
...
               *           SCF CONVERGED AFTER   9 CYCLES          *
```

| Column | Meaning |
|---|---|
| `Energy (Eh)` | total energy at this iteration, hartree |
| `Delta-E` | change from the previous iteration; must go to zero |
| `RMSDP`, `MaxDP` | RMS and largest change of the density matrix |
| `DIISErr` / `MaxGrad` | how far the orbitals are from self-consistency |

- The table has two parts: `D-I-I-S` first, then `S-O-S-C-F` (a second-order method) near convergence.
- No `SCF CONVERGED` box = do not use any number from this job.

## 2.6 Total energy

```text
Total Energy       :        -76.37216113265561 Eh           -2078.19216 eV
Nuclear Repulsion  :          8.70693658002554 Eh             236.92779 eV
Electronic Energy  :        -85.07911399444654 Eh           -2315.12039 eV
Virial Ratio       :          2.00563820897823
N(Total)           :       10.000001140103 electrons
E(XC)              :       -6.989247020582 Eh
```

- `Total Energy` = electronic energy + nuclear repulsion. Unit: hartree (Eh). 1 Eh = 27.2114 eV = 627.5 kcal/mol.
- Absolute energies have no meaning alone. Only differences between calculations with the **same** settings do.
- `Virial Ratio` = −V/T. It is exactly 2 only at a stationary geometry with a complete basis. Here the molecule is distorted.
- `N(Total)` = density integrated on the grid. It should be 10.000 for water. A deviation above 10⁻³ means the grid is too coarse.

## 2.7 Orbital energies

```text
  NO   OCC          E(Eh)            E(eV)
   3   2.0000      -0.395345       -10.7579
   4   2.0000      -0.322292        -8.7700      <- HOMO
   5   0.0000       0.021331         0.5804      <- LUMO
```

- `NO` = orbital number from 0. `OCC` = occupation (2 = doubly occupied).
- HOMO = last row with `OCC` > 0. LUMO = the next one.
- Only the first 10 empty orbitals are printed here.
- These are Kohn–Sham eigenvalues. LUMO − HOMO is the Kohn–Sham gap, not an excitation energy.
- An empty orbital with positive energy is not a bound state. Its energy depends on the basis.

## 2.8 Population analysis

```text
MULLIKEN ATOMIC CHARGES          LOEWDIN ATOMIC CHARGES
   0 O :   -0.660068                0 O :   -0.363429
   1 H :    0.329377                1 H :    0.169141
   2 H :    0.330691                2 H :    0.194288

  Mayer bond orders larger than 0.100000
B(  0-O ,  1-H ) :   0.8994 B(  0-O ,  2-H ) :   0.8960
```

- Atomic charges are **not** observables. Mulliken and Löwdin split the same density in two ways and give different numbers (−0.66 against −0.36 on O).
- Use them for trends with the same method and basis, never as absolute values.
- Mayer bond order: about 1 for a single bond.
- `LOEWDIN REDUCED ORBITAL POPULATIONS PER MO` (only with the `%output` line of part 4) gives the atom and shell weights of every orbital: this is the data of the pDOS.

## 2.9 Gradient (forces)

```text
CARTESIAN GRADIENT
   1   O   :   -0.007243994   -0.050598378   -0.000000002
   2   H   :    0.028249079   -0.004781686    0.000000008
   3   H   :   -0.021005085    0.055380064   -0.000000006
```

- Unit: Eh/bohr. It is the **gradient** ∂E/∂R. Force = −gradient. 1 Eh/bohr = 51.42 eV/Å.
- Rows = atoms, columns = x, y, z.
- The three rows sum to zero (no net force on the molecule).

## 2.10 Dipole moment

```text
Total Dipole Moment    :      0.480191256       0.658844576       0.000000000
Magnitude (a.u.)       :      0.815266716
Magnitude (Debye)      :      2.072243308
```

- Components along x, y, z in atomic units, then the length in atomic units and in Debye.
- The dipole of a charged molecule depends on the origin.

## 2.11 Final energy and end of the file

```text
FINAL SINGLE POINT ENERGY       -76.372161132656
...
                             ****ORCA TERMINATED NORMALLY****
TOTAL RUN TIME: 0 days 0 hours 0 minutes 3 seconds 542 msec
```

- `FINAL SINGLE POINT ENERGY` = the energy to report (it includes every correction requested, such as dispersion or solvent).
- No `ORCA TERMINATED NORMALLY` = the job crashed or was killed. Look at the last 20 lines for the reason.

# 3. Extra blocks in a geometry optimization

File: `reference/2_scf_geometry/b_optimization/water_opt.out`

| Search for | What it is |
|---|---|
| `GEOMETRY OPTIMIZATION CYCLE   n` | start of cycle n. Each cycle has a full SCF and a gradient. |
| `Geometry convergence` | table with 5 tests and YES/NO. |
| `THE OPTIMIZATION HAS CONVERGED` | must be there. ORCA can end normally without it. |
| `FINAL ENERGY EVALUATION AT THE STATIONARY POINT` | last SCF, at the optimized geometry. |
| `FINAL SINGLE POINT ENERGY` | printed once per cycle. Use the **last** one. |

```text
          ----------------------|Geometry convergence|-------------------------
          Item                value                   Tolerance       Converged
          Energy change      -0.0052967114            0.0000010000      NO
          RMS gradient        0.0027859939            0.0000300000      NO
          MAX gradient        0.0045052250            0.0001000000      NO
          RMS step            0.0064504563            0.0006000000      NO
          MAX step            0.0102122528            0.0010000000      NO
```

- Units: Eh, Eh/bohr, bohr. Tolerances are set by `Opt`, `TightOpt`, `VeryTightOpt`.
- This is cycle 2 of 6: nothing is converged yet. In the last cycle the gradient and step tests say YES.
- ORCA can accept convergence when the gradient and step are far below tolerance even if the energy test alone still says NO (this happens in this file).

# 4. Extra blocks in a frequency job

File: `reference/3_vibrations/a_water/water_freq.out`

| Search for | What it is |
|---|---|
| `VIBRATIONAL FREQUENCIES` | 3N values in cm⁻¹. The first 6 (5 for linear molecules) are zero. |
| `NORMAL MODES` | displacement of every atom in every mode (columns = modes). |
| `IR SPECTRUM` | frequency, `Int` in km/mol, transition dipole components. |
| `RAMAN SPECTRUM` | frequency, activity in Å⁴/amu, depolarization ratio (needs `Polar 1`). |
| `THERMOCHEMISTRY AT 298.15K` | zero-point energy, enthalpy, entropy, Gibbs energy. |

```text
     5:       0.00 cm**-1
     6:    1622.89 cm**-1
     7:    3850.65 cm**-1
     8:    3957.91 cm**-1
```

- A **negative** frequency is an imaginary frequency: the geometry is not a minimum (saddle point), or the optimization was too loose.
- Frequencies are harmonic. Measured fundamentals are lower because real bonds are anharmonic.
- Raman *activity* is not yet a measured intensity: that also depends on laser wavelength and temperature.
- `Zero point energy` and `Final Gibbs free energy` are valid only at a minimum and for an ideal gas.

# 5. Extra blocks in a TDDFT job

File: `reference/5_tddft/a_formaldehyde_tda/formaldehyde_tddft.out`

| Search for | What it is |
|---|---|
| `TD-DFT/TDA EXCITED STATES (SINGLETS)` | one entry per excited state. |
| `ABSORPTION SPECTRUM VIA TRANSITION ELECTRIC DIPOLE MOMENTS` | energies and intensities: the UV/Vis spectrum. |
| `CD SPECTRUM VIA TRANSITION ELECTRIC DIPOLE MOMENTS` | circular dichroism (zero for a non-chiral molecule). |

```text
STATE  1:  E=   0.146835 au      3.996 eV    32226.6 cm**-1 <S**2> =   0.000000 Mult 1
     7a ->   8a  :     0.995616 (c=  0.99780570)

STATE  2:  E=   0.302096 au      8.220 eV    66302.5 cm**-1 <S**2> =   0.000000 Mult 1
     7a ->   9a  :     0.982360 (c= -0.99114080)
     7a ->  10a  :     0.014163 (c=  0.11900874)
```

- `E` = vertical excitation energy from the ground state, in hartree, eV and cm⁻¹.
- `7a -> 8a : 0.9956` = 99.6 % of this state is one electron moved from orbital 7 (HOMO) to orbital 8 (LUMO). Weights sum to about 1.
- A state is usually a mix of several orbital transitions.

```text
     Transition      Energy     Energy  Wavelength fosc(D2)      D2        DX        DY        DZ
                      (eV)      (cm-1)    (nm)                 (au**2)    (au)      (au)      (au)
  0-1A  ->  1-1A    3.995591   32226.6   310.3   0.000000000   0.00000  -0.00000  -0.00000   0.00000
  0-1A  ->  2-1A    8.220457   66302.5   150.8   0.109309695   0.54276   0.00000   0.73672   0.00000
```

- `fosc` = oscillator strength, no unit. It is the intensity of the absorption line. `fosc` = 0: dark state.
- `DX, DY, DZ` = transition dipole: the polarization of the light that is absorbed.
- The first excitation (3.996 eV) is much lower than the Kohn–Sham gap of the same calculation (6.50 eV).

# 6. Extra blocks in a NEB job

File: `reference/7_neb/c_neb_ts/hcn_hnc_neb.out`

| Search for | What it is |
|---|---|
| `Number of images (incl. end points)` | images of the band, here 7 = 5 + reactant + product |
| `NEB OPTIMIZATION` | start of the band relaxation |
| `LBFGS` lines | one line per NEB iteration |
| `converted to a climbing image` | from here the highest image climbs to the top of the barrier |
| `THE NEB OPTIMIZATION HAS CONVERGED` | must be there |
| `PATH SUMMARY` | energy of every image on the converged path |
| `TS OPTIMIZATION` | (`NEB-TS` only) the highest image is refined to a saddle point |
| `THE TS OPTIMIZATION HAS CONVERGED` | must be there |
| `PATH SUMMARY FOR NEB-TS` | final table, with the optimized transition state |
| `VIBRATIONAL FREQUENCIES` | (with `Freq`) at the transition state: one line marked `***imaginary mode***` |

```text
Optim.  Iteration  HEI  E(HEI)-E(0)  max(|Fp|)   RMS(Fp)    dS
   LBFGS     0      3    0.119059    0.137166   0.047450  4.1563
   LBFGS     1      3    0.110543    0.087484   0.033615  4.2315
...
   LBFGS    22      3    0.075391    0.002084   0.000724  4.2521    0.001371    0.000830
```

- `HEI` = highest energy image. `E(HEI)-E(0)` = its energy above the reactant, in Eh: the current barrier estimate.
- `max(|Fp|)`, `RMS(Fp)` = force perpendicular to the path, Eh/bohr. It must go to zero: then the band lies on the minimum energy path.
- `dS` = length of the path, bohr. The two extra columns after the climbing image is switched on are the forces on that image.
- The barrier estimate falls from 0.119 Eh (first guess) to 0.075 Eh (converged).

```text
Image     E(Eh)   dE(kcal/mol)  max(|Fp|)  RMS(Fp)
  0     -93.23689     0.00       0.00000   0.00000
  1     -93.19763    24.64       0.00200   0.00090
  2     -93.17111    41.28       0.00208   0.00132
  3     -93.16150    47.31       0.00138   0.00083 <= CI
 TS     -93.16150    47.31       0.00018   0.00008 <= TS
  4     -93.17389    39.53       0.00045   0.00024
  5     -93.19279    27.68       0.00156   0.00073
  6     -93.21548    13.44       0.00001   0.00001
```

- Image 0 = reactant, last image = product. `dE` in kcal/mol (1 eV = 23.06 kcal/mol).
- `CI` = climbing image; `TS` = transition state after the extra optimization. Here they have the same energy.
- Check the frequencies: a transition state has exactly one imaginary mode (here −1129.54 cm⁻¹).

Files of a NEB job: `name_MEP_trj.xyz` (images of the converged path), `name.final.interp` (energy profile),
`name.interp` (profile at every iteration), `name_NEB-CI_converged.xyz` and `name_NEB-TS_converged.xyz`
(structure at the top), `name_initial_path_trj.xyz` (first guess), `name_im*.gbw` (orbitals of each image).

# 7. The other files

| File | Content | Used for |
|---|---|---|
| `name.out` | everything above (only if you redirect with `>`) | reading results |
| `name.gbw` | orbitals, basis, geometry (binary) | restart, `orca_plot` (cubes) |
| `name.xyz` | final geometry, Å | next calculation, viewers |
| `name_trj.xyz` | all optimization steps | viewing the optimization |
| `name.engrad` | energy and gradient, plain text | forces for other programs |
| `name.opt` | optimizer state | restarting an optimization |
| `name.hess` | Hessian, frequencies, normal modes, IR and Raman data | `orca_pltvib`, restart of `Freq` |
| `name.property.txt` | results in a regular, machine-readable layout | scripts |
| `name.densities` | density matrices (binary) | `orca_plot` |
| `name.bibtex` | references for this run | writing the paper |
| `name.cis` | TDDFT amplitudes | transition densities |
| `name.relaxscanact.dat` | scan coordinate and energy | plotting a scan |
| `*.tmp` | scratch files | present only if the job crashed: delete before rerunning |

# 8. When something is wrong

| Symptom | Where to look | Usual cause |
|---|---|---|
| No `ORCA TERMINATED NORMALLY` | last 20 lines | input error, memory, job killed |
| No `SCF CONVERGED AFTER` box | SCF table | wrong charge or multiplicity, bad geometry |
| Optimization stops without `HAS CONVERGED` | `Geometry convergence` | too few cycles: restart from `name.xyz` |
| Negative frequency | `VIBRATIONAL FREQUENCIES`, `NORMAL MODES` | saddle point or loose optimization |
| NEB does not converge, or the path has two maxima | `LBFGS` lines, `PATH SUMMARY` | too few images, bad first guess, different atom order in reactant and product |
| `N(Total)` far from the electron number | `TOTAL SCF ENERGY` | grid too coarse |
| Strange energy | `INPUT FILE`, `SCF SETTINGS` | charge, multiplicity, units, old `.gbw` read by mistake |
