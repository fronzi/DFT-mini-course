#!/usr/bin/env python3
"""Part 5 - excited states from a TDDFT (or TDA) output: table and UV/Vis spectrum.

    python3 scripts/uvvis.py 5_tddft/a_formaldehyde_tda/formaldehyde_tddft.out
    python3 scripts/uvvis.py <file.out> --fwhm 0.4

For every excited state: vertical excitation energy, oscillator strength f and
the orbital transitions with the largest weight ("7a -> 8a" = from orbital 7 to
orbital 8, ORCA counts from 0).
Spectrum: each state is a stick of height f, broadened with a unit-area Gaussian
(--fwhm in eV, default 0.3; a plotting choice):  S(E) = sum_n f_n g(E - E_n).
Writes <name>_states.csv and <name>_uvvis.png / .pdf next to the output.
"""
import argparse
import csv
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import orca_parse as op

op.apply_style()


def read_states(out):
    """Return list of dicts: state, energy_eV, wavelength_nm, fosc, transitions [(from, to, weight)]."""
    text = op.read_output(out)
    if "EXCITED STATES" not in text:
        raise SystemExit(f"ERROR: no excited states in {out}. Is there a %tddft block in the input?")
    homo = op.homo_lumo(text)[0]
    states = []
    block = text[text.rfind("EXCITED STATES"):]
    for m in re.finditer(r"STATE\s+(\d+):\s+E=\s+\S+ au\s+(\S+) eV(.*?)(?=\nSTATE|\n\n\n|\n-{5,})", block, re.S):
        trans = [(int(a), int(b), float(w)) for a, b, w in re.findall(r"(\d+)a\s+->\s+(\d+)a\s+:\s+(\d+\.\d+)", m.group(3))]
        states.append(dict(state=int(m.group(1)), energy_eV=float(m.group(2)), transitions=trans))
    table = text.split("ABSORPTION SPECTRUM VIA TRANSITION ELECTRIC DIPOLE MOMENTS")[1].split("\n\n")[0]
    rows = [line.split() for line in table.splitlines() if "->" in line]
    for s, row in zip(states, rows):
        s["wavelength_nm"], s["fosc"] = float(row[5]), float(row[6])
    return states, homo


def label(i, homo):
    """Orbital index -> HOMO-1, HOMO, LUMO, LUMO+1 ..."""
    if i <= homo:
        return "HOMO" if i == homo else f"HOMO-{homo - i}"
    return "LUMO" if i == homo + 1 else f"LUMO+{i - homo - 1}"


def plot_uvvis(out, fwhm=0.3, save=True):
    out = Path(out)
    states, homo = read_states(out)
    print(f"{out}  (HOMO = orbital {homo})")
    print(f"{'state':>5s}{'E (eV)':>9s}{'nm':>8s}{'f':>9s}   main orbital transitions (weight)")
    for s in states:
        main = ", ".join(f"{label(a, homo)} -> {label(b, homo)} ({w:.2f})" for a, b, w in sorted(s["transitions"], key=lambda t: -t[2])[:2])
        print(f"{s['state']:5d}{s['energy_eV']:9.3f}{s['wavelength_nm']:8.1f}{s['fosc']:9.4f}   {main}")
    e = np.array([s["energy_eV"] for s in states])
    f = np.array([s["fosc"] for s in states])
    x = np.linspace(max(e.min() - 1.5, 0.5), e.max() + 1.5, 1500)
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.plot(x, op.broaden(x, e, f, fwhm), color="#6C4AB6", label=f"broadened, FWHM = {fwhm:g} eV (per eV)")
    ax.vlines(e, 0, f, color="black", lw=1.5, label="oscillator strength f (sticks)")
    ax.plot(e[f < 1e-4], np.zeros((f < 1e-4).sum()), "v", color="grey", label="dark state (f = 0)", clip_on=False)
    ax.set_xlabel("vertical excitation energy (eV)")
    ax.set_ylabel("oscillator strength")
    ax.set_ylim(bottom=0)
    ax.set_xlim(x[0], x[-1])
    top = ax.secondary_xaxis("top", functions=(lambda ev: 1239.84198 / np.maximum(ev, 1e-6), lambda nm: 1239.84198 / np.maximum(nm, 1e-6)))
    top.set_xlabel("wavelength (nm)")
    top.set_xticks([t for t in (100, 120, 150, 200, 250, 300, 400, 600) if x[0] < 1239.84198 / t < x[-1]])
    ax.legend(fontsize=8, title=out.name, title_fontsize=8)
    fig.tight_layout()
    if save:
        with open(out.with_name(out.stem + "_states.csv"), "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["state", "energy_eV", "wavelength_nm", "oscillator_strength", "main_transition", "weight"])
            for s in states:
                a, b, wt = max(s["transitions"], key=lambda t: t[2])
                w.writerow([s["state"], s["energy_eV"], s["wavelength_nm"], s["fosc"], f"{a}a->{b}a", wt])
        for ext in ("png", "pdf"):
            fig.savefig(out.with_name(out.stem + f"_uvvis.{ext}"), dpi=200)
        print(f"Written: {out.with_name(out.stem + '_uvvis.png')} (and .pdf), {out.stem}_states.csv")
    return fig


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output", help="ORCA .out file of a job with a %%tddft block")
    parser.add_argument("--fwhm", type=float, default=0.3, help="Gaussian FWHM in eV (default 0.3)")
    args = parser.parse_args()
    plt.switch_backend("Agg")
    plot_uvvis(args.output, args.fwhm)
