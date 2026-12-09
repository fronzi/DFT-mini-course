#!/usr/bin/env python3
"""Fast checks of the analysis code (no ORCA needed, a few seconds).

    python3 tests/test_scripts.py

1. Pure logic: Gaussian broadening is normalized; unit conversion.
2. Parsers against independent raw files of the reference runs:
   gradient vs .engrad, frequencies vs .hess, energy vs .engrad, pDOS weights sum to 1.
"""
import sys
from pathlib import Path

import numpy as np

trapezoid = getattr(np, "trapezoid", None) or np.trapz      # name changed in NumPy 2

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import orca_parse as op

REF = ROOT / "reference"
checks = []


def check(name, condition):
    checks.append((name, bool(condition)))
    print(("PASS  " if condition else "FAIL  ") + name)


# ---- pure logic
x = np.linspace(-50, 50, 20001)
curve = op.broaden(x, [-3.0, 0.0, 4.0], [1.0, 2.0, 0.5], fwhm=1.5)
check("broadening: integral equals the sum of the weights", abs(trapezoid(curve, x) - 3.5) < 1e-6)
single = op.broaden(x, [0.0], [1.0], fwhm=2.0)
half = x[single >= single.max() / 2]
check("broadening: full width at half maximum is the requested one", abs((half[-1] - half[0]) - 2.0) < 0.01)
check("unit: 1 Eh/bohr = 51.4221 eV/A", abs(op.EH_BOHR_TO_EV_ANG - 51.4221) < 1e-3)

# ---- parsers against raw sidecar files
sp = REF / "2_scf_geometry/a_single_point/water_sp.out"
if not sp.is_file():
    print("reference/ outputs not found: parser checks skipped")
else:
    text = op.read_output(sp)
    raw = [l for l in sp.with_suffix(".engrad").read_text().splitlines() if l.strip() and not l.startswith("#")]
    n = int(raw[0])
    check("energy: .out equals .engrad", abs(op.final_energies(text)[-1] - float(raw[1])) < 1e-9)
    grad_raw = np.array([float(v) for v in raw[2:2 + 3 * n]]).reshape(n, 3)
    check("gradient: .out equals .engrad", np.abs(op.gradient(text)[1] - grad_raw).max() < 1e-8)
    check("gradient: sum of forces is zero", np.abs(op.gradient(text)[1].sum(axis=0)).max() < 1e-6)
    check("coordinates: 3 atoms parsed", len(op.coordinates(text)[0]) == 3)

    fr = REF / "3_vibrations/a_water/water_freq.out"
    text = op.read_output(fr)
    hess = fr.with_suffix(".hess").read_text().split("$vibrational_frequencies")[1].split("$")[0].split()
    freq_raw = np.array([float(v) for v in hess[2::2]])
    check("frequencies: .out equals .hess", np.abs(op.frequencies(text) - freq_raw).max() < 0.011)
    check("frequencies: 6 zero modes + 3 vibrations", (op.frequencies(text) == 0).sum() == 6 and len(freq_raw) == 9)
    check("Raman table: 3 modes", len(op.raman_spectrum(text)) == 3 and len(op.ir_spectrum(text)) == 3)

    orb = REF / "4_electronic_structure/a_water/water_orbitals.out"
    text = op.read_output(orb)
    occ, energy, pops = op.loewdin_per_mo(text)
    total = sum(pops.values()) / 100
    check("pDOS: all 43 orbitals read", len(energy) == 43 and occ.sum() == 10)
    check("pDOS: Loewdin weights of each MO sum to 1 (printing threshold 0.1 %)", np.abs(total - 1).max() < 0.02)
    _, e_table = op.orbital_energies(text)
    check("levels: Loewdin header energies equal the ORBITAL ENERGIES table",
          np.abs(energy[:len(e_table)] - e_table).max() < 2e-3)

    nebout = REF / "7_neb/c_neb_ts/hcn_hnc_neb.out"
    if nebout.is_file():
        import matplotlib
        matplotlib.use("Agg")
        from neb import read_interp, ts_energy_ev
        text = op.read_output(nebout)
        images, _ = read_interp(nebout.with_suffix(".final.interp"))
        e_reac = op.final_energies(op.read_output(REF / "7_neb/a_reactant_HCN/hcn_opt.out"))[-1]
        e_prod = op.final_energies(op.read_output(REF / "7_neb/b_product_HNC/hnc_opt.out"))[-1]
        check("NEB: last image minus first image equals E(product) - E(reactant) of the two optimizations",
              abs(images[-1, 1] - (e_prod - e_reac) * op.EH_TO_EV) < 1e-3)
        check("NEB: transition state has exactly one imaginary frequency", (op.frequencies(text) < 0).sum() == 1)
        check("NEB: transition-state energy is not below the highest image", ts_energy_ev(text) >= images[:, 1].max() - 1e-3)

failed = [name for name, ok in checks if not ok]
print(f"\n{len(checks) - len(failed)} of {len(checks)} checks passed")
sys.exit(1 if failed else 0)
