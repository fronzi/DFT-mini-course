#!/usr/bin/env python3
"""Part 2b - follow a geometry optimization.

    python3 scripts/optimization.py 2_scf_geometry/b_optimization/water_opt.out

Reads the energy and the gradient at every optimization cycle from the .out
file and the geometries from <name>_trj.xyz (written by ORCA).
Prints bond lengths (and the angle for a triatomic) before and after.
Writes <name>_opt.png / .pdf next to the output.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from ase.io import read
from ase.neighborlist import natural_cutoffs, neighbor_list
from ase.visualize.plot import plot_atoms

import orca_parse as op

op.apply_style()

if len(sys.argv) != 2:
    sys.exit(__doc__)
out = Path(sys.argv[1])
text = op.read_output(out)
if "THE OPTIMIZATION HAS CONVERGED" not in text:
    sys.exit(f"ERROR: {out} has no 'THE OPTIMIZATION HAS CONVERGED' line. The geometry is not converged.")

trj_file = out.with_name(out.stem + "_trj.xyz")
if not trj_file.is_file():
    sys.exit(f"ERROR: trajectory {trj_file} not found.")
trj = read(trj_file, index=":")
energy, rms, mx = op.optimization_history(text)

print(f"{'cycle':>5s}{'E (Eh)':>18s}{'E - E_final (meV)':>20s}{'max |grad| (eV/A)':>20s}")
for i in range(len(energy)):
    print(f"{i + 1:5d}{energy[i]:18.9f}{(energy[i] - energy[-1]) * op.EH_TO_EV * 1000:20.4f}"
          f"{mx[i] * op.EH_BOHR_TO_EV_ANG:20.6f}")
print("(gradient in internal coordinates, as printed in the 'Geometry convergence' table)")


def describe(atoms):
    """Bonded pairs from covalent radii; angle for triatomics."""
    i, j, d = neighbor_list("ijd", atoms, natural_cutoffs(atoms, mult=1.2))
    sym = atoms.get_chemical_symbols()
    lines = [f"  r({sym[a]}{a}-{sym[b]}{b}) = {dist:.4f} A" for a, b, dist in zip(i, j, d) if a < b]
    if len(atoms) == 3:
        centre = int(np.argmax(np.bincount(i, minlength=3)))
        a, b = [k for k in range(3) if k != centre]
        lines.append(f"  angle({sym[a]}{a}-{sym[centre]}{centre}-{sym[b]}{b}) = {atoms.get_angle(a, centre, b):.2f} deg")
    return "\n".join(lines)


print("\nInitial geometry:\n" + describe(trj[0]))
print("Final geometry:\n" + describe(trj[-1]))

fig, axes = plt.subplots(1, 4, figsize=(12, 3.3), gridspec_kw=dict(width_ratios=[1.3, 1.3, 1, 1]))
cyc = np.arange(1, len(energy) + 1)
axes[0].plot(cyc, (energy - energy[-1]) * op.EH_TO_EV * 1000, "o-")
axes[0].set_xlabel("optimization cycle")
axes[0].set_ylabel(r"$E - E_{\mathrm{final}}$ (meV)")
axes[1].semilogy(cyc, mx * op.EH_BOHR_TO_EV_ANG, "s-", color="#C8372D")
axes[1].set_xlabel("optimization cycle")
axes[1].set_ylabel(r"max |gradient| (eV/$\mathrm{\AA}$)")
for ax, atoms, label in ((axes[2], trj[0], "initial"), (axes[3], trj[-1], "optimized")):
    plot_atoms(atoms, ax, radii=0.4)
    ax.set_title(label, fontsize=10)
    ax.set_axis_off()
fig.suptitle(out.name, fontsize=10)
fig.tight_layout()
for ext in ("png", "pdf"):
    fig.savefig(out.with_name(out.stem + f"_opt.{ext}"), dpi=200)
print(f"\nWritten: {out.with_name(out.stem + '_opt.png')} (and .pdf)")
