#!/usr/bin/env python3
"""Part 2a - SCF energy, SCF iterations and forces from an EnGrad (or Opt) output.

    python3 scripts/energy_forces.py 2_scf_geometry/a_single_point/water_sp.out

ORCA prints the nuclear GRADIENT dE/dR in Eh/bohr. The force is F = -dE/dR.
Conversion: 1 Eh/bohr = 51.422 eV/A.
Writes next to the output:
  <name>_scf.png / .pdf      SCF convergence
  <name>_forces.png / .pdf   force arrows on the molecule (projected on its main plane)
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import orca_parse as op

op.apply_style()

if len(sys.argv) != 2:
    sys.exit(__doc__)
out = Path(sys.argv[1])
text = op.read_output(out)

energy = op.final_energies(text)[-1]
iters = op.scf_iterations(text)
print(f"File                      : {out}")
print(f"SCF cycles (first SCF)    : {op.scf_cycles(text)[0]}")
print(f"FINAL SINGLE POINT ENERGY : {energy:.10f} Eh  = {energy * op.EH_TO_EV:.6f} eV")
homo, lumo, e_homo, e_lumo = op.homo_lumo(text)
print(f"HOMO (orbital {homo})          : {e_homo:.4f} eV")
print(f"LUMO (orbital {lumo})          : {e_lumo:.4f} eV")
print(f"Kohn-Sham gap             : {e_lumo - e_homo:.4f} eV")

symbols, grad = op.gradient(text)
if len(symbols) == 0:
    print("\nNo CARTESIAN GRADIENT block: add EnGrad to the '!' line to get forces.")
else:
    forces = -grad * op.EH_BOHR_TO_EV_ANG
    print("\nForces F = -dE/dR (eV/A)")
    print(f"{'atom':>6s}{'Fx':>12s}{'Fy':>12s}{'Fz':>12s}{'|F|':>12s}")
    for i, (s, f) in enumerate(zip(symbols, forces)):
        print(f"{i:3d} {s:2s}{f[0]:12.5f}{f[1]:12.5f}{f[2]:12.5f}{np.linalg.norm(f):12.5f}")
    print(f"Largest force component   : {np.abs(forces).max():.5f} eV/A")
    print(f"Sum of forces (should be ~0): {forces.sum(axis=0).round(6)} eV/A")

    # picture: molecule and forces projected on the plane of the two largest principal axes
    _, pos = op.coordinates(text)
    centred = pos - pos.mean(axis=0)
    axes2d = np.linalg.svd(centred)[2][:2]
    xy, fxy = centred @ axes2d.T, forces @ axes2d.T
    fig, (a, b) = plt.subplots(1, 2, figsize=(9, 3.8))
    for i in range(len(pos)):
        for j in range(i):
            if np.linalg.norm(pos[i] - pos[j]) < 1.3:
                a.plot(*zip(xy[i], xy[j]), color="grey", lw=2, zorder=1)
    a.scatter(xy[:, 0], xy[:, 1], s=[200 if s == "H" else 500 for s in symbols],
              c=["white" if s == "H" else "red" if s == "O" else "grey" for s in symbols], edgecolors="black", zorder=2)
    q = a.quiver(xy[:, 0], xy[:, 1], fxy[:, 0], fxy[:, 1], color="#1B6CA8", angles="xy",
                 scale_units="xy", scale=8, width=0.012, zorder=3)
    a.quiverkey(q, 0.8, 0.08, 2, r"2 eV/$\mathrm{\AA}$", labelpos="E")
    a.set_aspect("equal")
    a.margins(0.45)
    a.set_xlabel(r"in-plane axis 1 ($\mathrm{\AA}$)")
    a.set_ylabel(r"in-plane axis 2 ($\mathrm{\AA}$)")
    a.set_title("forces F = -dE/dR", fontsize=10)
    b.bar([f"{s}{i}" for i, s in enumerate(symbols)], np.linalg.norm(forces, axis=1), color="lightgrey", edgecolor="black")
    b.set_ylabel(r"|F| (eV/$\mathrm{\AA}$)")
    b.set_title("force magnitude per atom", fontsize=10)
    fig.suptitle(out.name, fontsize=10)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(out.with_name(out.stem + f"_forces.{ext}"), dpi=200)
    print(f"Written: {out.with_name(out.stem + '_forces.png')} (and .pdf)")

if len(iters) > 1:
    fig, ax = plt.subplots(figsize=(5, 3.6))
    err = np.abs(iters - iters[-1])[:-1]
    ax.semilogy(range(1, len(err) + 1), err, "o-")
    ax.set_xlabel("SCF iteration")
    ax.set_ylabel(r"$|E_i - E_{\mathrm{last}}|$ (Eh)")
    ax.set_title(f"SCF convergence: {out.name}", fontsize=10)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(out.with_name(out.stem + f"_scf.{ext}"), dpi=200)
    print(f"\nWritten: {out.with_name(out.stem + '_scf.png')} (and .pdf)")
