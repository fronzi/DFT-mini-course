#!/usr/bin/env python3
"""Part 7 - reaction path from a NEB-TS job: energy profile, barrier and structures.

    python3 scripts/neb.py 7_neb/c_neb_ts/hcn_hnc_neb.out

Files read (all written by ORCA next to the output):
  <name>.final.interp    converged path: energy of every image and a smooth interpolation
  <name>.interp          the same for every NEB iteration (the first block is the initial guess)
  <name>_MEP_trj.xyz     geometries of the images on the converged path
  <name>.out             transition-state energy and vibrational frequencies
Energies are relative to the first image (the reactant). 1 Eh = 27.2114 eV.
The path coordinate is the cumulated distance between images, converted from bohr to Angstrom.
Writes <name>_neb.csv and <name>_neb.png / .pdf.
"""
import csv
import re
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from ase.build import minimize_rotation_and_translation
from ase.data import covalent_radii
from ase.data.colors import jmol_colors
from ase.io import read

import orca_parse as op

op.apply_style()


def read_interp(path, block=-1):
    """Return (images, curve) of one iteration block: arrays [distance_A, energy_eV]."""
    text = Path(path).read_text()
    blocks = re.split(r"Iteration:\s*-?\d+", text)[1:] or [text]
    part = blocks[block]
    images, curve = part.split("Interp.:")

    def table(chunk):
        rows = [line.split() for line in chunk.splitlines() if re.match(r"\s*\d+\.\d+\s+\S+\s+\S+\s*$", line)]
        arr = np.array(rows, dtype=float)
        return np.column_stack([arr[:, 1] * op.BOHR_TO_ANG, arr[:, 2] * op.EH_TO_EV])

    return table(images), table(curve)


def ts_energy_ev(text):
    """Energy of the optimized transition state relative to image 0, from 'PATH SUMMARY FOR NEB-TS'."""
    start = text.rfind("PATH SUMMARY FOR NEB-TS")
    if start < 0:
        return None
    e0 = e_ts = None
    for line in text[start:].splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0] == "0":
            e0 = float(parts[1])
        if len(parts) >= 2 and parts[0] == "TS":
            e_ts = float(parts[1])
            break
    return None if e0 is None or e_ts is None else (e_ts - e0) * op.EH_TO_EV


def plot_neb(out, save=True):
    out = Path(out)
    text = op.read_output(out)
    final = out.with_suffix(".final.interp")
    if not final.is_file():
        raise SystemExit(f"ERROR: {final} not found. Is this a NEB job that converged?")
    images, curve = read_interp(final)
    first_images, first_curve = read_interp(out.with_suffix(".interp"), block=0)
    trj = read(out.with_name(out.stem + "_MEP_trj.xyz"), index=":")
    top = int(images[:, 1].argmax())
    e_ts = ts_energy_ev(text)
    freqs = op.frequencies(text)
    imag = freqs[freqs < 0]

    print(f"{out}: {len(images)} images (first = reactant, last = product)")
    header = f"{'image':>5s}{'path (A)':>10s}{'E - E_reactant (eV)':>21s}"
    if len(trj[0]) == 3:
        header += f"{'angle 0-1-2 (deg)':>19s}"
    print(header)
    for k, ((d, e), atoms) in enumerate(zip(images, trj)):
        line = f"{k:5d}{d:10.3f}{e:21.4f}"
        if len(atoms) == 3:
            line += f"{atoms.get_angle(0, 1, 2):19.1f}"
        print(line + ("   <- highest image" if k == top else ""))
    barrier = e_ts if e_ts is not None else images[top, 1]
    label = "optimized transition state" if e_ts is not None else "highest image (no TS optimization)"
    print(f"\nForward barrier  ({label}): {barrier:.4f} eV")
    print(f"Reverse barrier                              : {barrier - images[-1, 1]:.4f} eV")
    print(f"Reaction energy  E(product) - E(reactant)    : {images[-1, 1]:.4f} eV")
    print("(electronic energies: no zero-point or thermal correction)")
    if len(freqs):
        print(f"Imaginary frequencies at the final structure : {len(imag)}"
              + (f"  ({', '.join(f'{-f:.1f}i' for f in imag)} cm-1)" if len(imag) else ""))

    fig = plt.figure(figsize=(9.5, 6))
    grid = fig.add_gridspec(2, len(trj), height_ratios=[3, 1])
    ax = fig.add_subplot(grid[0, :])
    ax.plot(first_curve[:, 0], first_curve[:, 1], color="grey", ls="--", lw=1, label="initial guess (interpolated geometries)")
    ax.plot(first_images[:, 0], first_images[:, 1], "o", color="grey", ms=4)
    ax.plot(curve[:, 0], curve[:, 1], color="#1B6CA8", label="converged path (spline through the images)")
    ax.plot(images[:, 0], images[:, 1], "o", color="#1B6CA8", label="images")
    if e_ts is not None:
        ax.plot(images[top, 0], e_ts, "*", color="#C8372D", ms=15, label=f"optimized transition state: {e_ts:.3f} eV")
    ax.axhline(0, color="black", lw=0.4)
    ax.set_xlabel(r"path length ($\mathrm{\AA}$)")
    ax.set_ylabel(r"$E - E_{\mathrm{reactant}}$ (eV)")
    ax.set_title(f"{out.name}: minimum energy path", fontsize=10)
    ax.legend(fontsize=8)
    # structures: all images drawn in one common plane, with the same scale.
    # Each image is first rotated onto the previous one, then everything is projected
    # on the plane that contains most of the motion (two largest principal axes).
    frames = [trj[0].copy()]
    for atoms in trj[1:]:
        moved = atoms.copy()
        minimize_rotation_and_translation(frames[-1], moved)
        frames.append(moved)
    stacked = np.vstack([f.positions for f in frames])
    centre = stacked.mean(axis=0)
    plane = np.linalg.svd(stacked - centre)[2][:2]
    half = np.abs((stacked - centre) @ plane.T).max() + 0.6
    for k, atoms in enumerate(frames):
        small = fig.add_subplot(grid[1, k])
        xy = (atoms.positions - centre) @ plane.T
        for i in range(len(atoms)):
            for j in range(i):
                if atoms.get_distance(i, j) < 1.25 * (covalent_radii[atoms.numbers[i]] + covalent_radii[atoms.numbers[j]]):
                    small.plot(*zip(xy[i], xy[j]), color="#555555", lw=1.5, zorder=1)
        small.scatter(xy[:, 0], xy[:, 1], s=[260 * covalent_radii[z] for z in atoms.numbers],
                      c=[jmol_colors[z] for z in atoms.numbers], edgecolors="black", zorder=2)
        small.set_xlim(-half, half)
        small.set_ylim(-half, half)
        small.set_aspect("equal")
        small.set_axis_off()
        small.set_title(f"image {k}" + ("\n(highest)" if k == top else ""), fontsize=8)
    fig.tight_layout()
    if save:
        with open(out.with_name(out.stem + "_neb.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["image", "path_length_A", "E_minus_E_reactant_eV"])
            w.writerows((k, d, e) for k, (d, e) in enumerate(images))
            if e_ts is not None:
                w.writerow(["TS", images[top, 0], e_ts])
        for ext in ("png", "pdf"):
            fig.savefig(out.with_name(out.stem + f"_neb.{ext}"), dpi=200)
        print(f"Written: {out.with_name(out.stem + '_neb.png')} (and .pdf), {out.stem}_neb.csv")
    return fig


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    plt.switch_backend("Agg")
    plot_neb(sys.argv[1])
