#!/usr/bin/env python3
"""Pictures of Gaussian basis sets, from the exponents printed by ORCA ('! PrintBasis').

    python3 scripts/plot_basis.py                      # uses reference/extra_basis_notes/
    python3 scripts/plot_basis.py --element H

Reads the block 'BASIS SET IN INPUT FORMAT' of three outputs (def2-SVP, def2-TZVP,
def2-QZVP) and draws, for one element:
  basis_<El>_radial.png      every contracted radial function r*R(r), one panel per basis set
  basis_<El>_contraction.png how the O 1s-like contracted function is built from its primitives,
                             and why one Gaussian is not enough near the nucleus
Radial functions are normalized: integral of [r R(r)]^2 dr = 1. r in bohr.
Figures are written to figures/ (PNG and PDF).
"""
import argparse
import math
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import orca_parse as op

op.apply_style()

trapezoid = getattr(np, "trapezoid", None) or np.trapz      # name changed in NumPy 2

ROOT = Path(__file__).resolve().parent.parent
SOURCES = {"def2-SVP": "reference/extra_basis_notes/print_basis_def2-SVP/water_printbasis.out",
           "def2-TZVP": "reference/extra_basis_notes/print_basis/water_printbasis.out",
           "def2-QZVP": "reference/extra_basis_notes/print_basis_def2-QZVP/water_printbasis.out"}
L_OF = dict(S=0, P=1, D=2, F=3, G=4)
COLOR = {0: "#1B6CA8", 1: "#C8372D", 2: "#2E8B57", 3: "#E07A1F", 4: "#6C4AB6"}


def read_basis(path, element):
    """Return list of shells: (l, exponents, coefficients) for one element."""
    text = Path(path).read_text()
    start = text.index("BASIS SET IN INPUT FORMAT")
    block = re.search(rf"NewGTO {element}\s*\n(.*?)\n\s*end;", text[start:], re.S)
    if block is None:
        raise SystemExit(f"ERROR: element {element} not found in {path}")
    shells, lines, k = [], block.group(1).splitlines(), 0
    while k < len(lines):
        letter, n = lines[k].split()
        rows = [lines[k + 1 + i].split() for i in range(int(n))]
        shells.append((L_OF[letter], np.array([float(r[1]) for r in rows]), np.array([float(r[2]) for r in rows])))
        k += 1 + int(n)
    return shells


def primitive(r, alpha, l):
    """Normalized radial primitive R(r) = N r^l exp(-alpha r^2), with integral R^2 r^2 dr = 1."""
    norm = math.sqrt(2 * (2 * alpha) ** (l + 1.5) / math.gamma(l + 1.5))
    return norm * r ** l * np.exp(-alpha * r ** 2)


def contracted(r, l, exps, coefs):
    """Contracted radial function, renormalized numerically."""
    R = sum(c * primitive(r, a, l) for a, c in zip(exps, coefs))
    R = R * np.sign(trapezoid(r * R, r))                 # overall sign is arbitrary: draw it positive
    return R / math.sqrt(trapezoid((r * R) ** 2, r))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--element", default="O")
    el = parser.parse_args().element
    out_dir = ROOT / "figures"
    out_dir.mkdir(exist_ok=True)
    r = np.linspace(1e-4, 8, 4000)
    basis = {name: read_basis(ROOT / path, el) for name, path in SOURCES.items()}

    # ---- figure 1: all contracted radial functions of the three basis sets
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.9), sharey=True)
    for ax, (name, shells) in zip(axes, basis.items()):
        n_funcs = sum(2 * l + 1 for l, _, _ in shells)
        for l, exps, coefs in shells:
            ax.plot(r, r * contracted(r, l, exps, coefs), color=COLOR[l], lw=1.1,
                    ls="-" if len(exps) > 1 else "--")
        count = "".join(f"{sum(1 for s in shells if s[0] == l)}{'spdfg'[l]}" for l in range(5) if any(s[0] == l for s in shells))
        ax.set_title(f"{el}, {name}: [{count}] = {n_funcs} functions", fontsize=10)
        ax.set_xlabel("r (bohr)")
        ax.set_xlim(0, 6)
        ax.axhline(0, color="black", lw=0.4)
    axes[0].set_ylabel(r"$r\,R(r)$ (bohr$^{-1/2}$)")
    handles = [plt.Line2D([], [], color=COLOR[l], label=f"{'spdfg'[l]} shells") for l in range(5)]
    handles += [plt.Line2D([], [], color="grey", ls="-", label="contracted (several primitives)"),
                plt.Line2D([], [], color="grey", ls="--", label="single primitive")]
    axes[2].legend(handles=handles, fontsize=7, loc="upper right")
    fig.suptitle("Radial basis functions (exponents printed by ORCA 6.1.1 with '! PrintBasis')", fontsize=10)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(out_dir / f"basis_{el}_radial.{ext}", dpi=200)

    # ---- figure 2: one contracted function and its primitives (first s shell of def2-TZVP)
    l, exps, coefs = basis["def2-TZVP"][0]
    rr = np.linspace(1e-5, 1.2, 3000)
    full = sum(c * primitive(rr, a, l) for a, c in zip(exps, coefs))
    scale = 1 / math.sqrt(trapezoid((rr * full) ** 2, rr))
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.9))
    for k, (alpha, c) in enumerate(zip(exps, coefs)):
        a.plot(rr, scale * c * primitive(rr, alpha, l), lw=0.9, label=rf"$\alpha$ = {alpha:.1f}")
    a.plot(rr, scale * full, color="black", lw=2, label="sum = contracted function")
    a.set_xlim(0, 0.5)
    a.set_xlabel("r (bohr)")
    a.set_ylabel(r"$R(r)$ (bohr$^{-3/2}$)")
    a.set_title(f"{el}, def2-TZVP: first s function = {len(exps)} primitives", fontsize=10)
    a.legend(fontsize=7, title=r"primitive exponents (bohr$^{-2}$)", title_fontsize=7)
    # right: compare with a 1s Slater function of the same <r>, to show cusp and tail
    mean_r = trapezoid(rr ** 3 * (scale * full) ** 2, rr)
    zeta = 1.5 / mean_r                                    # 1s Slater: <r> = 3 / (2 zeta)
    slater = 2 * zeta ** 1.5 * np.exp(-zeta * rr)
    best_single = primitive(rr, 2 / (math.pi * mean_r ** 2), 0)   # 1s Gaussian: <r> = sqrt(2/(pi alpha))
    b.semilogy(rr, slater, color="#C8372D", label=rf"Slater $e^{{-\zeta r}}$, $\zeta$ = {zeta:.2f} (same $\langle r\rangle$)")
    b.semilogy(rr, scale * full, color="black", lw=2, label=f"contracted, {len(exps)} Gaussians")
    b.semilogy(rr, best_single, color="#1B6CA8", ls="--", label=r"one Gaussian (same $\langle r\rangle$)")
    b.set_xlim(0, 1.0)
    b.set_ylim(1e-2, 1e2)
    b.set_xlabel("r (bohr)")
    b.set_ylabel(r"$R(r)$ (bohr$^{-3/2}$), log scale")
    b.set_title("Cusp at the nucleus: Slater vs Gaussians", fontsize=10)
    b.legend(fontsize=7)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(out_dir / f"basis_{el}_contraction.{ext}", dpi=200)
    print(f"Written: figures/basis_{el}_radial.png, figures/basis_{el}_contraction.png (and .pdf)")
    for name, shells in basis.items():
        print(f"  {name}: " + ", ".join(f"{'spdfg'[l]}({len(e)})" for l, e, _ in shells))


if __name__ == "__main__":
    main()
