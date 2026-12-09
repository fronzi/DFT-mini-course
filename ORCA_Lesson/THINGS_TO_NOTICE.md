---
title: "Things to notice in the calculations (instructor notes)"
---

Observations that a careful student can make from the runs of this lesson, and that are not obvious to a
non-expert. Each one has: where to look, what our run shows, and why. All numbers are from `reference/`
(ORCA 6.1.1, PBE0). "Why" is standard theory unless marked **(hypothesis)**: those were not tested here.
Use them as questions: "look at this number: is it what you expected?"

# Part 1 — Convergence

**1. A finer grid can raise the energy; a larger basis only lowers it.**
`1_convergence/convergence.csv`. DEFGRID1 gives an energy 0.80 meV *below* DEFGRID3; def2-SVP is 2998 meV *above*
def2-QZVP. The basis is variational: more functions can only lower the energy (strictly so for nested sets). The
grid is a quadrature: its error has no sign. Consequence: "lower energy = better" is true for the basis and false
for the grid.

**2. A loosely converged SCF is not always above the converged energy.**
LooseSCF is 2.87 meV above the reference, NormalSCF is 0.48 meV *below* it. The printed energy of an
unconverged density is not an upper bound in this setup (approximate RI/COSX terms, incremental Fock builds)
**(hypothesis for the mechanism)**. Consequence: the sign of an SCF convergence error is not predictable.

**3. Errors do not shrink monotonically.**
E(linear) − E(bent) is off by +24.5 meV (SVP) and −11.7 meV (TZVP): the sign changes. The dipole goes
2.010 → 2.075 → 1.914 D. With three points one cannot extrapolate, and "TZVP is between SVP and QZVP" is false here.

**4. The SCF needs the same number of iterations in every basis, but each iteration costs more.**
SVP, TZVP, QZVP: 11, 9, 10 cycles; 2.1, 2.7, 8.5 s; 24, 43, 117 functions. The number of cycles depends on the
electronic structure, not on the basis size.

**5. The HOMO converges; the LUMO does not.**
Kohn–Sham gap 10.089 → 9.767 → 9.546 eV. The LUMO of water has positive energy: above the vacuum level an electron
is not bound, and the "orbital" is a piece of the continuum squeezed into the basis. A larger basis lets it spread
and its energy falls. Any quantity built on such an orbital has no basis-set limit.

**6. The virial ratio tells you the geometry is not relaxed for this method.**
`grep "Virial Ratio"`: 2.0061 (SVP), 2.0033 (TZVP), 2.0037 (QZVP) at the same fixed geometry; 2.0034 at the PBE0/TZVP
optimized geometry. −V/T = 2 holds only at a stationary point *and* in a complete basis, so even the optimized
structure is not at 2 in a finite basis.

**7. There is a reproducibility floor of about 0.02–0.2 meV.**
Three runs that should end at the same minimum: −76.377480370 Eh (`2_scf_geometry/b_optimization`), −76.377479530
(`3_vibrations/a_water`, same start, same settings), −76.377473559 (`4_electronic_structure/a_water`, single point at the
optimized coordinates rounded to 10⁻⁶ Å). Spread: 0.19 meV. Sources are the optimizer stopping at slightly different
points, the grid moving with the atoms, and SCF thresholds **(not separated here)**. Consequence: asking for
0.01 meV convergence with these settings is meaningless.

# Part 2 — SCF, forces, optimization

**8. Absolute energies are huge, and almost all of it is not chemistry.**
Total energy −2078.19 eV; one-electron part −3326 eV; nuclear repulsion +236.9 eV. The whole relaxation of the
distorted molecule is 0.145 eV: 7 parts in 100 000. This is why eight or more digits are printed.

**9. The force is largest on the atom of the most stretched bond, and forces sum to zero.**
`energy_forces.py`: |F| = 3.05 eV/Å on H2 (bond 1.032 Å), 1.47 on H1 (0.990 Å), and the oxygen feels the sum
(2.63 eV/Å). The net force is zero to 10⁻⁹ Eh/bohr but the torque only to 2·10⁻⁶ (`Difference to rotation invariance`):
translations are exact, rotations are limited by the integration grid.

**10. The energy converges long before the geometry.**
`optimization.py`: after one step the energy is within 0.6 meV of the end, while the largest gradient is still
0.23 eV/Å. Near a minimum the energy is quadratic in the displacement, the gradient linear. Consequence: the
energy is a poor convergence test for a structure; use forces.

**11. The energy is not monotonic during the optimization.**
Cycle 3 → 4: the energy goes *up* by 0.83 meV while the gradient goes down by a factor 5. The optimizer minimizes
using gradients and an approximate Hessian, in internal coordinates; small uphill steps are normal.

**12. ORCA declares convergence with one test still at NO.**
Last `Geometry convergence` table: energy change 7·10⁻⁶ Eh against a tolerance of 10⁻⁶ → NO; the four gradient and
step tests → YES. ORCA accepts this. Read the table, not only the banner.

**13. Each new geometry needs fewer SCF iterations.**
`grep "SCF CONVERGED AFTER" water_opt.out`: 9, 9, 5, 3, 3, 3, 2. Each SCF starts from the previous orbitals. There are
7 SCF calculations for 6 optimization cycles: the last one is the final evaluation at the converged geometry.

**14. Charges depend on who counts.**
Same density, distorted water: Mulliken charge on O −0.66, Löwdin −0.36. The two H atoms get different charges
(+0.329 and +0.331 Mulliken; +0.169 and +0.194 Löwdin) because the two bonds have different lengths. Mayer bond
orders: 0.899 and 0.896 for O–H; 1.40 for C–C in benzene (between single and double), 0.98 for C–H.

# Part 3 — Vibrations

**15. The zero-point energy is larger than every energy difference of part 1.**
`Zero point energy 0.02148645 Eh` = 0.585 eV. Check by hand: ½ × (1622.89 + 3850.65 + 3957.91) cm⁻¹ = 4715.7 cm⁻¹
= 0.585 eV. A classical nucleus sitting at the minimum does not exist. At 298 K the total thermal correction is
only 0.077 eV, which is 3 k_BT: translations and rotations. The vibrations of water add almost nothing, because
they are too stiff to be excited: nearly all the vibrational energy is zero-point energy.

**16. Why exactly six zeros.**
The first six "frequencies" are 0.00: ORCA projects translations and rotations out of the Hessian. CO₂ has five
(linear: one rotation less) and 3N − 5 = 4 vibrations, two of which are the same bend in two perpendicular planes
(687.19 cm⁻¹ twice).

**17. A molecule with zero dipole has the strongest IR line of the lesson.**
CO₂ antisymmetric stretch: 660.6 km/mol (water's strongest: 81.9). IR intensity is |∂μ/∂Q|², the *change* of the
dipole, not the dipole.

**18. In water, IR and Raman rank the modes in opposite order.**
Symmetric stretch: 6.2 km/mol (weakest IR) and 75.9 Å⁴/amu (strongest Raman). Bend: 81.9 (strongest IR) and 4.7
(weakest Raman). Both spectra are needed to see all modes clearly.

**19. The depolarization ratio labels the symmetry of a mode.**
`RAMAN SPECTRUM`, last column: 0.750000 for the antisymmetric stretch of water; 0.14 and 0.56 for the two totally
symmetric modes; 0.147 for the CO₂ symmetric stretch. A value of exactly 3/4 means "not totally symmetric";
anything smaller means totally symmetric. ORCA did not use symmetry: the number comes out of the tensor.

**20. Symmetry appears although it was never imposed.**
Benzene: 30 modes, only 20 distinct frequencies. Degenerate pairs agree to 0.01–0.15 cm⁻¹ (416.31/416.32;
617.87/618.02): that splitting *is* the numerical noise of the frequencies. IR shows 4 lines (7 modes), Raman
7 lines (12 modes), no mode is in both, and 11 modes are in neither.

**21. A finer grid doubled the cost and changed nothing.**
Benzene with DEFGRID3: 7.6 min; with DEFGRID2: 3.8 min. Frequencies differ by less than 0.3 cm⁻¹, the geometry by
less than 10⁻⁴ Å. Part 1 predicted it (0.06 meV grid error for water).

**22. Diffuse functions: nothing happens to the frequencies, everything happens to Raman.**
def2-TZVP → def2-TZVPD: frequencies move by < 10 cm⁻¹ and the total energy by −96 meV, but the polarizability
grows by 46 % (6.58 → 9.60 a.u.), the Raman activity of the bend falls from 4.74 to 0.62 and the dipole from 2.067
to 1.857 D. Properties that depend on the outer part of the density converge last. Our TZVP Raman intensities are
therefore not converged; the TZVPD ones were not checked against a larger basis either.

# Part 4 — Levels, pDOS, density, orbitals

**23. The picture and the table agree.**
Water HOMO: 95 % O-p in the Löwdin table, and a pure p orbital perpendicular to the molecular plane in the cube.
The LUMO is 78 % H-s and much larger in space: at the same isovalue it wraps the whole molecule.

**24. Hydrogen "p character" is a basis-set artefact.**
The HOMO has 5 % H-p, although hydrogen has no p electrons. Polarization functions centred on H describe density
that physically belongs to the oxygen lone pair. Atom-projected weights depend on the basis.

**25. The density cube loses electrons; the calculation does not.**
The 80³ cube integrates to 9.958 electrons; `N(Total)` in the output is 10.000001. The uniform cube grid
(0.2 bohr) cannot resolve the O 1s peak; ORCA's own atom-centred grid can. The orbital cubes integrate to 1.000
because valence orbitals are smooth.

**26. Core and valence live on different energy scales.**
O 1s at −522.5 eV, the next level at −28.3 eV. The pDOS is drawn from −35 eV for this reason. Core eigenvalues are
not binding energies either: the same caution as for the gap.

**27. "The HOMO" of benzene is two orbitals.**
Orbitals 19 and 20 are degenerate (−7.2608 eV both), and so are 21 and 22. The picture shows one member; any
rotation within the pair is equally valid, so another run or program may show a different-looking HOMO.
Only the sum of the pair has the symmetry of the molecule.

**28. A gap is not one number.**
Water 9.75 eV (TZVP), benzene 7.17 eV (SVP), formaldehyde 6.50 eV: all Kohn–Sham gaps with a hybrid functional.
They depend on the fraction of exact exchange and, when the LUMO is unbound, on the basis.

# Part 5 — TDDFT

**29. The first excitation is 2.5 eV below the Kohn–Sham gap.**
Formaldehyde: gap 6.50 eV, first excited state 3.996 eV, although that state is 99.6 % HOMO → LUMO. The difference is
the interaction between the excited electron and the hole it leaves, which orbital energies do not contain.

**30. The lowest state is invisible.**
State 1 has f = 0.000: n → π\* moves an electron from an in-plane orbital to an out-of-plane one, and the transition
dipole vanishes by symmetry. The computed absorption starts at 8.22 eV. A spectrum does not show all states, in the
same way that IR does not show all vibrations.

**31. TDA is above full TDDFT for every state.**
3.996/3.963, 8.220/8.198, 9.174/9.092, 9.348/9.334, 9.652/9.421, 10.212/10.197 eV. The oscillator strength of
state 2 changes from 0.109 to 0.100, and state 5 changes its orbital mix (64 %/33 % → 37 %/60 %).
Energies are robust; intensities and the character of mixed states are more sensitive.

**32. Most states are a single orbital transition, some are not.**
States 1–4 and 6 have one transition with weight > 0.98. State 5 mixes two. When two transitions are close in
energy they mix, and the "orbital picture" of the state is lost.

# Part 6 — More ORCA

**33. A solvent polarizes the molecule.**
CPCM water: dipole 2.067 → 2.387 D (+15 %), energy −0.291 eV, HOMO −8.893 → −8.946 eV. The molecule in solution is
not the gas-phase molecule plus a constant.

**34. Spin up and spin down have different orbitals.**
NO, `UKS`: the singly occupied orbital is at −6.38 eV in the spin-up table; the same spatial orbital, empty, is at
−2.29 eV in the spin-down table. One electron, two energies 4.1 eV apart. <S²> = 0.7536 against 0.75: the state is
almost a pure doublet.

**35. A bond is not a spring.**
HCl scan: compressing by 0.20 Å costs 0.940 eV, stretching by 0.20 Å costs 0.465 eV. The potential is twice as
steep inside. This asymmetry is the anharmonicity that the harmonic frequencies of part 3 ignore.

# Part 7 — NEB

**38. A guessed path overestimates the barrier by more than 1 eV.**
`neb.py`, grey curve: the interpolated first guess peaks at 3.24 eV (`E(HEI)-E(0)` = 0.119 Eh at iteration 0); the
converged path at 2.05 eV. Any barrier taken from an unrelaxed path (like the linear water of part 1) is an upper bound.

**39. One imaginary frequency, and it is the reaction.**
At the transition state the frequencies are 1129.5i and 2123.7 cm⁻¹. A minimum has none imaginary (part 3); a
transition state has exactly one. The imaginary mode is the hydrogen moving from C to N; the real one is the C–N stretch.

**40. The transition state is not halfway.**
H–C–N angle 73° (linear HCN = 180°, HNC = 0° in this convention); H–C 1.18 Å, H–N 1.41 Å: the hydrogen is still
closer to carbon. C–N is 1.186 Å, longer than in both minima (1.154 and 1.172 Å): the C–N bond weakens while the H
moves. The highest image sits at 44 % of the path length.

**41. The barrier does not depend on the number of images; the path picture does.**
5 images and 8 images (test run, not stored) give the same transition-state energy, 47.31 kcal/mol, because
`NEB-TS` optimizes the top separately. Without that last step the barrier would be read from the highest image.

**42. The forward and reverse barriers differ by the reaction energy.**
2.0515 − 1.4687 = 0.5828 eV = E(HNC) − E(HCN) (0.5827 eV). Trivial, but a good check that the two end points of the
band are really the two optimized minima.

**43. A NEB costs like hundreds of single points.**
23 band iterations with 5 moving images = 142 energy-and-gradient calculations (`STATISTICS` at the end of the output), plus the TS optimization and its Hessian: this is why the lesson uses a
3-atom molecule and def2-SVP. The cost grows with images × iterations, not only with the size of the molecule.

# Across the lesson

**36. Cost follows the property, not the molecule.**
Water: single point 3 s, optimization 21 s, frequencies with Raman 37 s (56 s with diffuse functions). Benzene:
single point 24 s, frequencies with Raman 230 s. Derivatives of the energy with respect to 3N coordinates and 3 field
components dominate.

**37. The unrelaxed "barrier" is an upper bound.**
E(linear) − E(bent) = 1.33 eV was computed with the same O–H length in both shapes. Relaxing the linear structure can
only lower it. The relaxed barrier was not computed.

## Notes for me

- Item 2 and item 7 give mechanisms that were not isolated by a dedicated test. To settle item 7: repeat the three
  runs with `VeryTightSCF VeryTightOpt DEFGRID3` and compare the spread.
- Items 5, 26, 28, 29: no experimental ionization, core-level or optical value is quoted. If you want the
  comparison in class, take the values from a cited source (NIST Chemistry WebBook, CCCBDB).
- Item 22 is the strongest "unwelcome" result of the lesson. It is shown to the students in block 3.6.
