#!/bin/bash
# Run every calculation of the QE lesson, in order (about 4 minutes on one core).
#   bash scripts/run_all.sh              # in the lesson folders
#   bash scripts/run_all.sh reference/runs
# Finished jobs are skipped, so the script can be restarted at any time.
cd "$(dirname "$0")/.." || exit 1
B=${1:-.}
bash scripts/run.sh "$B"/1_cutoff/ecut_*/pw.in "$B"/1_cutoff/rho_*/pw.in "$B"/2_kpoints/k_*/pw.in
bash scripts/electronic.sh "$B"
bash scripts/run.sh "$B"/4_adsorption/h2/pw.in "$B"/4_adsorption/clean/pw.in "$B"/4_adsorption/covered/pw.in
