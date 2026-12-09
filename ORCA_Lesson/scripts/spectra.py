#!/usr/bin/env python3
"""Part 3 - vibrational density of states (vDOS), IR and Raman spectra.

    python3 scripts/spectra.py 3_vibrations/a_water/water_freq.out
    python3 scripts/spectra.py 3_vibrations/c_benzene/benzene_freq.out --fwhm 15

Each harmonic mode is a stick at its wavenumber. The sticks are broadened with
unit-area Gaussians (full width at half maximum --fwhm, default 20 cm^-1):
    vDOS(w)  = sum_k           g(w - w_k)    integral = number of modes
    IR(w)    = sum_k I_k       g(w - w_k)    I_k = IR intensity, km/mol
    Raman(w) = sum_k A_k       g(w - w_k)    A_k = Raman activity, A^4/amu
The broadening is only a plotting choice. It is NOT a physical linewidth.
Writes <name>_modes.csv and <name>_spectra.png / .pdf next to the output.
"""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import orca_parse as op

op.apply_style()


def read_modes(out):
    """Return arrays: mode index, wavenumber, IR intensity, Raman activity (vibrations only)."""
    text = op.read_output(out)
    ir, raman = op.ir_spectrum(text), op.raman_spectrum(text)
    all_freqs = op.frequencies(text)
    if len(all_freqs) == 0:
        raise SystemExit(f"ERROR: no VIBRATIONAL FREQUENCIES in {out}. Is 'Freq' in the input?")
    # ORCA lists the 5 or 6 translations/rotations first, as exact zeros
    modes = np.array([k for k, f in enumerate(all_freqs) if f != 0.0])
    freq = all_freqs[modes]
    ir_int = np.array([ir.get(k, (0, 0.0))[1] for k in modes])
    activity = np.array([raman.get(k, (0, np.nan, 0))[1] for k in modes])
    return modes, freq, ir_int, activity


def plot_spectra(out, fwhm=20.0, save=True):
    out = Path(out)
    modes, freq, ir_int, activity = read_modes(out)
    n_imag = int((freq < 0).sum())
    print(f"{out}: {len(freq)} vibrational modes, {n_imag} imaginary")
    print(f"{'mode':>5s}{'freq (cm-1)':>13s}{'IR (km/mol)':>13s}{'Raman (A^4/amu)':>17s}")
    for row in zip(modes, freq, ir_int, activity):
        print(f"{row[0]:5d}{row[1]:13.2f}{row[2]:13.2f}{row[3]:17.3f}")

    x = np.linspace(0, max(4000.0, freq.max() + 200), 4001)
    panels = [("vDOS (modes per cm$^{-1}$)", np.ones_like(freq), "#444444"),
              ("IR intensity (km mol$^{-1}$ per cm$^{-1}$)", ir_int, "#C8372D")]
    if not np.isnan(activity).all():
        panels.append((r"Raman activity ($\mathrm{\AA}^4$ amu$^{-1}$ per cm$^{-1}$)", activity, "#1B6CA8"))
    fig, axes = plt.subplots(len(panels), 1, figsize=(7.5, 2.3 * len(panels)), sharex=True)
    for ax, (label, weights, color) in zip(axes, panels):
        curve = op.broaden(x, freq, weights, fwhm)
        ax.plot(x, curve, color=color)
        ax.fill_between(x, curve, color=color, alpha=0.15)
        # sticks: same height scale as a single isolated broadened line
        peak = 1.0 / (fwhm / (2 * np.sqrt(2 * np.log(2))) * np.sqrt(2 * np.pi))
        ax.vlines(freq, 0, weights * peak, color=color, lw=0.8)
        ax.set_ylabel(label, fontsize=8)
        ax.set_ylim(bottom=0)
    axes[0].set_title(f"{out.name}: harmonic modes, Gaussian broadening FWHM = {fwhm:g} cm$^{{-1}}$", fontsize=10)
    axes[-1].set_xlabel("wavenumber (cm$^{-1}$)")
    axes[-1].set_xlim(x[0], x[-1])
    fig.tight_layout()
    if save:
        with open(out.with_name(out.stem + "_modes.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["mode", "wavenumber_cm-1", "IR_intensity_km_per_mol", "Raman_activity_A4_per_amu"])
            w.writerows(zip(modes, freq, ir_int, activity))
        for ext in ("png", "pdf"):
            fig.savefig(out.with_name(out.stem + f"_spectra.{ext}"), dpi=200)
        print(f"Written: {out.with_name(out.stem + '_spectra.png')} (and .pdf), {out.stem}_modes.csv")
    return fig


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output", help="ORCA .out file of a Freq job")
    parser.add_argument("--fwhm", type=float, default=20.0, help="Gaussian FWHM in cm^-1 (default 20)")
    args = parser.parse_args()
    plt.switch_backend("Agg")
    plot_spectra(args.output, args.fwhm)
