# Instructor notes

## What changed with respect to the old material

Review of `../lesson1_orca/` and `../ORCA_Hands_On_Lab/` (both left untouched):

| Issue found | What the new lesson does |
|---|---|
| Two parallel sets of ORCA inputs, three decks, five documents | one folder, one command sheet, one deck, one notebook |
| Runner created a random folder name to paste into later commands | fixed, numbered folders; every command can be pasted as is |
| Convergence tested only on the total energy | also an energy difference, the gap and the dipole; LooseSCF added |
| No forces, no Raman, no pDOS, no vDOS, no cube files, no plots | all added, each with a script and a figure |
| No structure visualization | optimization picture, trajectory in Avogadro/ASE, cubes in VESTA |
| TDDFT only as one line among "examples" | own part with spectrum, orbital pictures and a TDA/full exercise |
| No reaction path or barrier | NEB for HCN → HNC with transition state and imaginary mode (part 7) |
| Analysis scripts printed JSON | scripts print a readable table and save PNG + PDF + CSV |

## Timing (90 min core + 30 min optional)

| Min | Part | You do | Students do |
|---|---|---|---|
| 0–10 | intro | first slides; **start benzene (block 3.5) and the NEB (blocks 7.1–7.2) in two extra terminals** | check `which orca` |
| 10–30 | 1 convergence | blocks 1.1–1.4 | predict E vs ΔE; choose settings |
| 30–50 | 2 SCF, forces, opt | blocks 2.1–2.6 | find energy and gradient with `grep`; measure bond and angle |
| 50–75 | 3 vibrations | blocks 3.1–3.6 | predict CO₂ activity; diffuse-function exercise |
| 75–90 | 4 levels, pDOS, cubes | blocks 4.1–4.5 | open a cube in VESTA; assign HOMO and LUMO |
| optional | 5 TDDFT | blocks 5.1–5.5 | TDA vs full TDDFT |
| optional | 6 more ORCA | block 6 | read <S²>, plot the scan |
| optional | 7 NEB | blocks 7.3–7.5 (the run was started at the beginning) | read the barrier; animate the imaginary mode |
| last 5 | checklist | last slides | |

Total computing time of the whole lesson: about 20 minutes on one core (`bash scripts/run_all.sh`); the NEB alone takes 9 min.
If a run fails or is slow, add `reference/` in front of the path, or set `USE_REFERENCE = True` in the notebook.
Tell the students when a number comes from `reference/` and not from their own run.

## Answers to the questions

**Part 1**

- Total energy error: +2998 meV (SVP), +248 meV (TZVP) against QZVP. Energy difference E(linear) − E(bent): +24.5 and −11.7 meV.
  The error of the difference is 20–100 times smaller because the atomic (core) part of the basis error cancels.
- Grid: DEFGRID2 is within 0.06 meV of DEFGRID3; DEFGRID1 within 0.8 meV. SCF: NormalSCF within 0.5 meV; TightSCF within 3·10⁻⁶ meV; LooseSCF is off by 2.9 meV.
- The gap changes by 221 meV from TZVP to QZVP because the LUMO has positive energy (unbound): it is a basis artefact. The HOMO alone is the meaningful quantity here.
- Honest limit: QZVP is the reference, not the basis-set limit. The energy difference changes sign between SVP and TZVP, so the error is not monotonic.

**Part 2**

- Forces point along the bonds, towards shorter O–H (both bonds start too long: 0.990 and 1.032 Å). Largest |F| = 3.05 eV/Å on H2.
- Optimization: 6 cycles, −144.7 meV, final r(O–H) = 0.9595 Å, angle 105.07°. In the last cycle the energy-change test still says NO while gradient and step say YES; ORCA accepts this.
- Comparison with experiment: have the students look the values up (NIST CCCBDB) and cite them. No experimental number is given in the material on purpose.

**Part 3**

- Water: all three modes are IR and Raman active (C2v, no centre of symmetry).
- CO₂: bend (687 cm⁻¹, ×2) and antisymmetric stretch (2453) are IR active only; symmetric stretch (1394) is Raman active only. Mutual exclusion.
- Benzene: 30 modes → 20 distinct frequencies. IR: 4 lines (7 modes). Raman: 7 lines (12 modes). The rest are silent. No mode in both.
- Diffuse exercise: frequencies change by < 10 cm⁻¹; Raman activities 4.74/75.9/34.0 → 0.62/98.5/25.5; polarizability 6.58 → 9.60 a.u. **Our def2-TZVP Raman intensities are not converged.** Say it plainly.
- vDOS of a solid: needs phonons over the Brillouin zone (lesson on Quantum ESPRESSO), not only Γ.

**Part 4**

- Water HOMO (orbital 4, −8.89 eV): 95 % O-p, the out-of-plane lone pair; the picture shows a p orbital perpendicular to the molecule. LUMO: 78 % H-s, diffuse, positive energy.
- Density integral 9.96 instead of 10: the 80³ grid cannot resolve the O 1s cusp. It is a property of the cube grid, not of the calculation (`N(Total)` in the output is 10.000001).
- Benzene: HOMO and LUMO are degenerate pairs (orbitals 19–20 and 21–22), 96 % and 90 % C-p: π and π*.

**Part 5**

- State 1 (3.996 eV) is HOMO → LUMO = n → π*, f = 0 (the transition density has no dipole: symmetry-forbidden).
- Kohn–Sham gap 6.50 eV against 4.00 eV: the excitation energy includes the electron–hole interaction.
- TDA vs full TDDFT: 3.996 → 3.963 eV, 8.220 → 8.198 eV; f of state 2 0.109 → 0.100. State 5 moves most (9.652 → 9.421 eV) and changes its mixing.

**Part 7**

- First guess 3.24 eV, converged path 2.05 eV: the interpolated geometries are not on the minimum energy path (the H is pushed through the C–N bond region with distorted distances).
- Transition state: H–C 1.184 Å, H–N 1.411 Å, C–N 1.186 Å, angle H–C–N 73.1°. Closer to HCN in terms of the H–C distance, although HCN is the more stable isomer.
- Imaginary mode (1129.5i cm⁻¹): hydrogen moving between C and N. The second mode (2123.7 cm⁻¹) is the C–N stretch.
- Missing before comparing with experiment: zero-point energies of reactant and TS (the TS loses the high H–C stretch and one bend, so the barrier goes down), thermal terms, a larger basis, and tunnelling of the light H atom. None of these was computed.

## Marking guide (10 points)

- 3: every reported number has unit, method, basis and source file.
- 3: convergence argument uses the reported quantity, not the total energy; termination and convergence lines checked.
- 2: figures have axis labels, units and stated broadening.
- 2: limits stated (harmonic, basis for Raman, Kohn–Sham gap vs excitation).

## Verification status (17–18 November 2026, ORCA 6.1.1, macOS arm64, one core)

| Item | Status |
|---|---|
| All 29 inputs (plus 3 `PrintBasis` runs for the basis figures) | run to `ORCA TERMINATED NORMALLY`; outputs in `reference/` |
| Analysis scripts | run on those outputs; `tests/test_scripts.py`: 16 of 16 checks pass (gradient vs `.engrad`, frequencies vs `.hess`, broadening norm, Löwdin weights sum to 1, NEB end points and single imaginary mode) |
| Cube files | density integrates to 9.96 e (water); orbital norms 1.000 |
| Notebook | parts 1–6 executed top to bottom on a clean copy of the folder (all runs live); the whole notebook, part 7 included, in `USE_REFERENCE` mode with the `DFT` conda env (stored as `reference/ORCA_Lesson_executed_on_reference.ipynb`). The part 7 inputs were run live from a clean copy with `scripts/run.sh` (NEB: 520 s) |
| Slides | 41 slides, PPTX built with python-pptx, exported to PDF by PowerPoint, every page inspected. The first version is kept in `slides/old/` |
| Command sheet | all numbers under **Check** copied from the reference outputs |
| **Not tested** | VESTA and Avogadro menu steps (written from the programs' menus, not clicked through); `ase gui`; `orca_mapspc`; parallel ORCA; other ORCA versions; Linux |

Changes of benzene settings: the first reference run used DEFGRID3 (7.6 min, kept in
`reference/3_vibrations/c_benzene/old_20261117_162246/`); the delivered input uses DEFGRID2 (3.8 min).
Frequencies differ by less than 0.3 cm⁻¹ and the geometry by less than 10⁻⁴ Å between the two.

## Known limits of the science

- One functional (PBE0) throughout; no functional comparison, no dispersion correction.
- Basis-set reference is def2-QZVP; no extrapolation. Raman and high TDDFT states need diffuse functions.
- All frequencies harmonic, gas phase, 0 K geometry. No anharmonic or temperature effects.
- Benzene and the NEB use def2-SVP to save time: their numbers are for teaching the workflow, not for comparison with experiment.
- NEB: one band with 5 images; the barrier was cross-checked with one 8-image run (same 47.31 kcal/mol), not with another functional or basis.
- RI and COSX errors were not measured.
