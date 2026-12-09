#!/usr/bin/env python3
"""UV/Vis absorption spectra from the TDDFT jobs of this folder.

Run it inside this folder, after the calculations:

    python plot_uvvis.py                        # every */*.out here that has excited states
    python plot_uvvis.py ../reference/5_tddft   # stored reference outputs instead
    python plot_uvvis.py --fwhm 0.4 --nm        # wider peaks, wavelength axis

For every output it writes <name>_uvvis.png/.pdf and <name>_states.csv next to the output.
If more than one job is found it also writes uvvis_comparison.png/.pdf in the folder read
(here: Tamm-Dancoff approximation against full TDDFT).

What is plotted
  sticks  oscillator strength f of each excited state (no unit); f = 0 is a dark state
  curve   sum of unit-area Gaussians of width --fwhm (eV): a plotting choice, not a linewidth
Excitations are vertical (ground-state geometry). The table also gives the main orbital
transition of each state (HOMO, LUMO, HOMO-1, ...).
"""
import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import orca_parse as op          # parsers and figure style of the lesson
from uvvis import label, plot_uvvis, read_states

EV_NM = 1239.84198               # E (eV) * wavelength (nm)


def compare(folder, jobs, fwhm, use_nm):
    e_all = np.concatenate([[s["energy_eV"] for s in states] for _, states in jobs])
    x = np.linspace(max(e_all.min() - 1.5, 0.5), e_all.max() + 1.5, 2000)
    fig, ax = plt.subplots(figsize=(7.5, 3.9))
    for (name, states), colour in zip(jobs, (op.BLUE, op.RED, op.GREEN, op.ORANGE)):
        e = np.array([s["energy_eV"] for s in states])
        f = np.array([s["fosc"] for s in states])
        xx, ee = (EV_NM / x, EV_NM / e) if use_nm else (x, e)
        ax.plot(xx, op.broaden(x, e, f, fwhm), color=colour, label=name)
        ax.vlines(ee, 0, f, color=colour, lw=1.4)
        ax.plot(ee[f < 1e-4], np.zeros((f < 1e-4).sum()), "v", color=colour, ms=5, clip_on=False)
    ax.set_xlabel("wavelength (nm)" if use_nm else "vertical excitation energy (eV)")
    ax.set_ylabel("oscillator strength (sticks); broadened curve per eV")
    ax.set_ylim(bottom=0)
    ax.set_title("UV/Vis absorption: comparison of the TDDFT jobs")
    ax.legend(fontsize=9, title=f"Gaussian FWHM = {fwhm:g} eV;  triangle = dark state", title_fontsize=8)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(folder / f"uvvis_comparison.{ext}")
    plt.close(fig)
    print(f"\nWritten: {folder / 'uvvis_comparison.png'} (.pdf)")
    # shift of each state between the first two jobs
    (n1, s1), (n2, s2) = jobs[0], jobs[1]
    print(f"\n{'state':>5s}{n1[:22]:>24s}{n2[:22]:>24s}{'difference (eV)':>17s}")
    for a, b in zip(s1, s2):
        print(f"{a['state']:5d}{a['energy_eV']:18.3f} eV   {b['energy_eV']:18.3f} eV   {b['energy_eV'] - a['energy_eV']:14.3f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", nargs="?", default=str(HERE), help="folder with the job subfolders (default: this folder)")
    parser.add_argument("--fwhm", type=float, default=0.3, help="Gaussian FWHM in eV (default 0.3)")
    parser.add_argument("--nm", action="store_true", help="wavelength axis in the comparison figure")
    args = parser.parse_args()
    folder = Path(args.folder)
    jobs = []
    for out in sorted(p for p in folder.glob("*/*.out") if "old_" not in str(p)):
        if "EXCITED STATES" not in out.read_text(errors="replace"):
            continue
        fig = plot_uvvis(out, args.fwhm)             # table on screen + <name>_uvvis.png/.pdf + <name>_states.csv
        plt.close(fig)
        jobs.append((out.parent.name, read_states(out)[0]))
    if not jobs:
        sys.exit(f"ERROR: no finished TDDFT job in {folder}.\n"
                 "Run the jobs first (bash ../scripts/run.sh a_formaldehyde_tda/formaldehyde_tddft.inp ...),\n"
                 "or plot the stored outputs:  python plot_uvvis.py ../reference/5_tddft")
    if len(jobs) > 1:
        compare(folder, jobs, args.fwhm, args.nm)
