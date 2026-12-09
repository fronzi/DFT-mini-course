#!/usr/bin/env python3
"""Part 4 - Kohn-Sham energy levels and projected density of states (pDOS).

    python3 scripts/levels_pdos.py 4_electronic_structure/a_water/water_orbitals.out
    python3 scripts/levels_pdos.py <file.out> --emin -30 --emax 5 --fwhm 0.4

A molecule has DISCRETE levels e_i. To draw a "DOS" each level is replaced by a
unit-area Gaussian (FWHM --fwhm, default 0.5 eV, a plotting choice only):
    DOS(E)    = sum_i 2 g(E - e_i)                 2 = spin degeneracy (closed shell)
    pDOS_A(E) = sum_i 2 w_iA g(E - e_i)            w_iA = Loewdin weight of group A in MO i
Groups A are element + angular momentum (O-s, O-p, H-s, ...), summed over
equivalent atoms. Energies are the raw Kohn-Sham eigenvalues (zero = vacuum).
The input must contain:   %output Print[P_ReducedOrbPopMO_L] 1 end
Writes <name>_levels.csv, <name>_pdos.csv and <name>_levels_pdos.png / .pdf.
"""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import orca_parse as op

op.apply_style()

COLORS = ["#1B6CA8", "#C8372D", "#2E8B57", "#E07A1F", "#6C4AB6", "#8A5A44", "#2AA6B8", "#6B7780"]


def read_projections(out):
    """Return occupations, energies (eV) and {group label: weight per MO (0..1)}."""
    text = op.read_output(out)
    occ, energy, pops = op.loewdin_per_mo(text)
    if not pops:
        raise SystemExit(f"ERROR: no 'LOEWDIN REDUCED ORBITAL POPULATIONS PER MO' in {out}.\n"
                         "Add to the input:  %output Print[P_ReducedOrbPopMO_L] 1 end")
    groups = {}
    for (_, element, shell), values in pops.items():
        label = f"{element}-{shell}"
        groups[label] = groups.get(label, 0) + values / 100.0
    return occ, energy, groups


def plot_levels_pdos(out, emin=-35.0, emax=10.0, fwhm=0.5, min_weight=0.02, save=True):
    out = Path(out)
    occ, energy, groups = read_projections(out)
    homo = int(np.where(occ > 0)[0].max())
    lumo = homo + 1
    print(f"{out}: {len(energy)} orbitals, HOMO = {homo} ({energy[homo]:.4f} eV), "
          f"LUMO = {lumo} ({energy[lumo]:.4f} eV), KS gap = {energy[lumo] - energy[homo]:.4f} eV")
    total_weight = sum(groups.values())
    window = (energy >= emin) & (energy <= emax)
    print(f"Sum of printed Loewdin weights per MO in the window: "
          f"{total_weight[window].min():.3f} to {total_weight[window].max():.3f} (ideal 1)")
    print(f"\n{'MO':>4s}{'occ':>5s}{'E (eV)':>11s}   main character")
    for i in np.where(window)[0]:
        main = sorted(((g[i], lab) for lab, g in groups.items()), reverse=True)[:3]
        tag = " <- HOMO" if i == homo else " <- LUMO" if i == lumo else ""
        print(f"{i:4d}{occ[i]:5.1f}{energy[i]:11.4f}   " +
              ", ".join(f"{lab} {100 * w:.0f}%" for w, lab in main if w > 0.005) + tag)

    grid = np.linspace(emin, emax, 3000)
    dos = op.broaden(grid, energy, 2 * np.ones_like(energy), fwhm)
    fig, (ax_l, ax_d) = plt.subplots(1, 2, figsize=(9, 5.5), sharey=True, gridspec_kw=dict(width_ratios=[1, 2.4]))
    # left: discrete levels. Levels closer than 5 meV are treated as degenerate and drawn side by side.
    group = np.concatenate([[0], np.cumsum(np.diff(energy) > 0.005)])
    for i in np.where(window)[0]:
        same = np.where(group == group[i])[0]
        slot, n = int(np.where(same == i)[0][0]), len(same)
        x0 = 0.05 + 0.7 * slot / n
        ax_l.hlines(energy[i], x0, x0 + 0.7 / n - 0.04, color="#1B6CA8" if occ[i] > 0 else "#C8372D", lw=2)
    ax_l.annotate("HOMO", (0.99, energy[homo]), fontsize=7, va="center", ha="right")
    ax_l.annotate("LUMO", (0.99, energy[lumo]), fontsize=7, va="center", ha="right")
    ax_l.set_xlim(0, 1)
    ax_l.set_xticks([])
    ax_l.set_ylabel("Kohn-Sham orbital energy (eV, vacuum = 0)")
    ax_l.set_title("levels (blue occupied, red empty)", fontsize=9)
    # right: DOS and pDOS
    ax_d.plot(dos, grid, color="black", lw=1.2, label="total DOS")
    shown = [lab for lab, g in groups.items() if g[window].max() > min_weight]
    curves = {}
    for color, lab in zip(COLORS, sorted(shown)):
        curves[lab] = op.broaden(grid, energy, 2 * groups[lab], fwhm)
        ax_d.plot(curves[lab], grid, color=color, lw=1, label=lab)
    ax_d.axhline(energy[homo], color="grey", lw=0.6, ls=":")
    ax_d.set_xlabel("DOS (states per eV)")
    ax_d.set_xlim(left=0)
    ax_d.set_ylim(emin, emax)
    ax_d.legend(fontsize=8, loc="upper left", bbox_to_anchor=(1.01, 1.0), borderaxespad=0)
    ax_d.set_title(f"pDOS, Loewdin projection, Gaussian FWHM = {fwhm:g} eV", fontsize=9)
    fig.suptitle(out.name, fontsize=10)
    fig.tight_layout()
    if save:
        with open(out.with_name(out.stem + "_levels.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["MO", "occupation", "energy_eV"] + [f"weight_{lab}" for lab in sorted(groups)])
            for i in range(len(energy)):
                w.writerow([i, occ[i], energy[i]] + [f"{groups[lab][i]:.4f}" for lab in sorted(groups)])
        with open(out.with_name(out.stem + "_pdos.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["energy_eV", "total_DOS_states_per_eV"] + [f"pDOS_{lab}" for lab in curves])
            w.writerows(zip(grid, dos, *curves.values()))
        for ext in ("png", "pdf"):
            fig.savefig(out.with_name(out.stem + f"_levels_pdos.{ext}"), dpi=200)
        print(f"\nWritten: {out.with_name(out.stem + '_levels_pdos.png')} (and .pdf), _levels.csv, _pdos.csv")
    return fig


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output", help="ORCA .out file")
    parser.add_argument("--emin", type=float, default=-35.0, help="lower energy limit, eV (default -35)")
    parser.add_argument("--emax", type=float, default=10.0, help="upper energy limit, eV (default 10)")
    parser.add_argument("--fwhm", type=float, default=0.5, help="Gaussian FWHM, eV (default 0.5)")
    args = parser.parse_args()
    plt.switch_backend("Agg")
    plot_levels_pdos(args.output, args.emin, args.emax, args.fwhm)
