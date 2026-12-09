#!/usr/bin/env python3
"""Total energy of silicon as a function of the k-point grid.

Run it inside this folder, after the calculations:

    python plot_kpoints.py                         # reads ./k_*/pw.out
    python plot_kpoints.py ../reference/runs/2_kpoints   # stored reference outputs instead

Each folder k_N uses an unshifted N x N x N Monkhorst-Pack grid, at ecutwfc = 60 Ry and
ecutrho = 480 Ry. The last (densest) grid is the reference:
    dE = [E(N) - E(reference)] * 13605.693 / 2      meV per atom (2 atoms in the cell)
    dP = P(N) - P(reference)                         kbar
The reference is the densest grid that was run, NOT the exact limit.
"k-points used" is the number left after symmetry: it is what the run time follows.
Writes k_convergence.csv/.png/.pdf in the folder read.
Only finished and converged outputs are used; a missing or failed case stops the script.
"""
import csv
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RY_TO_MEV = 13605.693122994
N_ATOMS = 2
BLUE, RED, GREEN, GREY, INK = "#1B6CA8", "#C8372D", "#2E8B57", "#6B7780", "#1D2B36"
plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 10, "axes.titlesize": 11, "axes.titleweight": "bold", "axes.labelsize": 10.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#8A96A0",
    "axes.grid": True, "grid.color": "#E3E8EC", "axes.axisbelow": True,
    "lines.linewidth": 1.8, "lines.markersize": 6, "legend.frameon": False,
    "savefig.dpi": 220, "savefig.bbox": "tight", "mathtext.fontset": "dejavusans"})


def read_pw(path):
    """Energy (Ry), pressure (kbar), k-points after symmetry, wall time (s) from one pw.out."""
    if not path.is_file():
        sys.exit(f"ERROR: {path} not found. Run the calculation first:\n"
                 f"  bash ../scripts/run.sh {path.parent.name}/pw.in   (from this folder)\n"
                 f"or plot the stored outputs:  python {Path(__file__).name} ../reference/runs/{Path(__file__).parent.name}")
    text = path.read_text(errors="replace")
    if "JOB DONE." not in text or "convergence has been achieved" not in text:
        sys.exit(f"ERROR: {path} is not a finished, converged SCF. Read the end of the file.")
    pressure = re.search(r"P=\s*(-?\d+\.\d+)", text)
    wall = re.search(r"PWSCF\s+:.*?([\d.]+)s WALL", text)
    return dict(energy_Ry=float(re.findall(r"^!\s+total energy\s+=\s+(-?\d+\.\d+) Ry", text, re.M)[-1]),
                pressure_kbar=float(pressure.group(1)) if pressure else float("nan"),
                k_points_used=int(re.search(r"number of k points=\s*(\d+)", text).group(1)),
                scf_iterations=int(re.search(r"convergence has been achieved in\s+(\d+)", text).group(1)),
                wall_s=float(wall.group(1)) if wall else float("nan"))


def main(folder):
    cases = sorted((c for c in folder.glob("k_*") if c.is_dir()), key=lambda p: int(p.name.split("_")[1]))
    if not cases:
        sys.exit(f"ERROR: no k_* folders in {folder}")
    rows = []
    for case in cases:
        row = dict(grid_N=int(case.name.split("_")[1]))
        row.update(read_pw(case / "pw.out"))
        rows.append(row)
    ref = rows[-1]
    for r in rows:
        r["dE_meV_per_atom"] = (r["energy_Ry"] - ref["energy_Ry"]) * RY_TO_MEV / N_ATOMS
        r["dP_kbar"] = r["pressure_kbar"] - ref["pressure_kbar"]

    print("\n=== k-point grid N x N x N (reference = last row) ===")
    print(f"{'N':>4s}{'k used':>8s}{'E (Ry/cell)':>16s}{'dE (meV/atom)':>15s}{'P (kbar)':>10s}{'dP (kbar)':>11s}"
          f"{'SCF it':>8s}{'time (s)':>10s}")
    for r in rows:
        print(f"{r['grid_N']:4d}{r['k_points_used']:8d}{r['energy_Ry']:16.8f}{r['dE_meV_per_atom']:15.4f}"
              f"{r['pressure_kbar']:10.2f}{r['dP_kbar']:11.2f}{r['scf_iterations']:8d}{r['wall_s']:10.2f}")
    with open(folder / "k_convergence.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    x = [r["grid_N"] for r in rows]
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(12, 3.7))
    a.plot(x, [r["energy_Ry"] for r in rows], "o-", color=BLUE)
    a.set_ylabel("total energy (Ry per cell)")
    a.set_title("Energy")
    a.ticklabel_format(useOffset=False)
    b.semilogy(x[:-1], [max(abs(r["dE_meV_per_atom"]), 1e-4) for r in rows[:-1]], "o-", color=BLUE)
    b.axhline(1.0, color=GREY, ls=":", lw=1)
    b.text(x[0], 1.15, "1 meV/atom", color=GREY, fontsize=8.5)
    b.set_ylabel(f"|E − E(N = {ref['grid_N']})| (meV per atom)")
    b.set_title("Energy error (log scale)")
    c.plot(x, [r["pressure_kbar"] for r in rows], "s-", color=RED)
    c.set_ylabel("pressure (kbar)")
    c.set_title("Pressure")
    for ax in (a, b, c):
        ax.set_xlabel("k-point grid  N × N × N")
        ax.set_xticks(x)
    top = a.secondary_xaxis("top")
    top.set_xticks(x)
    top.set_xticklabels([str(r["k_points_used"]) for r in rows], fontsize=8, color=GREY)
    top.set_xlabel("k-points used after symmetry", fontsize=8.5, color=GREY)
    tag = "   (stored reference outputs)" if "reference" in folder.resolve().parts else ""
    fig.suptitle(f"Si, PBE, ecutwfc/ecutrho = 60/480 Ry: k-point convergence{tag}", fontsize=10, color=INK)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(folder / f"k_convergence.{ext}")
    plt.close(fig)
    print(f"Written: {folder}/k_convergence.csv  .png  .pdf")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent)
