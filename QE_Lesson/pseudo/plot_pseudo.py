#!/usr/bin/env python3
"""Plot what is inside a Quantum ESPRESSO pseudopotential file (UPF, version 2).

Run it inside this folder:

    python plot_pseudo.py                               # every *.UPF in this folder
    python plot_pseudo.py Si.pbe-n-rrkjus_psl.1.0.0.UPF # one file
    python plot_pseudo.py --rmax 5                      # radial range in bohr (default 4)

For each file it writes ../figures/pseudo_<element>.png/.pdf with four panels:

  1. Local potential V_loc(r), in Ry, against the bare Coulomb potential of the ion, -2 Z_val / r
     (in Rydberg units e^2 = 2). Beyond the core radius the two coincide; inside, the
     pseudopotential stays finite. For PAW files the all-electron potential is also drawn.
  2. Valence wavefunctions r*R(r): pseudo (solid) and, when the file contains them,
     all-electron (dashed). The pseudo-wavefunction has no nodes and no fast wiggles near
     the nucleus: this is why a moderate plane-wave cutoff is enough.
  3. Projectors beta_i(r) of the non-local part: they are zero outside the core radius.
  4. Charge: valence density 4 pi r^2 rho(r) of the atom and, if present, the smooth core
     charge used for the non-linear core correction.

It also prints the header (type, functional, valence charge, suggested cutoffs) and checks that
the valence density integrates to Z_val. Nothing is computed here: the script only reads the file.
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
COLOURS = ["#1B6CA8", "#C8372D", "#2E8B57", "#E07A1F", "#6C4AB6", "#6B7780"]
INK, GREY = "#1D2B36", "#6B7780"
plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 10, "axes.titlesize": 11, "axes.titleweight": "bold", "axes.labelsize": 10.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#8A96A0",
    "axes.grid": True, "grid.color": "#E3E8EC", "axes.axisbelow": True,
    "lines.linewidth": 1.7, "legend.frameon": False, "legend.fontsize": 8.5,
    "savefig.dpi": 220, "savefig.bbox": "tight", "mathtext.fontset": "dejavusans"})
trapezoid = getattr(np, "trapezoid", None) or np.trapz


def block(text, tag):
    """(attributes, numbers) of the first <tag ...> ... </tag> block, or (None, None)."""
    m = re.search(rf"<{re.escape(tag)}(?=[\s>])([^>]*)>(.*?)</{re.escape(tag)}>", text, re.S)
    if m is None:
        return None, None
    attributes = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
    body = re.sub(r"<[^>]+>.*", "", m.group(2), flags=re.S) if "<" in m.group(2) else m.group(2)
    return attributes, np.array(body.split(), dtype=float)


def numbered(text, stem):
    """All blocks <stem.1>, <stem.2>, ... as a list of (attributes, numbers)."""
    found = []
    for n in sorted({int(i) for i in re.findall(rf"<{re.escape(stem)}\.(\d+)[\s>]", text)}):
        found.append(block(text, f"{stem}.{n}"))
    return found


def plot_upf(path, rmax):
    text = path.read_text(errors="replace")
    header = dict(re.findall(r'(\w+)="([^"]*)"', re.search(r"<PP_HEADER(.*?)/>", text, re.S).group(1)))
    element, kind, zval = header["element"].strip(), header["pseudo_type"], float(header["z_valence"])
    functional = " ".join(header.get("functional", "?").split())
    if functional == "SLA PW PBX PBC":                 # the same functional written with its four components
        functional = "PBE"
    _, r = block(text, "PP_R")
    _, vloc = block(text, "PP_LOCAL")
    _, rho = block(text, "PP_RHOATOM")
    _, core = block(text, "PP_NLCC")
    _, v_ae = block(text, "PP_AE_VLOC")
    betas, chis = numbered(text, "PP_BETA"), numbered(text, "PP_CHI")
    # all-electron and pseudo partial waves: PAW files have PP_AEWFC.n / PP_PSWFC.n,
    # ultrasoft files of PSLibrary keep them in the GIPAW section
    pairs = []
    for (a, ae), (_, ps) in zip(numbered(text, "PP_AEWFC"), numbered(text, "PP_PSWFC")):
        if a["label"] not in [p[0] for p in pairs]:
            pairs.append((a["label"], ae, ps))
    if not pairs:
        for m in re.finditer(r'<PP_GIPAW_ORBITAL\.\d+[^>]*label="(\w+)"[^>]*>(.*?)</PP_GIPAW_ORBITAL\.\d+>', text, re.S):
            ae = np.array(re.search(r"<PP_GIPAW_WFS_AE[^>]*>(.*?)</PP_GIPAW_WFS_AE>", m.group(2), re.S).group(1).split(), dtype=float)
            ps = np.array(re.search(r"<PP_GIPAW_WFS_PS[^>]*>(.*?)</PP_GIPAW_WFS_PS>", m.group(2), re.S).group(1).split(), dtype=float)
            pairs.append((m.group(1), ae, ps))
    rc = max(float(a.get("cutoff_radius", 0)) for a, _ in betas) if betas else None

    print(f"\n{path.name}")
    print(f"  element {element}, type {kind}, functional {functional}, valence charge {zval:g}")
    print(f"  suggested cutoffs (from the header): ecutwfc >= {float(header['wfc_cutoff']):.0f} Ry, ecutrho >= {float(header['rho_cutoff']):.0f} Ry")
    print(f"  radial mesh: {len(r)} points up to {r[-1]:.1f} bohr; {len(betas)} projectors, {len(chis)} atomic wavefunctions")
    print(f"  integral of the valence density = {trapezoid(rho, r):.4f} electrons (expected {zval:g})")

    keep = (r > 1e-3) & (r <= rmax)
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 7))
    (a, b), (c, d) = axes

    a.plot(r[keep], vloc[keep], color=COLOURS[0], label="local pseudopotential")
    a.plot(r[keep], -2 * zval / r[keep], color=INK, ls=":", label=f"−2 Z$_{{val}}$/r   (Z$_{{val}}$ = {zval:g})")
    if v_ae is not None:
        a.plot(r[keep], v_ae[keep], color=COLOURS[1], ls="--", lw=1.2, label="all-electron potential (screened)")
    a.set_ylim(min(vloc[keep].min() * 1.6, -2 * zval / 0.5), 1)
    a.set_ylabel("potential (Ry)")
    a.set_title("1. Local potential")

    for k, (label, ae, ps) in enumerate(pairs):
        b.plot(r[keep], ps[keep], color=COLOURS[k % 6], label=f"{label} pseudo")
        b.plot(r[keep], ae[keep], color=COLOURS[k % 6], ls="--", lw=1.1, label=f"{label} all-electron")
    if not pairs:
        for k, (att, chi) in enumerate(chis):
            b.plot(r[keep], chi[keep], color=COLOURS[k % 6], label=f"{att['label']} pseudo")
    b.axhline(0, color=GREY, lw=0.6)
    b.set_ylabel(r"$r\,R(r)$  (bohr$^{-1/2}$)")
    b.set_title("2. Valence wavefunctions")

    for k, (att, beta) in enumerate(betas):
        n = min(len(beta), len(r))
        sel = keep[:n]
        c.plot(r[:n][sel], beta[:n][sel], color=COLOURS[int(att["angular_momentum"]) % 6],
               ls="-" if k % 2 == 0 else "--", label=f"{att['label']} (l = {att['angular_momentum']})")
    c.axhline(0, color=GREY, lw=0.6)
    c.set_ylabel(r"projector $\beta(r)$")
    c.set_title("3. Non-local projectors")

    d.plot(r[keep], rho[keep], color=COLOURS[0], label=r"valence, $4\pi r^2\rho(r)$")
    if core is not None:
        d.plot(r[keep], 4 * np.pi * r[keep] ** 2 * core[keep], color=COLOURS[3], ls="--", label=r"smooth core charge, $4\pi r^2\rho_c(r)$")
    d.set_ylabel("electrons per bohr")
    d.set_title("4. Charge of the atom")

    for ax in (a, b, c, d):
        if rc:
            ax.axvline(rc, color=GREY, lw=0.9, ls="-.")
        ax.set_xlabel("r (bohr)")
        ax.set_xlim(0, rmax)
        ax.legend()
    if rc:
        a.text(rc, a.get_ylim()[0], f"  core radius {rc:g} bohr", color=GREY, fontsize=8, va="bottom")
    fig.suptitle(f"{element}: {kind} pseudopotential, {functional}, Z$_{{val}}$ = {zval:g}   ({path.name})",
                 fontsize=10.5, color=INK)
    fig.tight_layout()
    out = HERE.parent / "figures" / f"pseudo_{element}"
    for ext in ("png", "pdf"):
        fig.savefig(out.with_suffix(f".{ext}"))
    plt.close(fig)
    print(f"  Written: {out}.png (.pdf)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="*", help="UPF files (default: all *.UPF in this folder)")
    parser.add_argument("--rmax", type=float, default=4.0, help="largest radius shown, bohr (default 4)")
    args = parser.parse_args()
    files = [Path(f) for f in args.files] or sorted(HERE.glob("*.UPF"))
    if not files:
        sys.exit(f"ERROR: no UPF file found in {HERE}")
    for f in files:
        if not f.is_file():
            sys.exit(f"ERROR: {f} not found")
        plot_upf(f, args.rmax)
