# Instructor notes

## Existing ORCA content inspected

README, instructor notes and file tree show basis/grid/SCF tests, molecular
geometry and forces, vibrational spectra, molecular levels/pDOS, TDDFT and NEB.
The ORCA environment specifies 6.1.1 and Python/ASE. Its real molecular outputs
are not reference data for QE. The new lab deliberately focuses on periodic
basis/integration decisions rather than repeating introductory DFT.

## Timing: 90 minutes plus optional electronic structure

0–10 min: scientific question, view primitive Si, predict cutoff behaviour.
10–35: run/read cutoff and density-cutoff sweeps, normalize per atom.
35–55: k sweep, choose finite-reference tolerance and discuss coupling.
55–65: ORCA/QE parameter comparison in slides.
65–85: view symmetric Al slab, run/reuse three energies, derive adsorption formula.
85–90: interpretation and limitations. Optional 30 min: bands and pDOS.
Start adsorption runs early if local timings require it. Actual local timings are
available in raw outputs. Avoid promising portable runtimes.

## Reasoned answers and assessment

Cutoff enlarges a plane-wave basis; density augmentation still needs an independent
test. k meshes approximate an integral and need not yield monotonic energies.
For Si's two-atom primitive cell divide energy differences by two. The largest
sampled setting is only a finite reference. A student should justify a parameter
using all larger sampled settings and a tolerance relevant to the observable.
The proposed 1 meV/atom tolerance is pedagogical, not a universal specification.

The adsorption factor 1/2 comes from two adsorbed H per cell. The molecular
reference contributes one H₂ per covered cell. A sign convention without a
balanced equation is insufficient. Three Al layers, high coverage and fixed
geometries prevent an equilibrium adsorption interpretation. The two-sided
geometry removes the ideal normal dipole but does not remove slab/coverage errors.

Assess four items equally: traceable raw energies and units; controlled convergence
comparison; correct physical interpretation of periodic inputs; balanced adsorption
energy with limitations. Give credit for a clearly diagnosed failed calculation.

## Fallback

Use supplied actual `pw.out` files and derived CSVs, whose execution state is in
VALIDATION.md. Do not substitute synthetic trends. If a required output is absent,
leave that result not computed and teach the balanced energy expression or inspect
input/structure instead. Re-run missing cases before class. Geometry relaxation and
research-grade adsorption convergence are advanced work, not completed by a fixed
single-point example.
