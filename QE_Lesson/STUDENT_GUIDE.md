# Student guide

## Scientific question and learning outcomes

How do a finite plane-wave basis and Brillouin-zone sampling affect the energy of a
simple crystal, and how do we construct a surface adsorption energy?
After this lab you should be able to choose numerical parameters using an explicit
energy tolerance, distinguish periodic and molecular inputs, interpret bands/pDOS,
and assemble a balanced adsorption energy with a defined molecular reference.
Prerequisites: SCF, Kohn–Sham DFT, basic terminal use from the ORCA lesson.

## 1. Read the structure before calculating

Open `structures/si.cif` in VESTA (File → Open, show the cell and periodic neighbours),
or `ase gui structures/si.extxyz`. The primitive diamond cell contains two Si atoms.
The imposed conventional lattice parameter is 5.43 Å, a teaching input, not a
computed equilibrium value or an experimental benchmark. Nearest-neighbour distance
is analytically a√3/4. Measure it with periodic neighbours and identify tetrahedral
coordination. The primitive cell vectors are nonorthogonal. ASE reads and checks
species, coordinates, cell and PBC when `scripts/prepare.py` exports the structures.

## 2. Cutoff convergence

Read `1_cutoff/ecut_50/pw.in`. The expansion uses reciprocal vectors G with
ℏ²|k+G|²/(2m) ≤ Ecut. `ecutwfc` controls this finite basis in Ry.
`ecutrho` controls the density/augmentation representation. Its necessary ratio to
`ecutwfc` depends on the UPF; a fixed factor of eight is a test choice, not a law.
USPP/PAW augmentation requires its own density-cutoff check.

Predict the energy trend, then run the cutoff commands in README and `python plot_cutoff.py` inside `1_cutoff`. The inputs also print the pressure (`tstress=.true.`): compare how fast energy and pressure converge. Extract a raw value:

```bash
rg '^!|convergence has been achieved|JOB DONE' 1_cutoff/ecut_50/pw.out
```

`! total energy = ... Ry` is per primitive cell. The script plots
δE = [E(parameter) − E(last sampled parameter)] × 13.605693122994 × 1000 / 2,
in meV/atom. The conversion is a documented numerical constant, not a computed result.
The last point is a finite reference, not the exact basis limit.
A proposed teaching criterion is |δE| < 1 meV/atom for all subsequent sampled points.
Check both the wavefunction and density sweeps, extend their upper bounds, and repeat
at the selected k mesh. The low-cutoff cases deliberately probe inadequate bases.
Do not enforce a strictly monotonic curve: FFT grids and augmentation can affect it.

Exercise: at the selected cutoff increase `ecutrho` independently. Explain whether a
flat wavefunction-cutoff curve alone justified your original choice.

## 3. k-point convergence

Run the `2_kpoints` commands. Keep geometry, pseudopotential, 60/480 Ry, occupations
and SCF threshold fixed. Vary only n in `n n n 0 0 0`, with n = 2, 4, 6, 8, 10, 12, 14.
The three zeros specify no mesh offset. Symmetry reduces the irreducible mesh.
Predict whether k-integration errors must be monotonic. Use the same 1 meV/atom
teaching tolerance against the largest grid and explain the finite-reference limit.
Repeat one cutoff point at the final k mesh to check coupling between the tests.
A converged SCF residual is independent of these discretization tests.

## 4. Which ORCA parameters have changed, and why?

| ORCA lesson | QE input | Physical/numerical reason |
|---|---|---|
| def2-SVP/TZVP/QZVP | ecutwfc, ecutrho | Atom-centred Gaussian hierarchy becomes a kinetic-energy-truncated plane-wave basis and a density grid |
| DEFGRID | Density/FFT representation | QE integrates periodic functions on FFT grids; ORCA's atom-centred XC quadrature is a different construction |
| molecular coordinates | CELL_PARAMETERS, ATOMIC_POSITIONS, ibrav | Cell defines periodic translations and reciprocal lattice; vacuum also becomes a convergence parameter |
| no Brillouin-zone mesh | K_POINTS | Bloch orbitals depend on crystal momentum; bulk observables integrate over k |
| normally all-electron light atoms | UPF, pseudo_dir, ATOMIC_SPECIES | Core electrons become an effective potential; PAW/USPP includes augmentation |
| charge and multiplicity | tot_charge, nspin, starting_magnetization or tot_magnetization | Spin occupation and magnetization conventions differ; multiplicity is not a direct universal mapping in a metal |
| TightSCF etc. | conv_thr in Ry | QE threshold is an estimated SCF energy error per cell, not the basis error or a direct ORCA preset equivalent |
| discrete occupied levels | occupations, smearing, degauss (Ry) | Metal occupations near EF require careful integration; smearing affects energies and must be converged |
| Freq/EnGrad/Opt | scf/relax and postprocessors | pw.x solves periodic electronic/ionic problems; bands and projections use separate executables |

Si is nonmagnetic, neutral PBE with fixed occupations. No dispersion, SOC, DFT+U or
hybrid functional is used. These omissions define the model; numerical convergence
cannot correct exchange–correlation approximation errors.

## 5. Bands and projected DOS (extension)

Run `bash scripts/electronic.sh`, then `python plot_bands_pdos.py` inside `3_electronic_structure`.
Two separate branches each start from an SCF. One uses `calculation='bands'` on
L–Γ–X–W, followed by `bands.x`. For the ASE primitive fcc convention used here,
reciprocal fractional coordinates are L=(½,½,½), Γ=(0,0,0), X=(½,0,½),
W=(½,¼,¾). The other uses NSCF on a uniform 10³ mesh followed by `projwfc.x`.
The path shows dispersion; the uniform mesh supplies integration weights.

The common energy zero is the highest occupied eigenvalue of the SCF in the bands
branch, read explicitly from its output. Plot raw bands from `si.bands.gnu` and
sum column 2 (LDOS) of matching `si.pdos_atm#...(s/p)` files across both atoms.
These are Löwdin orbital projections onto orthogonalized pseudoatomic states,
not a unique real-space partition of charge. Plot states/eV per primitive cell,
including both spins in the non-spin-polarized calculation. Gaussian broadening
`degauss=0.01 Ry` is about 0.136 eV; `DeltaE=0.02` is the energy step in eV.
Projection sums need not reproduce the total DOS exactly. The plotted Kohn–Sham
gap does not equal the fundamental or optical gap in general.

## 6. Hydrogen adsorption on Al(111)

Open `structures/al111_2h.cif` in VESTA or use ASE GUI. Show the cell, count three
Al layers and locate the two H atoms on opposite faces. Measure their initial
height of 1.6 Å above/below the outer Al planes. These ideal coordinates are
chosen inputs, not optimized adsorption sites. Al lattice parameter is imposed
at 4.05 Å. The 1×1 cell represents one H per surface Al on each face, a high
coverage periodic model. The symmetric arrangement cancels the perpendicular
net dipole of the ideal slab, avoiding a one-sided slab dipole correction.

Run clean slab, covered slab and H₂ using README. Both slabs use 6×6×1 k sampling,
60/480 Ry and Marzari–Vanderbilt smearing of 0.02 Ry. H₂ uses a 12 Å cubic box,
Γ only, fixed occupations and a singlet. The ASE molecular geometry supplies the
initial H–H bond; it is not a PBE-optimized molecular reference.

For the balanced reaction slab + H₂ → slab+2H,

Eads/H = [E(slab+2H) − E(slab) − E(H₂)] / 2.

A negative value means exothermic adsorption relative to half a molecule **within
this fixed-geometry electronic model**. The script uses the `!` energy printed by
QE; at finite metal smearing this includes the entropy term. Converge smearing
and k sampling together before interpreting a zero-temperature adsorption energy.
No atomic H reference is used, so no isolated H doublet calculation is needed.

The final number is not a relaxed adsorption energy, adsorption free energy or
experimental prediction. Before research use: relax H₂ and the symmetric slab/adsorbates
consistently, compare sites, increase slab thickness and vacuum, test lateral
coverage, converge energy differences versus cutoffs/k/smearing, and consider
zero-point and thermal corrections. Increasing the lateral cell changes coverage,
so it also changes the physical model.

Exercise: change both H heights from 1.6 to 2.0 Å without changing clean slab/H₂.
Predict the direction of the energy change, compute it, then discuss whether two
heights establish an adsorption minimum. Keep results in a new case directory.

## Output map and troubleshooting

`pw.in`: physical/numerical inputs; `pw.out`: energies, forces, SCF convergence and
wall time; `tmp/sample.save`: restart/postprocessing state; CSV: extracted raw
energies and declared normalization; PNG/PDF: plots generated only from available
outputs. `JOB DONE.` alone does not establish electronic convergence. A nonconverged
SCF, missing UPF, failed executable or truncated output must be resolved before
analysis. Do not blindly lower mixing or loosen tolerances to hide a failure.

Submission: convergence plots with tolerance and reference, chosen parameters and
limitations, band/pDOS interpretation, and a balanced adsorption-energy table with
units, model and provenance. References and exact UPF hashes are in README and
`pseudo/manifest.json`.
