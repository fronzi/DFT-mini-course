# Gaussian basis sets: how they are built (instructor notes)

Background notes for the instructor, not a student handout. Every number below is read from an
ORCA 6.1.1 output of this course; the file is given next to each number. Literature references
are at the end.

## 1. The expansion

Each Kohn–Sham orbital is expanded in atom-centred functions $\chi_\mu$ (LCAO):

$$\psi_i(\mathbf r)=\sum_{\mu=1}^{N_\text{bas}} C_{\mu i}\,\chi_\mu(\mathbf r-\mathbf R_{A(\mu)})$$

The SCF solves the generalized eigenproblem $\mathbf F\mathbf C=\mathbf S\mathbf C\boldsymbol\varepsilon$ with
$S_{\mu\nu}=\langle\chi_\mu|\chi_\nu\rangle\neq\delta_{\mu\nu}$. The basis is non-orthogonal and moves with the nuclei.
`Number of basis functions` in the output is $N_\text{bas}$; all matrices are $N_\text{bas}\times N_\text{bas}$.

## 2. Primitive Gaussians

A primitive (spherical-harmonic) Gaussian-type orbital centred on $\mathbf R$ is

$$g_{\alpha lm}(\mathbf r)=N_{\alpha l}\,r^{l}\,e^{-\alpha r^{2}}\,Y_{lm}(\hat{\mathbf r}),\qquad
N_{\alpha l}^2=\frac{2\,(2\alpha)^{l+3/2}}{\Gamma(l+\tfrac32)}$$

- One parameter per primitive: the exponent $\alpha$ (bohr$^{-2}$). Large $\alpha$ = tight (core), small $\alpha$ = diffuse.
  The radial extent is $\langle r^2\rangle^{1/2}=\sqrt{(2l+3)/(4\alpha)}$.
- A shell of angular momentum $l$ has $2l+1$ functions (s: 1, p: 3, d: 5, f: 7, g: 9). ORCA always uses
  spherical-harmonic functions, never the 6 Cartesian d or 10 Cartesian f.
- Why Gaussians and not Slater functions $e^{-\zeta r}$, which have the correct nuclear cusp and the correct exponential
  decay? Gaussian product theorem: the product of two Gaussians on centres $A$ and $B$ is one Gaussian on a point of the
  line $AB$,
  $$e^{-\alpha|\mathbf r-\mathbf A|^2}e^{-\beta|\mathbf r-\mathbf B|^2}=e^{-\frac{\alpha\beta}{\alpha+\beta}|\mathbf A-\mathbf B|^2}\,e^{-(\alpha+\beta)|\mathbf r-\mathbf P|^2},\qquad \mathbf P=\frac{\alpha\mathbf A+\beta\mathbf B}{\alpha+\beta}$$
  so every four-centre integral $(\mu\nu|\lambda\sigma)$ reduces to a two-centre one with a closed form (Boys function).
- The price: a single Gaussian has zero slope at the nucleus and decays too fast. Both defects are repaired by using
  several Gaussians per atomic orbital (next section).

![Left: the first s function of O in def2-TZVP and its six primitives. Right: the same function against a Slater function and a single Gaussian with the same mean radius (log scale). Made by `scripts/plot_basis.py` from the exponents printed by ORCA.](figures/basis_O_contraction.png)

## 3. Contraction

A contracted basis function is a fixed linear combination of primitives with the same centre and the same $l,m$:

$$\chi_\mu=\sum_{k=1}^{K} d_{k\mu}\,g_{\alpha_k lm}$$

Exponents $\alpha_k$ and coefficients $d_{k\mu}$ are tabulated once per element and never change during the SCF.
Only the $C_{\mu i}$ are variational. Contraction keeps $N_\text{bas}$ (cost of diagonalization, memory) small while
many primitives (cost of integrals only) describe the cusp region.

- *Segmented* contraction: each primitive belongs to one contracted function (def2, Pople).
- *General* contraction: every primitive contributes to several contracted functions (cc-pVnZ, ANO).

Example, def2-TZVP, printed with `! PrintBasis`
(`reference/extra_basis_notes/print_basis/water_printbasis.out`, block `BASIS SET IN INPUT FORMAT`):

```text
NewGTO O
S 6                                   <- one contracted s function made of 6 primitives: the 1s core
  1   27032.3826310000      0.0005722733      exponent (bohr^-2), contraction coefficient
  2    4052.3871392000      0.0044353233
  3     922.3272271000      0.0230201076
  4     261.2407098900      0.0928224906
  5      85.3546413510      0.2937850002
  6      31.0350352450      0.6740160450
S 2
  1      12.2608607280      0.6383993702
  2       4.9987076005      0.3953458713
S 1                                   <- uncontracted valence s functions
  1       1.1703108158      1.0000000000
S 1
  1       0.4647474099      1.0000000000
S 1
  1       0.1850453636      1.0000000000
P 4
  ...
```

The exponents span five orders of magnitude and are roughly geometric (even-tempered like): tight functions build the
cusp, the three uncontracted outer s functions give the valence region its radial freedom.

## 4. Reading the ORCA summary line

ORCA prints the composition under `BASIS SET INFORMATION`. From `reference/1_convergence/basis/*/bent.out`:

| Basis | O | H | functions on O | on H | $N_\text{bas}$ (H₂O) |
|---|---|---|---:|---:|---:|
| def2-SVP | 7s4p1d → 3s2p1d `{511/31/1}` | 4s1p → 2s1p `{31/1}` | 3+6+5 = 14 | 2+3 = 5 | 24 |
| def2-TZVP | 11s6p2d1f → 5s3p2d1f `{62111/411/11/1}` | 5s1p → 3s1p `{311/1}` | 5+9+10+7 = 31 | 3+3 = 6 | 43 |
| def2-QZVP | 15s8p3d2f1g → 7s4p3d2f1g `{8211111/5111/111/11/1}` | 7s3p2d1f → 4s3p2d1f `{4111/111/11/1}` | 7+12+15+14+9 = 57 | 4+9+10+7 = 30 | 117 |

![Radial functions r·R(r) of the three basis sets for oxygen. Solid: contracted functions; dashed: single primitives. Colour = angular momentum. Hydrogen: `figures/basis_H_radial.png`.](figures/basis_O_radial.png)

How to read `11s6p2d1f contracted to 5s3p2d1f pattern {62111/411/11/1}`: 11 primitive s shells are grouped into
5 contracted s functions containing 6, 2, 1, 1, 1 primitives; 6 primitive p shells into 3 p shells (4, 1, 1); the d and f
shells are uncontracted. The count $N_\text{bas}=\sum_\text{shells}(2l+1)$ reproduces the printed 24, 43, 117.

## 5. The vocabulary: zeta, split valence, polarization, diffuse

- **Minimal basis**: one function per occupied atomic orbital (O: 1s, 2s, 2p → 2s1p).
- **Zeta level** = number of contracted functions per *valence* orbital. Split-valence sets keep one function for the
  core and split only the valence: SV (2), TZV (3), QZV (4). In the table, O goes 3s2p → 5s3p → 7s4p.
  More radial functions let the orbital expand or contract in the molecule.
- **Polarization functions** ("P" in SVP, TZVP): shells with $l$ higher than any occupied atomic orbital (p on H; d, f, g
  on O). They let the density lose spherical symmetry around the atom. They are essential for bond angles, forces and
  dipoles. The number of polarization shells grows with the zeta level (O: 1d → 2d1f → 3d2f1g), which is why
  $N_\text{bas}$ grows faster than linearly.
- **Diffuse functions** ("D" in def2-TZVPD, "aug-" in aug-cc-pVTZ, "ma-" for minimally augmented): one extra shell with a
  small exponent per angular momentum. Needed whenever the tail of the density matters: anions, polarizabilities,
  Raman activities, Rydberg and charge-transfer excitations, weak interactions.
  In ORCA: `def2-TZVPD` for O is 12s7p3d1f → 6s4p3d1f `{621111/4111/111/1}`, for H 5s2p → 3s2p
  (`reference/3_vibrations/d_water_diffuse/water_freq_TZVPD.out`): one extra s, p and d on O, one extra p on H.

## 6. What our runs show

**Total energy against energy difference** (`reference/1_convergence/convergence.csv`, PBE0, fixed geometry):

| Basis | $N_\text{bas}$ | $E-E_\text{QZVP}$ (meV) | $[E_\text{lin}-E_\text{bent}]$ (eV) | change vs QZVP (meV) | KS gap (eV) | dipole (D) |
|---|---:|---:|---:|---:|---:|---:|
| def2-SVP | 24 | +2998.4 | 1.3622 | +24.5 | 10.089 | 2.010 |
| def2-TZVP | 43 | +247.5 | 1.3259 | −11.7 | 9.767 | 2.075 |
| def2-QZVP | 117 | 0 | 1.3376 | 0 | 9.546 | 1.914 |

- The basis-set error of the total energy is mostly atomic (core and cusp) and cancels in differences between similar
  structures: 3 eV becomes 25 meV.
- The error is not monotonic for every property: the difference changes sign between SVP and TZVP; the dipole goes
  2.01 → 2.07 → 1.91 D.
- def2-QZVP is used as a reference, not as the complete-basis limit. Three points do not prove convergence, and no
  extrapolation was attempted.
- The Kohn–Sham gap keeps closing because the LUMO of water has positive energy (+0.86 eV with def2-TZVP at the
  optimized geometry): it is a discretized continuum state, and its energy drops whenever the basis reaches further out.
  It has no basis-set limit other than zero.

**Diffuse functions and response properties** (water, PBE0, `TightOpt Freq`, `Polar 1`;
`reference/3_vibrations/a_water/` against `reference/3_vibrations/d_water_diffuse/`):

| Quantity | def2-TZVP (43) | def2-TZVPD (58) |
|---|---:|---:|
| bend / sym. / antisym. stretch (cm⁻¹) | 1622.9 / 3850.7 / 3957.9 | 1630.9 / 3849.0 / 3952.6 |
| IR intensity (km/mol) | 81.9 / 6.2 / 49.6 | 78.8 / 5.2 / 65.3 |
| Raman activity (Å⁴/amu) | 4.74 / 75.9 / 34.0 | 0.62 / 98.5 / 25.5 |
| isotropic polarizability (a.u.) | 6.58 | 9.60 |
| dipole (D) | 2.067 | 1.857 |

Frequencies move by less than 10 cm⁻¹. The polarizability grows by 46 %, and the Raman activities, which are
derivatives of the polarizability, change by up to a factor of 7.6 (bend). **The Raman activities computed with def2-TZVP in
part 3 of the lesson are not converged with respect to the basis.** Their pattern (which modes are active) is fixed by
symmetry and is safe; their magnitudes are not. This is a calibration-free observation from two basis sets; it does
not show that def2-TZVPD itself is converged. A further step (def2-QZVPPD or aug-cc-pVQZ) would settle it; not computed.

Take-home rule: the basis is converged *for a property*. Energy differences and geometries are easy, frequencies are
easy, dipoles are harder, polarizabilities and anything derived from them need diffuse functions.

## 7. Families and how they were designed

- **def2 (Karlsruhe)**: segmented, exponents and contractions optimized on atomic Hartree–Fock energies, polarization
  functions chosen to give a uniform error across the periodic table; effective core potentials from Rb on.
  Default choice for DFT. "PP" variants (def2-TZVPP) carry more polarization functions, mainly for correlated methods.
  The "D" variants add diffuse functions optimized for polarizabilities.
- **Correlation-consistent cc-pVnZ (Dunning)**: generally contracted; each step $n$ adds one function of every type
  that gives a similar correlation-energy gain (one more shell of each $l$ plus a new highest $l$). Built for
  systematic extrapolation to the complete-basis limit with correlated wavefunction methods.
- **Pople 6-31G\*, 6-311+G\*\***: historical, shared sp exponents; still common in the organic literature.

Convergence with the cardinal number $X$ (2 for DZ, 3 for TZ, …) is fast, roughly exponential, for SCF-type energies
(HF, DFT), and slow, $\propto X^{-3}$, for the correlation energy of wavefunction methods, because of the
electron–electron cusp. This is why DFT is usually run at TZ quality without extrapolation.

## 8. The auxiliary basis (`def2/J`) is a different object

`RIJCOSX` approximates the Coulomb term by expanding the *density*, not the orbitals, in a second atom-centred
Gaussian set $\{P\}$ (resolution of the identity / density fitting):

$$(\mu\nu|\lambda\sigma)\approx\sum_{PQ}(\mu\nu|P)\,[\mathbf V^{-1}]_{PQ}\,(Q|\lambda\sigma),\qquad V_{PQ}=(P|Q)$$

Because it fits products $\chi_\mu\chi_\nu$, it needs higher angular momentum and is larger than the orbital basis:
for O, `def2/J` is 12s5p4d2f1g → 6s4p3d1f1g, the same for all three orbital bases of our test
(`AUXILIARY/J BASIS SET INFORMATION` in the outputs). The exchange part is done numerically on a grid (COSX), which is
what `DEFGRID` also controls. The RI error itself was not measured in this course (it needs a `NoRI` run).

## 9. Errors that plane waves do not have

- **Basis-set superposition error (BSSE)**: in a dimer AB, fragment A borrows the functions of B and is described
  better than isolated A. Binding energies are too large. The counterpoise correction recomputes A and B in the full
  dimer basis (ghost atoms). It vanishes in the complete-basis limit.
- **Pulay forces**: the basis follows the nuclei, so $\partial\chi_\mu/\partial\mathbf R\neq0$ enters the gradient.
  ORCA includes these terms analytically; they are the reason forces are right even in a small basis.
- **Linear dependence**: many diffuse functions on neighbouring atoms make $\mathbf S$ nearly singular. ORCA removes
  the smallest eigenvalues of $\mathbf S$ and prints a warning.

| | Atom-centred Gaussians | Plane waves |
|---|---|---|
| Completeness | discrete families; converge per property | one number, $E_\text{cut}$; monotonic |
| Core electrons | all-electron possible | need pseudopotentials or PAW |
| Vacuum | free | costs as much as matter |
| Exact exchange | cheap (hybrids are routine) | expensive |
| BSSE, Pulay forces | yes | no (fixed cell) |
| Unoccupied / continuum states | poor without diffuse functions | natural |

## 10. Useful ORCA commands

```text
! PrintBasis                      print exponents and coefficients of the basis in use
! def2-TZVPD                      add diffuse functions
! AutoAux                         build the auxiliary basis automatically (needed if def2/J does not fit, e.g. diffuse sets)
%basis NewGTO O "def2-QZVP" end end      different basis on one element
orca_exportbasis                  stand-alone tool to export a basis set
```

Only `PrintBasis` and `def2-TZVPD` were run in this course; the others are listed from the ORCA 6.1 manual
(section "Basis Sets") and were not tested here.

## References

- F. Weigend, R. Ahlrichs, *Phys. Chem. Chem. Phys.* **7**, 3297 (2005): def2 basis sets.
- F. Weigend, *Phys. Chem. Chem. Phys.* **8**, 1057 (2006): `def2/J` auxiliary basis.
- D. Rappoport, F. Furche, *J. Chem. Phys.* **133**, 134105 (2010): property-optimized diffuse sets (def2-xVPD).
- T. H. Dunning Jr., *J. Chem. Phys.* **90**, 1007 (1989): correlation-consistent basis sets.
- S. F. Boys, F. Bernardi, *Mol. Phys.* **19**, 553 (1970): counterpoise correction.
- T. Helgaker, P. Jørgensen, J. Olsen, *Molecular Electronic-Structure Theory* (Wiley, 2000), chapters 6–9.
- ORCA 6.1 manual, "Basis Sets": <https://www.faccts.de/docs/orca/6.1/manual/contents/essentialelements/basisset.html>

## Notes for me

- The five journal references are quoted from memory: check volume and page before they go into a slide or a paper.
- The statement "def2 exponents optimized on atomic HF energies" and the $X^{-3}$ law are textbook statements
  (Helgaker et al.), not results of this course.
- Open item: basis-set limit of the Raman activities (run def2-QZVPPD or aug-cc-pVQZ with `AutoAux`).
