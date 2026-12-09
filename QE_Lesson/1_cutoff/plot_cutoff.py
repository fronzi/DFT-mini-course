#!/usr/bin/env python3
"""Total energy of silicon as a function of the plane-wave cutoffs.

Run it inside this folder, after the calculations:

    python plot_cutoff.py                          # reads ./ecut_*/pw.out and ./rho_*/pw.out
    python plot_cutoff.py ../reference/runs/1_cutoff      # stored reference outputs instead

Two series are read:
    ecut_XX   wavefunction cutoff ecutwfc = XX Ry, with ecutrho = 8 * ecutwfc
    rho_XXX   density cutoff ecutrho = XXX Ry, at fixed ecutwfc = 50 Ry
For each series the last (largest) case is the reference:
    dE = [E(case) - E(reference)] * 13605.693 / 2      meV per atom (2 atoms in the cell)
    dP = P(case) - P(reference)                         kbar
The reference is the largest value that was run, NOT the exact limit.
Writes ecut_convergence.csv/.png/.pdf and rho_convergence.csv/.png/.pdf in the folder read.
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
    """Energy (Ry), pressure (kbar), plane waves, wall time (s), SCF iterations from one pw.out."""
    if not path.is_file():
        sys.exit(f"ERROR: {path} not found. Run the calculation first:\n"
                 f"  bash ../scripts/run.sh {path.parent.name}/pw.in   (from this folder)\n"
                 f"or plot the stored outputs:  python {Path(__file__).name} ../reference/runs/{Path(__file__).parent.name}")
    text = path.read_text(errors="replace")
    if "JOB DONE." not in text or "convergence has been achieved" not in text:
        sys.exit(f"ERROR: {path} is not a finished, converged SCF. Read the end of the file.")
    energy = float(re.findall(r"^!\s+total energy\s+=\s+(-?\d+\.\d+) Ry", text, re.M)[-1])
    pressure = re.search(r"P=\s*(-?\d+\.\d+)", text)
    sticks = re.search(r"^\s+Sum\s+\d+\s+\d+\s+\d+\s+(\d+)\s+\d+\s+(\d+)", text, re.M)
    wall = re.search(r"PWSCF\s+:.*?([\d.]+)s WALL", text)
    return dict(energy_Ry=energy,
                pressure_kbar=float(pressure.group(1)) if pressure else float("nan"),
                g_vectors_density=int(sticks.group(1)), plane_waves=int(sticks.group(2)),
                scf_iterations=int(re.search(r"convergence has been achieved in\s+(\d+)", text).group(1)),
                wall_s=float(wall.group(1)) if wall else float("nan"))


def series(folder, stem, xlabel, title):
    cases = sorted((c for c in folder.glob(f"{stem}_*") if c.is_dir()), key=lambda p: int(p.name.split("_")[1]))
    if not cases:
        sys.exit(f"ERROR: no {stem}_* folders in {folder}")
    rows = []
    for case in cases:
        row = dict(cutoff_Ry=int(case.name.split("_")[1]))
        row.update(read_pw(case / "pw.out"))
        rows.append(row)
    ref = rows[-1]
    for r in rows:
        r["dE_meV_per_atom"] = (r["energy_Ry"] - ref["energy_Ry"]) * RY_TO_MEV / N_ATOMS
        r["dP_kbar"] = r["pressure_kbar"] - ref["pressure_kbar"]

    print(f"\n=== {title} (reference = last row) ===")
    print(f"{'cutoff':>7s}{'E (Ry/cell)':>16s}{'dE (meV/atom)':>15s}{'P (kbar)':>10s}{'dP (kbar)':>11s}"
          f"{'plane waves':>13s}{'SCF it':>8s}{'time (s)':>10s}")
    for r in rows:
        print(f"{r['cutoff_Ry']:7d}{r['energy_Ry']:16.8f}{r['dE_meV_per_atom']:15.4f}{r['pressure_kbar']:10.2f}"
              f"{r['dP_kbar']:11.2f}{r['plane_waves']:13d}{r['scf_iterations']:8d}{r['wall_s']:10.2f}")
    with open(folder / f"{stem}_convergence.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    x = [r["cutoff_Ry"] for r in rows]
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(12, 3.7))
    a.plot(x, [r["energy_Ry"] for r in rows], "o-", color=BLUE)
    a.set_ylabel("total energy (Ry per cell)")
    a.set_title("Energy")
    a.ticklabel_format(useOffset=False)
    b.semilogy(x[:-1], [max(abs(r["dE_meV_per_atom"]), 1e-4) for r in rows[:-1]], "o-", color=BLUE)
    b.axhline(1.0, color=GREY, ls=":", lw=1)
    b.text(x[-2], 1.15, "1 meV/atom", color=GREY, fontsize=8.5, ha="right")
    b.set_ylabel(f"|E − E({ref['cutoff_Ry']} Ry)| (meV per atom)")
    b.set_title("Energy error (log scale)")
    c.plot(x, [r["pressure_kbar"] for r in rows], "s-", color=RED)
    c.set_ylabel("pressure (kbar)")
    c.set_title("Pressure")
    for ax in (a, b, c):
        ax.set_xlabel(xlabel)
        ax.set_xticks(x)
    tag = "   (stored reference outputs)" if "reference" in folder.resolve().parts else ""
    fig.suptitle(f"Si, PBE: {title}{tag}", fontsize=10, color=INK)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(folder / f"{stem}_convergence.{ext}")
    plt.close(fig)
    print(f"Written: {folder}/{stem}_convergence.csv  .png  .pdf")


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    series(folder, "ecut", "ecutwfc (Ry),  ecutrho = 8 × ecutwfc", "wavefunction cutoff, 6×6×6 k-points")
    series(folder, "rho", "ecutrho (Ry),  ecutwfc = 50 Ry", "density cutoff, 6×6×6 k-points")
