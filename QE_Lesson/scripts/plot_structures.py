#!/usr/bin/env python3
"""Pictures of the input structures of the lesson (atoms, bonds, unit cell).

    python scripts/plot_structures.py

Reads structures/*.extxyz (the same geometries as the pw.in files) and writes to figures/:
    si.png             silicon: conventional cubic cell (8 atoms + periodic images on the faces);
                       the calculation uses the 2-atom primitive cell of the same crystal
    al111_clean.png    3-layer Al(111) slab, side view, 4 cells side by side, with the vacuum
    al111_2h.png       the same slab with one H atom on each face
    h2.png             the H2 molecule in its box
The pictures are orthographic projections; bonds join atoms closer than 1.2 x the sum of the
covalent radii. These are ideal input geometries: nothing here is computed or relaxed.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from ase.build import bulk
from ase.data import covalent_radii
from ase.io import read

ROOT = Path(__file__).resolve().parents[1]
COLOUR = {"Si": "#D9A441", "Al": "#9FB3C8", "H": "#FFFFFF"}
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
                     "savefig.dpi": 220, "savefig.bbox": "tight"})


def rotation(elev, azim):
    """View matrix: rotate by azim around z, then tilt by elev. Rows 0,1 = screen x,y; row 2 = depth."""
    a, e = np.radians(azim), np.radians(elev)
    rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    rx = np.array([[1, 0, 0], [0, np.sin(e), np.cos(e)], [0, -np.cos(e), np.sin(e)]])
    return rx @ rz


def draw(ax, atoms, view, cell=None, size=900):
    pos = atoms.positions @ view.T
    numbers = atoms.numbers
    order = np.argsort(pos[:, 2])
    if cell is not None:                              # the 12 edges of the unit cell
        corners = np.array([[i, j, k] for i in (0, 1) for j in (0, 1) for k in (0, 1)]) @ cell @ view.T
        for i in range(8):
            for j in range(i):
                if bin(i ^ j).count("1") == 1:
                    ax.plot(*zip(corners[i, :2], corners[j, :2]), color="#8A96A0", lw=0.9, ls="--", zorder=0)
    for i in range(len(atoms)):
        for j in range(i):
            if np.linalg.norm(atoms.positions[i] - atoms.positions[j]) < 1.2 * (covalent_radii[numbers[i]] + covalent_radii[numbers[j]]):
                ax.plot(*zip(pos[i, :2], pos[j, :2]), color="#55616B", lw=2.2, zorder=1 + 0.01 * min(pos[i, 2], pos[j, 2]), solid_capstyle="round")
    for i in order:
        ax.scatter(pos[i, 0], pos[i, 1], s=size * covalent_radii[numbers[i]] ** 2, color=COLOUR[atoms[i].symbol],
                   edgecolors="#1D2B36", linewidths=1.0, zorder=2 + 0.01 * pos[i, 2])
    ax.set_aspect("equal")
    ax.set_axis_off()
    ax.margins(0.08)


def save(fig, name):
    for ext in ("png", "pdf"):
        fig.savefig(ROOT / "figures" / f"{name}.{ext}")
    plt.close(fig)
    print(f"Written: figures/{name}.png (.pdf)")


# ---- silicon: conventional cube with the atoms on its faces and corners
a = 5.43
cubic = bulk("Si", "diamond", a=a, cubic=True).repeat((2, 2, 2))
inside = np.all((cubic.positions > -1e-6) & (cubic.positions < a + 1e-6), axis=1)
fig, ax = plt.subplots(figsize=(5, 5))
draw(ax, cubic[inside], rotation(18, 28), cell=np.eye(3) * a, size=420)
ax.set_title("Si, diamond structure: conventional cubic cell, a = 5.43 Å (input value)", fontsize=10)
save(fig, "si")

# ---- slabs: 4 cells along the first lattice vector, seen from the side
for name, title in (("al111_clean", "Al(111), 3 layers, clean"), ("al111_2h", "Al(111), 3 layers, one H on each face")):
    slab = read(ROOT / "structures" / f"{name}.extxyz")
    fig, ax = plt.subplots(figsize=(4.2, 5.4))
    draw(ax, slab.repeat((4, 2, 1)), rotation(8, 0), cell=slab.cell.array, size=330)
    ax.set_title(f"{title}\nside view; dashed: one unit cell with its vacuum", fontsize=9.5)
    save(fig, name)

# ---- H2 in its box
h2 = read(ROOT / "structures" / "h2.extxyz")
fig, ax = plt.subplots(figsize=(4.2, 4.2))
draw(ax, h2, rotation(15, 25), cell=h2.cell.array, size=900)
ax.set_title("H$_2$ in a 12 Å cubic box", fontsize=10)
save(fig, "h2")
