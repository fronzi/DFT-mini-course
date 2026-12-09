#!/usr/bin/env python3
"""Raman spectra from the ORCA frequency jobs of this folder.

Run it inside this folder, after the calculations:

    python plot_raman.py                              # every */*.out here that has a RAMAN SPECTRUM
    python plot_raman.py ../reference/3_vibrations    # stored reference outputs instead
    python plot_raman.py --fwhm 10 --laser 532        # narrower peaks, intensities for a 532 nm laser

For every output it writes <name>_raman.png/.pdf and <name>_raman.csv next to the output.
If both a_water and d_water_diffuse are present it also writes raman_basis_comparison.png/.pdf
(def2-TZVP against def2-TZVPD) in the folder read.

What is plotted
  sticks  Raman activity S_k of each harmonic mode, in A^4/amu (the number ORCA prints)
  curve   sum of unit-area Gaussians of width --fwhm (cm^-1): a plotting choice, not a linewidth
With --laser L (nm) and --temperature T (K) the activities are converted to relative intensities
      I_k  ~  (nu0 - nu_k)^4 / ( nu_k * [1 - exp(-h c nu_k / k T)] ) * S_k ,    nu0 = 1e7 / L  cm^-1
normalized to the strongest mode. This is the standard Stokes formula; only ratios have a meaning.
Frequencies are harmonic. Activities depend strongly on the basis set (see d_water_diffuse).
"""
import argparse
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import orca_parse as op          # parsers and figure style of the lesson

op.apply_style()
HC_OVER_K = 1.438776877          # cm K  (second radiation constant, CODATA 2018)


def read_raman(out):
    """Mode index, wavenumber (cm^-1), activity (A^4/amu), depolarization ratio."""
    text = op.read_output(out)
    table = op.raman_spectrum(text)
    if not table:
        return None
    modes = np.array(sorted(table))
    freq, activity, depol = (np.array([table[k][j] for k in modes]) for j in range(3))
    return modes, freq, activity, depol


def intensity(freq, activity, laser_nm, temperature):
    nu0 = 1e7 / laser_nm
    value = (nu0 - freq) ** 4 / (freq * (1 - np.exp(-HC_OVER_K * freq / temperature))) * activity
    return value / value.max()


def plot_one(out, fwhm, laser, temperature):
    data = read_raman(out)
    if data is None:
        return None
    modes, freq, activity, depol = data
    weights, ylabel = activity, r"Raman activity ($\mathrm{\AA}^4$ amu$^{-1}$)"
    if laser:
        weights, ylabel = intensity(freq, activity, laser, temperature), f"relative Raman intensity ({laser:g} nm, {temperature:g} K)"
    print(f"\n{out}")
    print(f"{'mode':>5s}{'cm-1':>10s}{'activity':>11s}{'depol.':>8s}" + (f"{'rel. int.':>11s}" if laser else ""))
    for k in range(len(modes)):
        print(f"{modes[k]:5d}{freq[k]:10.2f}{activity[k]:11.3f}{depol[k]:8.3f}" + (f"{weights[k]:11.3f}" if laser else ""))

    x = np.linspace(0, max(4000.0, freq.max() + 200), 4001)
    curve = op.broaden(x, freq, weights, fwhm)
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    ax.fill_between(x, curve / curve.max() * weights.max(), color=op.BLUE, alpha=0.18, lw=0)
    ax.plot(x, curve / curve.max() * weights.max(), color=op.BLUE, lw=1.3, label=f"Gaussian broadening, FWHM = {fwhm:g} cm$^{{-1}}$ (scaled to the tallest stick)")
    ax.vlines(freq, 0, weights, color=op.INK, lw=1.6, label="modes (sticks)")
    for f, w in zip(freq, weights):
        if w > 0.03 * weights.max():
            ax.annotate(f"{f:.0f}", (f, w), xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8, color=op.INK)
    ax.set_xlabel("Raman shift (cm$^{-1}$)")
    ax.set_ylabel(ylabel)
    ax.set_xlim(x[0], x[-1])
    ax.set_ylim(0, weights.max() * 1.18)
    ax.set_title(f"{out.stem}: Raman spectrum (harmonic)")
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(out.with_name(out.stem + f"_raman.{ext}"))
    plt.close(fig)
    with open(out.with_name(out.stem + "_raman.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["mode", "wavenumber_cm-1", "Raman_activity_A4_per_amu", "depolarization_ratio"] + (["relative_intensity"] if laser else []))
        for k in range(len(modes)):
            w.writerow([modes[k], freq[k], activity[k], depol[k]] + ([weights[k]] if laser else []))
    print(f"Written: {out.with_name(out.stem + '_raman.png')} (.pdf, .csv)")
    return freq, activity


def compare(folder, results, fwhm):
    """def2-TZVP against def2-TZVPD for water, if both jobs were run."""
    pair = [(label, results.get(key)) for label, key in (("def2-TZVP", "a_water"), ("def2-TZVPD (diffuse functions)", "d_water_diffuse"))]
    if any(r is None for _, r in pair):
        return
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    x = np.linspace(1400, 4200, 3000)
    for (label, (freq, activity)), colour in zip(pair, (op.BLUE, op.RED)):
        ax.plot(x, op.broaden(x, freq, activity, fwhm), color=colour, label=label)
        ax.vlines(freq, 0, 0, color=colour)
    ax.set_xlabel("Raman shift (cm$^{-1}$)")
    ax.set_ylabel(r"Raman activity ($\mathrm{\AA}^4$ amu$^{-1}$ per cm$^{-1}$)")
    ax.set_title("H$_2$O: the Raman spectrum is not converged with def2-TZVP")
    ax.set_ylim(bottom=0)
    ax.legend(fontsize=9, title=f"Gaussian FWHM = {fwhm:g} cm$^{{-1}}$", title_fontsize=8)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(folder / f"raman_basis_comparison.{ext}")
    plt.close(fig)
    print(f"\nWritten: {folder / 'raman_basis_comparison.png'} (.pdf)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", nargs="?", default=str(HERE), help="folder with the job subfolders (default: this folder)")
    parser.add_argument("--fwhm", type=float, default=20.0, help="Gaussian FWHM in cm^-1 (default 20)")
    parser.add_argument("--laser", type=float, default=None, help="laser wavelength in nm: plot relative intensities")
    parser.add_argument("--temperature", type=float, default=298.15, help="temperature in K for --laser (default 298.15)")
    args = parser.parse_args()
    folder = Path(args.folder)
    outputs = sorted(p for p in folder.glob("*/*.out") if "old_" not in str(p))
    results = {}
    for out in outputs:
        done = plot_one(out, args.fwhm, args.laser, args.temperature)
        if done is not None:
            results[out.parent.name] = done
    if not results:
        sys.exit(f"ERROR: no finished frequency job with a RAMAN SPECTRUM in {folder}.\n"
                 "Run the jobs first (bash ../scripts/run.sh a_water/water_freq.inp ...),\n"
                 "or plot the stored outputs:  python plot_raman.py ../reference/3_vibrations")
    compare(folder, results, args.fwhm)
