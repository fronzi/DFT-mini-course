"""Small, readable parsers for ORCA 6.1 text output (closed-shell jobs).

Used by all the analysis scripts of the lesson. Every function takes the text
of an .out file and returns plain Python / NumPy objects. Nothing is guessed:
if a block is missing the function returns an empty list or None.

Tested with ORCA 6.1.1. Other versions may print slightly different layouts:
always compare one extracted number with the raw output.
"""
import re
import sys
from pathlib import Path

import numpy as np

# CODATA 2018 conversion factors
EH_TO_EV = 27.211386245988
BOHR_TO_ANG = 0.529177210903
EH_BOHR_TO_EV_ANG = EH_TO_EV / BOHR_TO_ANG  # gradient / force unit


def read_output(path, require_finished=True):
    """Return the text of an ORCA output, stopping with a clear message if unusable."""
    path = Path(path)
    if not path.is_file():
        sys.exit(f"ERROR: {path} does not exist. Run the calculation first "
                 f"(or use the copy in reference/).")
    text = path.read_text(errors="replace")
    if require_finished and "ORCA TERMINATED NORMALLY" not in text:
        sys.exit(f"ERROR: {path} did not terminate normally. Read the end of the file.")
    return text


def _floats(line):
    return [float(x) for x in re.findall(r"[-+]?\d+\.\d+(?:[eE][-+]?\d+)?", line)]


def final_energies(text):
    """All 'FINAL SINGLE POINT ENERGY' values in Eh (one per geometry)."""
    return [float(x) for x in re.findall(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)", text)]


def scf_cycles(text):
    """Number of SCF cycles for each converged SCF."""
    return [int(x) for x in re.findall(r"SCF CONVERGED AFTER\s+(\d+)\s+CYCLES", text)]


def scf_iterations(text):
    """Energies (Eh) of the SCF iterations of the FIRST SCF in the file."""
    start = text.find("Iteration    Energy (Eh)")
    end = text.find("SCF CONVERGED AFTER", start)
    if start < 0 or end < 0:
        return np.array([])
    energies = []
    for line in text[start:end].splitlines():
        m = re.match(r"\s+(\d+)\s+(-\d+\.\d+)\s", line)
        if m:
            energies.append(float(m.group(2)))
    return np.array(energies)


def n_basis(text):
    m = re.search(r"Number of basis functions\s+\.\.\.\s+(\d+)", text)
    return int(m.group(1)) if m else None


def run_time_s(text):
    m = re.search(r"TOTAL RUN TIME: (\d+) days (\d+) hours (\d+) minutes (\d+) seconds (\d+) msec", text)
    if not m:
        return None
    d, h, mi, s, ms = map(int, m.groups())
    return 86400 * d + 3600 * h + 60 * mi + s + ms / 1000


def dipole_debye(text):
    """Last printed dipole magnitude in Debye."""
    found = re.findall(r"Magnitude \(Debye\)\s+:\s+(-?\d+\.\d+)", text)
    return float(found[-1]) if found else None


def orbital_energies(text):
    """Last 'ORBITAL ENERGIES' block (closed shell): occupations and energies in eV."""
    start = text.rfind("ORBITAL ENERGIES\n")
    if start < 0:
        return np.array([]), np.array([])
    occ, e_ev = [], []
    for line in text[start:].splitlines()[4:]:
        parts = line.split()
        if len(parts) != 4:
            break
        occ.append(float(parts[1]))
        e_ev.append(float(parts[3]))
    return np.array(occ), np.array(e_ev)


def homo_lumo(text):
    """Indices (ORCA numbering, from 0) and energies (eV) of HOMO and LUMO."""
    occ, e = orbital_energies(text)
    if len(occ) == 0:
        return None
    homo = int(np.where(occ > 0)[0].max())
    return homo, homo + 1, e[homo], e[homo + 1]


def gradient(text):
    """Last 'CARTESIAN GRADIENT' block: element symbols and gradient in Eh/bohr."""
    start = text.rfind("CARTESIAN GRADIENT\n")
    if start < 0:
        return [], np.zeros((0, 3))
    symbols, rows = [], []
    for line in text[start:].splitlines()[3:]:
        m = re.match(r"\s*\d+\s+([A-Za-z]+)\s+:\s+(\S+)\s+(\S+)\s+(\S+)", line)
        if not m:
            break
        symbols.append(m.group(1))
        rows.append([float(m.group(i)) for i in (2, 3, 4)])
    return symbols, np.array(rows)


def optimization_history(text):
    """Per optimization cycle: energy (Eh), RMS and MAX gradient (Eh/bohr)."""
    energies = final_energies(text)
    rms = [float(x) for x in re.findall(r"RMS gradient\s+(\d+\.\d+)", text)]
    mx = [float(x) for x in re.findall(r"MAX gradient\s+(\d+\.\d+)", text)]
    n = min(len(energies), len(rms), len(mx))
    return np.array(energies[:n]), np.array(rms[:n]), np.array(mx[:n])


def frequencies(text):
    """Last 'VIBRATIONAL FREQUENCIES' block: all 3N values in cm^-1 (zeros included)."""
    start = text.rfind("VIBRATIONAL FREQUENCIES\n")
    if start < 0:
        return np.array([])
    freqs = []
    for line in text[start:].splitlines()[5:]:
        m = re.match(r"\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1", line)
        if not m:
            if freqs:
                break
            continue
        freqs.append(float(m.group(1)))
    return np.array(freqs)


def _mode_table(text, title):
    start = text.rfind(title)
    if start < 0:
        return {}
    table = {}
    for line in text[start:].splitlines()[1:]:
        m = re.match(r"\s*(\d+):\s+(.*)", line)
        if m:
            table[int(m.group(1))] = _floats(m.group(2))
        elif table:
            break
    return table


def ir_spectrum(text):
    """{mode: (frequency cm^-1, intensity km/mol)} from the 'IR SPECTRUM' block."""
    return {k: (v[0], v[2]) for k, v in _mode_table(text, "\nIR SPECTRUM\n").items()}


def raman_spectrum(text):
    """{mode: (frequency cm^-1, activity A^4/amu, depolarization)} from 'RAMAN SPECTRUM'."""
    return {k: (v[0], v[1], v[2]) for k, v in _mode_table(text, "\nRAMAN SPECTRUM").items()}


def loewdin_per_mo(text):
    """Last 'LOEWDIN REDUCED ORBITAL POPULATIONS PER MO' block.

    Returns (occupations, energies in eV, populations) for ALL orbitals, where
    populations = {(atom_index, element, shell): array of percentages per MO}
    and shell = 's', 'p', 'd', 'f', ... (px, py, pz are summed into 'p').
    Needs '%output Print[P_ReducedOrbPopMO_L] 1 end' in the input.
    ORCA prints only contributions above 0.1 %, so columns sum to about 100.
    (The 'ORBITAL ENERGIES' table lists only the first 10 empty orbitals;
    this block lists all of them, so energies are taken from here.)
    """
    start = text.rfind("LOEWDIN REDUCED ORBITAL POPULATIONS PER MO")
    if start < 0:
        return np.array([]), np.array([]), {}
    occ, energy, rows = {}, {}, []
    lines = text[start:].splitlines()[3:]
    k = 0
    while k < len(lines):
        parts = lines[k].split()
        if parts and all(p.isdigit() for p in parts):      # header: MO indices, energies (Eh), occupations
            columns = [int(p) for p in parts]
            for c, e, o in zip(columns, _floats(lines[k + 1]), _floats(lines[k + 2])):
                energy[c], occ[c] = e * EH_TO_EV, o
            k += 4
            while k < len(lines) and lines[k].strip():
                m = re.match(r"\s*(\d+)\s+([A-Za-z]+)\s+([a-z])\S*\s+(.*)", lines[k])
                rows.append(((int(m.group(1)), m.group(2), m.group(3)), columns, _floats(m.group(4))))
                k += 1
        elif parts:                                        # first non-empty line after the block
            break
        k += 1
    n_mo = len(energy)
    pops = {}
    for key, columns, values in rows:
        pops.setdefault(key, np.zeros(n_mo))
        pops[key][columns] += values
    order = sorted(energy)
    return np.array([occ[i] for i in order]), np.array([energy[i] for i in order]), pops


def broaden(x, centers, weights, fwhm):
    """Sum of unit-area Gaussians: sum_i w_i g(x - x_i). Integral over x = sum_i w_i."""
    sigma = fwhm / (2 * np.sqrt(2 * np.log(2)))
    x = np.asarray(x)[:, None]
    g = np.exp(-0.5 * ((x - np.asarray(centers)[None, :]) / sigma) ** 2) / (sigma * np.sqrt(2 * np.pi))
    return g @ np.asarray(weights)


def coordinates(text):
    """Last 'CARTESIAN COORDINATES (ANGSTROEM)' block: element symbols and positions in Angstrom."""
    start = text.rfind("CARTESIAN COORDINATES (ANGSTROEM)")
    if start < 0:
        return [], np.zeros((0, 3))
    symbols, rows = [], []
    for line in text[start:].splitlines()[2:]:
        parts = line.split()
        if len(parts) != 4:
            break
        symbols.append(parts[0])
        rows.append([float(x) for x in parts[1:]])
    return symbols, np.array(rows)


# ---------------------------------------------------------------- figure style
# One palette for every figure of the lesson (same colours as the slides).
BLUE, RED, GREEN, ORANGE, PURPLE, GREY, INK = "#1B6CA8", "#C8372D", "#2E8B57", "#E07A1F", "#6C4AB6", "#6B7780", "#1D2B36"


def apply_style():
    """Common Matplotlib style: call once before plotting."""
    import matplotlib as mpl
    from cycler import cycler
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
        "font.size": 10, "axes.titlesize": 11, "axes.labelsize": 10.5,
        "axes.titleweight": "bold", "axes.titlecolor": INK, "axes.labelcolor": INK,
        "axes.edgecolor": "#8A96A0", "axes.linewidth": 0.9,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": "#E3E8EC", "grid.linewidth": 0.7, "axes.axisbelow": True,
        "xtick.color": "#4A5660", "ytick.color": "#4A5660", "xtick.labelsize": 9.5, "ytick.labelsize": 9.5,
        "lines.linewidth": 1.8, "lines.markersize": 6,
        "legend.frameon": False, "legend.fontsize": 9,
        "figure.facecolor": "white", "savefig.facecolor": "white", "savefig.bbox": "tight", "savefig.dpi": 220,
        "axes.prop_cycle": cycler(color=[BLUE, RED, GREEN, ORANGE, PURPLE, GREY]),
        "mathtext.fontset": "dejavusans",
    })
