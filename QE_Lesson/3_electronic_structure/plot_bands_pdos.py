#!/usr/bin/env python3
"""Band structure and projected DOS of silicon, side by side on the same energy axis.

Run it inside this folder, after the six steps of  bash ../scripts/electronic.sh :

    python plot_bands_pdos.py                                  # reads ./bands and ./pdos
    python plot_bands_pdos.py ../reference/runs/3_electronic_structure

Files read:
    bands/scf/pw.out            highest occupied level = energy zero of both panels
    bands/path/si.bands.gnu     bands along L - Gamma - X - W (written by bands.x)
    pdos/nscf/si.pdos_atm#*     projected DOS on Si s and p (written by projwfc.x), 10x10x10 grid
Energy zero: valence-band maximum of the bands-branch SCF (8x8x8 grid).
pDOS: sum over the two Si atoms, states per eV per cell, both spins, Gaussian broadening 0.01 Ry.
The band path shows the dispersion; the uniform grid gives the integration weights of the DOS.
Writes si_bands_pdos.png/.pdf, si_bands.csv and si_pdos.csv in the folder read.
"""
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BLUE, RED, GREEN, GREY, INK = "#1B6CA8", "#C8372D", "#2E8B57", "#6B7780", "#1D2B36"
plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 10, "axes.titlesize": 11, "axes.titleweight": "bold", "axes.labelsize": 10.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#8A96A0",
    "lines.linewidth": 1.6, "legend.frameon": False,
    "savefig.dpi": 220, "savefig.bbox": "tight", "mathtext.fontset": "dejavusans"})
LABELS = ["L", "Γ", "X", "W"]          # the K_POINTS crystal_b path of bands/path/pw.in
POINTS_PER_SEGMENT = 20


def need(path):
    if not path.is_file():
        sys.exit(f"ERROR: {path} not found. Run  bash ../scripts/electronic.sh  first,\n"
                 f"or plot the stored outputs:  python {Path(__file__).name} ../reference/runs/3_electronic_structure")
    return path


def main(base):
    for out in ("bands/scf/pw.out", "bands/path/pw.out", "bands/path/post.out", "pdos/scf/pw.out", "pdos/nscf/pw.out", "pdos/nscf/post.out"):
        if "JOB DONE." not in need(base / out).read_text(errors="replace"):
            sys.exit(f"ERROR: {base / out} did not finish.")
    scf = (base / "bands/scf/pw.out").read_text()
    vbm = float(re.findall(r"highest occupied level \(ev\):\s*(-?\d+\.\d+)", scf)[-1])

    # ---- bands: blocks separated by blank lines, columns = path length, energy (eV)
    blocks = [np.loadtxt(b.splitlines()) for b in need(base / "bands/path/si.bands.gnu").read_text().strip().split("\n\n")]
    kpath = blocks[0][:, 0]
    bands = np.array([b[:, 1] for b in blocks]) - vbm
    ticks = kpath[[POINTS_PER_SEGMENT * i for i in range(len(LABELS))]]
    occupied = bands[:4]
    cbm = bands[4:].min()
    print(f"Energy zero = valence-band maximum of the SCF = {vbm:.4f} eV")
    print(f"Top of the valence bands on the path    : {occupied.max():+.4f} eV")
    print(f"Bottom of the conduction bands on path  : {cbm:+.4f} eV  (Kohn-Sham gap on this path: {cbm - occupied.max():.4f} eV)")
    print("The conduction-band minimum of Si lies between Gamma and X: this path samples it.")

    # ---- pDOS: column 1 = energy (eV), column 2 = local DOS; sum the files of equal orbital
    pdos = {}
    for orbital in ("s", "p"):
        files = sorted((base / "pdos/nscf").glob(f"si.pdos_atm#*({orbital})"))
        if not files:
            sys.exit(f"ERROR: no si.pdos_atm#*({orbital}) files in {base / 'pdos/nscf'}")
        data = [np.loadtxt(f) for f in files]
        energy = data[0][:, 0] - vbm
        pdos[orbital] = sum(d[:, 1] for d in data)
    total = np.loadtxt(need(base / "pdos/nscf/si.pdos_tot"))[:, 1]

    fig, (ax_b, ax_d) = plt.subplots(1, 2, figsize=(9.5, 5), sharey=True, gridspec_kw=dict(width_ratios=[2.2, 1], wspace=0.06))
    for k, band in enumerate(bands):
        ax_b.plot(kpath, band, color=BLUE if k < 4 else RED)
    for x in ticks:
        ax_b.axvline(x, color="#C9D1D8", lw=0.8)
    ax_b.axhline(0, color=GREY, ls=":", lw=1)
    ax_b.set_xticks(ticks, LABELS)
    ax_b.set_xlim(kpath[0], kpath[-1])
    ax_b.set_ylim(-13, 8)
    ax_b.set_ylabel("E − E(valence-band maximum)  (eV)")
    ax_b.set_title("Bands (blue occupied, red empty)")
    ax_d.plot(total, energy, color="black", lw=1.2, label="total")
    ax_d.plot(pdos["s"], energy, color=GREEN, label="Si s")
    ax_d.plot(pdos["p"], energy, color="#E07A1F", label="Si p")
    ax_d.axhline(0, color=GREY, ls=":", lw=1)
    ax_d.set_xlim(left=0)
    ax_d.set_xlabel("DOS (states per eV per cell)")
    ax_d.set_title("Projected DOS")
    ax_d.legend(fontsize=9)
    tag = "   (stored reference outputs)" if "reference" in base.resolve().parts else ""
    fig.suptitle(f"Si, PBE, ecutwfc/ecutrho = 60/480 Ry{tag}", fontsize=10, color=INK)
    for ext in ("png", "pdf"):
        fig.savefig(base / f"si_bands_pdos.{ext}")
    np.savetxt(base / "si_bands.csv", np.column_stack([kpath, bands.T]), delimiter=",",
               header="path_length_2pi_over_a," + ",".join(f"band_{i + 1}_eV_vs_VBM" for i in range(len(bands))))
    np.savetxt(base / "si_pdos.csv", np.column_stack([energy, total, pdos["s"], pdos["p"]]), delimiter=",",
               header="E_eV_vs_VBM,total_DOS,Si_s,Si_p  (states per eV per cell)")
    print(f"Written: {base}/si_bands_pdos.png  .pdf  si_bands.csv  si_pdos.csv")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent)
