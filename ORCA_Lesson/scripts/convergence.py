#!/usr/bin/env python3
"""Part 1 - convergence tests: collect the three series and plot them.

    python3 scripts/convergence.py                 # reads 1_convergence/
    python3 scripts/convergence.py reference/1_convergence

For each series (basis, grid, scf) every case is compared with the LAST case
of the series (the most expensive one), which is used as reference:
    dE    = E(case) - E(reference)                      total energy, meV
    dGap  = KS gap(case) - KS gap(reference)            meV
    dDip  = dipole(case) - dipole(reference)            Debye
Basis series only:
    barrier = E(linear) - E(bent)                       energy DIFFERENCE, eV
The gap is read from eigenvalues printed with 0.0001 eV resolution (0.1 meV).
Writes convergence.csv, convergence.png and convergence.pdf in the folder read.
"""
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import orca_parse as op

op.apply_style()

root = Path(sys.argv[1] if len(sys.argv) > 1 else "1_convergence")
if not root.is_dir():
    sys.exit(f"ERROR: folder {root} not found. Run this script from ORCA_Lesson/.")

rows = []
for series in ("basis", "grid", "scf"):
    cases = sorted(p for p in (root / series).iterdir() if p.is_dir() and not p.name.startswith("old_"))
    data = []
    for case in cases:
        text = op.read_output(case / "bent.out")
        _, _, e_homo, e_lumo = op.homo_lumo(text)
        entry = dict(series=series, case=case.name.split("_", 1)[1],
                     n_basis=op.n_basis(text), scf_cycles=op.scf_cycles(text)[-1],
                     time_s=op.run_time_s(text), energy_Eh=op.final_energies(text)[-1],
                     gap_eV=e_lumo - e_homo, dipole_D=op.dipole_debye(text), barrier_eV=None)
        if (case / "linear.out").is_file():
            e_lin = op.final_energies(op.read_output(case / "linear.out"))[-1]
            entry["barrier_eV"] = (e_lin - entry["energy_Eh"]) * op.EH_TO_EV
        data.append(entry)
    ref = data[-1]
    for d in data:
        d["dE_meV"] = (d["energy_Eh"] - ref["energy_Eh"]) * op.EH_TO_EV * 1000
        d["dGap_meV"] = (d["gap_eV"] - ref["gap_eV"]) * 1000
        d["dDip_D"] = d["dipole_D"] - ref["dipole_D"]
        d["dBarrier_meV"] = None if d["barrier_eV"] is None else (d["barrier_eV"] - ref["barrier_eV"]) * 1000
    rows += data

# ---- table on screen
for series in ("basis", "grid", "scf"):
    print(f"\n=== {series.upper()} series (reference = last row) ===")
    print(f"{'case':14s}{'Nbas':>5s}{'SCF it':>7s}{'t (s)':>7s}{'E (Eh)':>17s}{'dE (meV)':>12s}"
          f"{'gap (eV)':>10s}{'dGap (meV)':>11s}{'dipole (D)':>11s}" + (f"{'barrier (eV)':>13s}{'dBarr (meV)':>12s}" if series == "basis" else ""))
    for d in (r for r in rows if r["series"] == series):
        line = (f"{d['case']:14s}{d['n_basis']:5d}{d['scf_cycles']:7d}{d['time_s']:7.1f}{d['energy_Eh']:17.9f}"
                f"{d['dE_meV']:12.4f}{d['gap_eV']:10.4f}{d['dGap_meV']:11.1f}{d['dipole_D']:11.4f}")
        if d["barrier_eV"] is not None:
            line += f"{d['barrier_eV']:13.4f}{d['dBarrier_meV']:12.1f}"
        print(line)

# ---- CSV
fields = ["series", "case", "n_basis", "scf_cycles", "time_s", "energy_Eh", "dE_meV", "gap_eV",
          "dGap_meV", "dipole_D", "dDip_D", "barrier_eV", "dBarrier_meV"]
with open(root / "convergence.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

# ---- figure: |error| with respect to the reference, log scale
fig, axes = plt.subplots(1, 3, figsize=(11, 3.6), sharey=True)
titles = dict(basis="Orbital basis", grid="Integration grid", scf="SCF threshold")
for ax, series in zip(axes, ("basis", "grid", "scf")):
    data = [r for r in rows if r["series"] == series][:-1]      # reference has zero error
    ref_name = [r for r in rows if r["series"] == series][-1]["case"]
    x = range(len(data))
    ax.semilogy(x, [max(abs(d["dE_meV"]), 1e-3) for d in data], "o-", color="#1B6CA8", label="total energy")
    ax.semilogy(x, [max(abs(d["dGap_meV"]), 1e-3) for d in data], "s--", color="#C8372D", label="HOMO-LUMO gap")
    if series == "basis":
        ax.semilogy(x, [max(abs(d["dBarrier_meV"]), 1e-3) for d in data], "^-", color="#2E8B57",
                    label="E(linear) - E(bent)")
    ax.axhline(1.0, color="grey", lw=0.8, ls=":")
    ax.set_xticks(list(x))
    ax.set_xticklabels([d["case"] for d in data], rotation=20)
    ax.set_title(f"{titles[series]}\n(reference: {ref_name})", fontsize=10)
    ax.set_xmargin(0.25)
axes[0].set_ylabel("|difference from reference| (meV)")
axes[0].legend(fontsize=8, loc="lower left")
axes[1].text(0.98, 0.99, "dotted line: 1 meV", transform=axes[1].transAxes, ha="right", va="top", fontsize=8, color="grey")
fig.suptitle("H$_2$O, PBE0: sensitivity to numerical settings (values below 10$^{-3}$ meV are plotted at 10$^{-3}$)", fontsize=10)
fig.tight_layout()
for ext in ("png", "pdf"):
    fig.savefig(root / f"convergence.{ext}", dpi=200)
print(f"\nWritten: {root}/convergence.csv  convergence.png  convergence.pdf")
