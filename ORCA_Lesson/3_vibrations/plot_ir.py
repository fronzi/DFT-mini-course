#!/usr/bin/env python3
"""Infrared (IR) spectra from the ORCA frequency jobs of this folder.

Run it inside this folder, after the calculations:

    python plot_ir.py                              # every */*.out here that has an IR SPECTRUM
    python plot_ir.py ../reference/3_vibrations    # stored reference outputs instead
    python plot_ir.py --fwhm 10                    # narrower peaks
    python plot_ir.py --transmittance              # peaks pointing down, as in a measured spectrum

For every output it writes <name>_ir.png/.pdf and <name>_ir.csv next to the output.
If both a_water and d_water_diffuse are present it also writes ir_basis_comparison.png/.pdf
(def2-TZVP against def2-TZVPD) in the folder read.

What is plotted
  sticks  IR intensity of each harmonic mode, in km/mol (column "Int" of the ORCA table)
  curve   sum of unit-area Gaussians of width --fwhm (cm^-1): a plotting choice, not a linewidth
With --transmittance the curve is drawn as 1 - (curve / highest peak), so the strongest band
reaches zero. It is only a change of presentation: no concentration or path length is assumed.
A mode appears in IR only if the vibration changes the dipole moment. Frequencies are harmonic.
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


def read_ir(out):
    """Mode index, wavenumber (cm^-1), IR intensity (km/mol) of every vibration (silent modes included)."""
    text = op.read_output(out)
    table = op.ir_spectrum(text)
    all_freqs = op.frequencies(text)
    if not table or len(all_freqs) == 0:
        return None
    modes = np.array([k for k, f in enumerate(all_freqs) if f != 0.0])
    freq = all_freqs[modes]
    intensity = np.array([table.get(k, (0.0, 0.0))[1] for k in modes])
    return modes, freq, intensity


def plot_one(out, fwhm, transmittance):
    data = read_ir(out)
    if data is None:
        return None
    modes, freq, intensity = data
    print(f"\n{out}")
    print(f"{'mode':>5s}{'cm-1':>10s}{'IR (km/mol)':>13s}")
    for k in range(len(modes)):
        print(f"{modes[k]:5d}{freq[k]:10.2f}{intensity[k]:13.2f}" + ("   (not IR active)" if intensity[k] < 0.01 else ""))

    x = np.linspace(0, max(4000.0, freq.max() + 200), 4001)
    curve = op.broaden(x, freq, intensity, fwhm)
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    if transmittance:
        y = 1 - curve / curve.max()
        ax.plot(x, y, color=op.RED, lw=1.4)
        ax.fill_between(x, y, 1, color=op.RED, alpha=0.15, lw=0)
        ax.set_ylabel("1 − absorption / strongest band")
        ax.set_ylim(-0.05, 1.08)
        labelled = []
        for f, w in sorted(zip(freq, intensity), key=lambda t: -t[1]):      # strongest bands first
            if w > 0.03 * intensity.max() and all(abs(f - g) > 0.045 * x[-1] for g in labelled):
                ax.annotate(f"{f:.0f}", (f, 1.0), xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8, color=op.INK)
                labelled.append(f)
    else:
        scaled = curve / curve.max() * intensity.max()
        ax.fill_between(x, scaled, color=op.RED, alpha=0.18, lw=0)
        ax.plot(x, scaled, color=op.RED, lw=1.3, label=f"Gaussian broadening, FWHM = {fwhm:g} cm$^{{-1}}$ (scaled to the tallest stick)")
        ax.vlines(freq, 0, intensity, color=op.INK, lw=1.6, label="modes (sticks)")
        labelled = []
        for f, w in sorted(zip(freq, intensity), key=lambda t: -t[1]):   # one label per band, strongest first
            if w > 0.03 * intensity.max() and all(abs(f - g) > 0.045 * x[-1] for g in labelled):
                top = scaled[np.abs(x - f) < fwhm].max()
                ax.annotate(f"{f:.0f}", (f, max(top, w)), xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8, color=op.INK)
                labelled.append(f)
        ax.set_ylabel("IR intensity (km mol$^{-1}$)")
        ax.set_ylim(0, scaled.max() * 1.15)
        ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
    ax.set_xlabel("wavenumber (cm$^{-1}$)")
    ax.set_xlim(x[-1], x[0])                      # IR spectra are drawn with wavenumber decreasing to the right
    ax.set_title(f"{out.stem}: IR spectrum (harmonic)")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(out.with_name(out.stem + f"_ir.{ext}"))
    plt.close(fig)
    with open(out.with_name(out.stem + "_ir.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["mode", "wavenumber_cm-1", "IR_intensity_km_per_mol"])
        w.writerows(zip(modes, freq, intensity))
    print(f"Written: {out.with_name(out.stem + '_ir.png')} (.pdf, .csv)")
    return freq, intensity


def compare(folder, results, fwhm):
    """def2-TZVP against def2-TZVPD for water, if both jobs were run."""
    pair = [(label, results.get(key)) for label, key in (("def2-TZVP", "a_water"), ("def2-TZVPD (diffuse functions)", "d_water_diffuse"))]
    if any(r is None for _, r in pair):
        return
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    x = np.linspace(1400, 4200, 3000)
    for (label, (freq, intensity)), colour in zip(pair, (op.BLUE, op.RED)):
        ax.plot(x, op.broaden(x, freq, intensity, fwhm), color=colour, label=label)
    ax.set_xlabel("wavenumber (cm$^{-1}$)")
    ax.set_ylabel("IR intensity (km mol$^{-1}$ per cm$^{-1}$)")
    ax.set_xlim(x[-1], x[0])
    ax.set_ylim(bottom=0)
    ax.set_title("H$_2$O: IR spectrum with two basis sets")
    ax.legend(fontsize=9, title=f"Gaussian FWHM = {fwhm:g} cm$^{{-1}}$", title_fontsize=8)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(folder / f"ir_basis_comparison.{ext}")
    plt.close(fig)
    print(f"\nWritten: {folder / 'ir_basis_comparison.png'} (.pdf)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", nargs="?", default=str(HERE), help="folder with the job subfolders (default: this folder)")
    parser.add_argument("--fwhm", type=float, default=20.0, help="Gaussian FWHM in cm^-1 (default 20)")
    parser.add_argument("--transmittance", action="store_true", help="draw the bands pointing down")
    args = parser.parse_args()
    folder = Path(args.folder)
    results = {}
    for out in sorted(p for p in folder.glob("*/*.out") if "old_" not in str(p)):
        done = plot_one(out, args.fwhm, args.transmittance)
        if done is not None:
            results[out.parent.name] = done
    if not results:
        sys.exit(f"ERROR: no finished frequency job with an IR SPECTRUM in {folder}.\n"
                 "Run the jobs first (bash ../scripts/run.sh a_water/water_freq.inp ...),\n"
                 "or plot the stored outputs:  python plot_ir.py ../reference/3_vibrations")
    compare(folder, results, args.fwhm)
