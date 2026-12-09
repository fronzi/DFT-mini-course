#!/usr/bin/env python3
"""Projected density of states (pDOS) from projwfc.x.

Run it inside this folder, after  bash ../scripts/electronic.sh :

    python plot_pdos.py                                   # reads ./pdos/nscf
    python plot_pdos.py ../reference/runs/3_electronic_structure/pdos/nscf    # stored outputs
    python plot_pdos.py --per-atom                        # one curve per atom instead of per element
    python plot_pdos.py --emin -13 --emax 8               # energy window, eV, relative to the zero

Files read (all written by projwfc.x in the folder of the NSCF run):
    <prefix>.pdos_tot                       total DOS: columns E (eV), dos(E), sum of the projections
    <prefix>.pdos_atm#N(El)_wfc#M(l)        projection on atom N, orbital l: columns E (eV), ldos(E), ...
    pw.out                                  the NSCF output: gives the energy zero
Any prefix and any number of atoms and orbitals work, not only silicon.

What is plotted
  total DOS (black) and the projections summed over the atoms of each element and orbital (s, p, d).
  Units: states per eV per cell, both spins. The broadening (degauss, in Ry) and the energy
  step (DeltaE, in eV) were chosen in post.in: the fine structure depends on them and on the k grid.
Energy zero
  the highest occupied level (insulator) or the Fermi energy (metal) printed in pw.out.
Checks printed
  integral of the total DOS up to the energy zero = number of electrons;
  largest difference between the total DOS and the sum of the projections (the "spilling").
Writes pdos.png/.pdf and pdos.csv in the folder read.
"""
import argparse
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
COLOURS = ["#2E8B57", "#E07A1F", "#1B6CA8", "#C8372D", "#6C4AB6", "#8A5A44", "#2AA6B8", "#6B7780"]
INK, GREY = "#1D2B36", "#6B7780"
plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 10, "axes.titlesize": 11, "axes.titleweight": "bold", "axes.labelsize": 10.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#8A96A0",
    "axes.grid": True, "grid.color": "#E3E8EC", "axes.axisbelow": True,
    "lines.linewidth": 1.6, "legend.frameon": False,
    "savefig.dpi": 220, "savefig.bbox": "tight", "mathtext.fontset": "dejavusans"})
trapezoid = getattr(np, "trapezoid", None) or np.trapz


def energy_zero(folder):
    """Highest occupied level or Fermi energy (eV) from the pw.x output next to the pDOS files."""
    out = folder / "pw.out"
    if not out.is_file():
        sys.exit(f"ERROR: {out} not found: it is needed for the energy zero.")
    text = out.read_text(errors="replace")
    m = re.findall(r"the Fermi energy is\s+(-?\d+\.\d+)", text)
    if m:
        return float(m[-1]), "Fermi energy"
    m = re.findall(r"highest occupied(?:, lowest unoccupied)? level \(ev\):\s+(-?\d+\.\d+)", text)
    if m:
        return float(m[-1]), "highest occupied level"
    sys.exit(f"ERROR: no Fermi energy or highest occupied level in {out}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", nargs="?", default=str(HERE / "pdos" / "nscf"), help="folder with the *.pdos_* files (default: ./pdos/nscf)")
    parser.add_argument("--per-atom", action="store_true", help="one curve per atom and orbital")
    parser.add_argument("--emin", type=float, default=None, help="lower limit, eV, relative to the energy zero")
    parser.add_argument("--emax", type=float, default=None, help="upper limit, eV, relative to the energy zero")
    args = parser.parse_args()
    folder = Path(args.folder)

    totals = sorted(folder.glob("*.pdos_tot"))
    if not totals:
        sys.exit(f"ERROR: no *.pdos_tot file in {folder}.\n"
                 "Run  bash ../scripts/electronic.sh  first (it ends with projwfc.x),\n"
                 "or plot the stored outputs:  python plot_pdos.py ../reference/runs/3_electronic_structure/pdos/nscf")
    prefix = totals[0].name[:-len(".pdos_tot")]
    tot = np.loadtxt(totals[0])
    energy, dos, sum_proj = tot[:, 0], tot[:, 1], tot[:, 2]
    zero, zero_name = energy_zero(folder)

    # ---- projections: group the files by element and orbital (or keep them per atom)
    groups = {}
    for f in sorted(folder.glob(f"{prefix}.pdos_atm#*")):
        m = re.search(r"pdos_atm#(\d+)\((\w+)\)_wfc#(\d+)\((\w)\)", f.name)
        if m is None:
            continue
        atom, element, _, orbital = m.groups()
        label = f"{element}{atom} {orbital}" if args.per_atom else f"{element} {orbital}"
        data = np.loadtxt(f)
        if not np.allclose(data[:, 0], energy):
            sys.exit(f"ERROR: {f.name} has a different energy grid from {totals[0].name}.")
        groups[label] = groups.get(label, 0) + data[:, 1]
    if not groups:
        sys.exit(f"ERROR: no {prefix}.pdos_atm#* files in {folder}.")

    # ---- checks
    occupied = energy <= zero
    electrons = trapezoid(dos[occupied], energy[occupied])
    print(f"Folder: {folder}")
    print(f"Energy zero: {zero_name} = {zero:.4f} eV")
    print(f"Energy grid: {len(energy)} points, step {energy[1] - energy[0]:.3f} eV, from {energy[0] - zero:.2f} to {energy[-1] - zero:.2f} eV")
    print(f"Integral of the total DOS up to the energy zero: {electrons:.3f} electrons")
    print(f"Largest |total DOS - sum of projections|: {np.abs(dos - sum_proj).max():.3f} states/eV "
          f"(total DOS peaks at {dos.max():.2f})")
    print(f"\n{'projection':>12s}{'states below zero':>20s}{'share':>9s}")
    for label, y in groups.items():
        n = trapezoid(y[occupied], energy[occupied])
        print(f"{label:>12s}{n:20.3f}{100 * n / electrons:8.1f}%")

    # ---- figure
    e = energy - zero
    emin = args.emin if args.emin is not None else e[0]
    emax = args.emax if args.emax is not None else e[-1]
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    ax.fill_between(e, dos, color="#DDE3E8", lw=0, label="total DOS")
    ax.plot(e, dos, color=INK, lw=1.0)
    for colour, (label, y) in zip(COLOURS, groups.items()):
        ax.plot(e, y, color=colour, label=label)
    ax.axvline(0, color=GREY, ls=":", lw=1)
    ax.set_xlim(emin, emax)
    window = (e >= emin) & (e <= emax)
    ax.set_ylim(0, dos[window].max() * 1.08)
    ax.set_xlabel(f"E − {zero_name}  (eV)")
    ax.set_ylabel("DOS (states per eV per cell)")
    tag = "   (stored reference outputs)" if "reference" in folder.resolve().parts else ""
    ax.set_title(f"Projected DOS, prefix '{prefix}'{tag}")
    ax.legend(fontsize=9, ncol=2)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(folder / f"pdos.{ext}")
    plt.close(fig)
    np.savetxt(folder / "pdos.csv", np.column_stack([e, dos] + list(groups.values())), delimiter=",",
               header=f"E_minus_zero_eV,total_DOS," + ",".join(k.replace(" ", "_") for k in groups) + "   (states per eV per cell)")
    print(f"\nWritten: {folder / 'pdos.png'} (.pdf), {folder / 'pdos.csv'}")


if __name__ == "__main__":
    main()
