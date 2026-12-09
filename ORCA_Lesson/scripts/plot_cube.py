#!/usr/bin/env python3
"""Part 4 - static pictures of cube files (density, HOMO, LUMO) without a GUI.

    python3 scripts/plot_cube.py 4_electronic_structure/a_water/water_orbitals_HOMO.cube
    python3 scripts/plot_cube.py <density.cube> --iso 0.05
    python3 scripts/plot_cube.py <file.cube> --view 20 -60

Cube files are in atomic units: lengths in bohr, density in electrons/bohr^3,
orbitals in bohr^-3/2. The isosurface is the surface where the value equals
+iso (red) or -iso (blue); it is drawn as a thin shell of grid points. Default iso: 0.05.
For a density the script also integrates the cube: the result should be close
to the number of electrons (the core region is poorly sampled on coarse grids).
Writes <cube name>.png next to the cube.
"""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import orca_parse as op

op.apply_style()
from ase.data import covalent_radii
from ase.data.colors import jmol_colors
from ase.io.cube import read_cube

BOHR = 0.529177210903


def plot_cube(cube, iso=0.05, view=(25, -60), save=True):
    cube = Path(cube)
    if not cube.is_file():
        raise SystemExit(f"ERROR: {cube} not found. Create it with scripts/make_cubes.sh")
    with open(cube) as f:
        content = read_cube(f)          # ASE converts lengths to Angstrom, keeps the data in a.u.
    atoms, data, origin = content["atoms"], content["data"], content["origin"]
    spacing = np.array([np.linalg.norm(v) for v in content["spacing"]])      # Angstrom
    voxel_bohr3 = np.prod(spacing / BOHR)
    signed = data.min() < -iso
    if signed:
        print(f"{cube.name}: orbital, integral of |psi|^2 = {(data ** 2).sum() * voxel_bohr3:.4f} (ideal 1)")
    else:
        print(f"{cube.name}: density, integral = {data.sum() * voxel_bohr3:.3f} electrons "
              f"(expected {atoms.get_atomic_numbers().sum()} for a neutral molecule)")

    fig = plt.figure(figsize=(4.6, 4.6))
    ax = fig.add_subplot(projection="3d")
    # Isosurface drawn as a shell of grid points whose value is just above the isovalue
    # (pure NumPy/Matplotlib, no extra packages). Red: value > 0, blue: value < 0.
    nx, ny, nz = data.shape
    axes = [origin[k] + spacing[k] * np.arange(n) for k, n in enumerate((nx, ny, nz))]
    X, Y, Z = np.meshgrid(*axes, indexing="ij")
    shell_points = []
    for sign, color in ((1, "#C8372D"), (-1, "#1B6CA8")):
        shell = (sign * data > iso) & (sign * data < 1.3 * iso)
        ax.scatter(X[shell], Y[shell], Z[shell], s=9, color=color, alpha=0.3, linewidths=0)
        shell_points.append(np.column_stack([X[shell], Y[shell], Z[shell]]))
    shell_points = np.vstack(shell_points)
    pos = atoms.positions
    for i in range(len(atoms)):
        for j in range(i):
            if atoms.get_distance(i, j) < 1.2 * (covalent_radii[atoms.numbers[i]] + covalent_radii[atoms.numbers[j]]):
                ax.plot(*zip(pos[i], pos[j]), color="#555555", lw=2)
    ax.scatter(*pos.T, s=[300 * covalent_radii[z] for z in atoms.numbers],
               c=[jmol_colors[z] for z in atoms.numbers], edgecolors="black", depthshade=False)
    # zoom on the isosurface (or on the atoms if the isosurface is empty)
    cloud = np.vstack([pos, shell_points]) if len(shell_points) else pos
    centre = (cloud.max(axis=0) + cloud.min(axis=0)) / 2
    half = np.ptp(cloud, axis=0).max() / 2 * 0.8 + 0.2
    ax.set_xlim(centre[0] - half, centre[0] + half)
    ax.set_ylim(centre[1] - half, centre[1] + half)
    ax.set_zlim(centre[2] - half, centre[2] + half)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(*view)
    ax.set_axis_off()
    unit = r"bohr$^{-3/2}$ (red +, blue $-$)" if signed else r"e bohr$^{-3}$"
    ax.set_title(f"{cube.name}\nisovalue = {iso:g} {unit}", fontsize=9)
    fig.subplots_adjust(left=0, right=1, bottom=0, top=0.9)
    if save:
        fig.savefig(cube.with_suffix(".png"), dpi=200)
        print(f"Written: {cube.with_suffix('.png')}")
    return fig


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cube", nargs="+", help="one or more .cube files")
    parser.add_argument("--iso", type=float, default=0.05, help="isovalue in atomic units (default 0.05)")
    parser.add_argument("--view", type=float, nargs=2, default=(25, -60), metavar=("ELEV", "AZIM"),
                        help="camera angles in degrees (default 25 -60)")
    args = parser.parse_args()
    plt.switch_backend("Agg")
    for c in args.cube:
        plot_cube(c, args.iso, tuple(args.view))
