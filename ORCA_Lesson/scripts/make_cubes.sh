#!/bin/bash
# Part 4 - export the electron density, the HOMO and the LUMO to Gaussian cube files.
#
#   bash scripts/make_cubes.sh 4_electronic_structure/a_water/water_orbitals.out [NGRID]
#
# It reads the HOMO index from the .out file and then drives the interactive
# program  orca_plot <name>.gbw -i  by typing the menu answers for you.
# NGRID = number of grid points per direction (default 80).
# Files written next to the output:
#   <name>_density.cube   total electron density      (electrons / bohr^3)
#   <name>_HOMO.cube      HOMO wavefunction           (bohr^-3/2, has a sign)
#   <name>_LUMO.cube      LUMO wavefunction           (bohr^-3/2, has a sign)
set -euo pipefail

out=${1:?Usage: bash scripts/make_cubes.sh path/to/name.out [NGRID]}
ngrid=${2:-80}
dir=$(dirname "$out"); name=$(basename "$out" .out)
[[ -f "$dir/$name.gbw" ]] || { echo "ERROR: $dir/$name.gbw not found. Run the calculation first." >&2; exit 1; }
grep -q 'ORCA TERMINATED NORMALLY' "$out" || { echo "ERROR: $out did not terminate normally." >&2; exit 1; }
orca_plot=$(dirname "$(command -v "${ORCA_BIN:-orca}")")/orca_plot

# HOMO = last orbital with non-zero occupation in the ORBITAL ENERGIES table
homo=$(awk '/^ORBITAL ENERGIES/{f=1; next} f && NF==4 && $2+0>0 {h=$1} f && /^\*Only|MULLIKEN/{exit} END{print h}' "$out")
lumo=$((homo + 1))
echo "HOMO = orbital $homo, LUMO = orbital $lumo (ORCA counts from 0)"

cd "$dir"
# Menu answers:  1,2,y = plot type: electron density (default name)   4,N = grid   5,7 = cube format
#                11 = generate   1,1 = plot type: molecular orbital    2,i = orbital number   12 = exit
printf '%s\n' 1 2 y 4 "$ngrid" 5 7 11  1 1 2 "$homo" 11  2 "$lumo" 11  12 | "$orca_plot" "$name.gbw" -i > "${name}_orca_plot.log" 2>&1
mv "$name.eldens.cube"      "${name}_density.cube"
mv "$name.mo${homo}a.cube"  "${name}_HOMO.cube"
mv "$name.mo${lumo}a.cube"  "${name}_LUMO.cube"
ls -lh "${name}_density.cube" "${name}_HOMO.cube" "${name}_LUMO.cube"
