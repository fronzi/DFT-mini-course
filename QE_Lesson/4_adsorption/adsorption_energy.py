#!/usr/bin/env python3
"""Adsorption energy of hydrogen on Al(111) from three total energies.

Run it inside this folder, after the three calculations:

    python adsorption_energy.py                           # reads ./clean ./covered ./h2
    python adsorption_energy.py ../reference/runs/4_adsorption

Reaction:  slab + H2 -> slab with 2 H (one on each face)

    E_ads per H = [ E(slab + 2H) - E(slab) - E(H2) ] / 2          1 Ry = 13.605693 eV

Negative = adsorption is favourable with respect to half an H2 molecule.
This is an electronic energy at FIXED, unrelaxed geometry (H placed 1.6 A above an Al atom):
no relaxation, no zero-point energy, no temperature, 3-layer slab. It is a workflow example.
Writes adsorption.csv in the folder read.
"""
import csv
import re
import sys
from pathlib import Path

RY_TO_EV = 13.605693122994


def energy(path):
    if not path.is_file():
        sys.exit(f"ERROR: {path} not found. Run it first:  bash ../scripts/run.sh {path.parent.name}/pw.in\n"
                 f"or use the stored outputs:  python {Path(__file__).name} ../reference/runs/4_adsorption")
    text = path.read_text(errors="replace")
    if "JOB DONE." not in text or "convergence has been achieved" not in text:
        sys.exit(f"ERROR: {path} is not a finished, converged SCF.")
    return float(re.findall(r"^!\s+total energy\s+=\s+(-?\d+\.\d+) Ry", text, re.M)[-1])


def main(base):
    e = {name: energy(base / name / "pw.out") for name in ("clean", "covered", "h2")}
    e_ads = (e["covered"] - e["clean"] - e["h2"]) * RY_TO_EV / 2
    print(f"E(clean slab)    = {e['clean']:.8f} Ry")
    print(f"E(slab + 2 H)    = {e['covered']:.8f} Ry")
    print(f"E(H2 molecule)   = {e['h2']:.8f} Ry")
    print(f"\nE_ads = [E(slab+2H) - E(slab) - E(H2)] / 2 = {e_ads:+.4f} eV per H atom")
    print("Fixed geometry, electronic energy only: see the header of this script for what is missing.")
    with open(base / "adsorption.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["quantity", "value", "unit"])
        w.writerows([(k, v, "Ry per cell") for k, v in e.items()])
        w.writerow(["E_ads_fixed_geometry", e_ads, "eV per H"])
    print(f"Written: {base}/adsorption.csv")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent)
