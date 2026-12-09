#!/bin/bash
# Run one or more Quantum ESPRESSO inputs, each inside its own folder.
#
#   bash scripts/run.sh 1_cutoff/ecut_*/pw.in            # pw.x
#   bash scripts/run.sh 3_electronic_structure/bands/path/post.in   # bands.x or projwfc.x
#   bash scripts/run.sh --force path/pw.in               # rerun; old output is moved, not deleted
#
# For each input it does exactly:   cd <folder> && pw.x -in pw.in > pw.out
# The program is chosen from the first namelist of the input:
#   &CONTROL -> pw.x     &BANDS -> bands.x     &PROJWFC -> projwfc.x
# A job whose output already ends with "JOB DONE." is skipped.
# Set PW_BIN, BANDS_BIN or PROJWFC_BIN to use executables that are not in PATH.
set -uo pipefail
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-1}

force=0
if [[ "${1:-}" == "--force" ]]; then force=1; shift; fi
if [[ $# -eq 0 ]]; then
    echo "Usage: bash scripts/run.sh [--force] folder/pw.in [more inputs ...]" >&2
    exit 2
fi

failed=0
for input in "$@"; do
    if [[ ! -f "$input" ]]; then echo "MISSING  $input" >&2; failed=1; continue; fi
    dir=$(dirname "$input"); name=$(basename "$input" .in); out="$dir/$name.out"
    if   grep -qi '^ *&CONTROL' "$input"; then exe=${PW_BIN:-pw.x}
    elif grep -qi '^ *&BANDS'   "$input"; then exe=${BANDS_BIN:-bands.x}
    elif grep -qi '^ *&PROJWFC' "$input"; then exe=${PROJWFC_BIN:-projwfc.x}
    else echo "UNKNOWN  $input (no &CONTROL, &BANDS or &PROJWFC namelist)" >&2; failed=1; continue; fi
    if ! command -v "$exe" > /dev/null; then
        echo "ERROR: $exe not found. Put it in PATH or set PW_BIN / BANDS_BIN / PROJWFC_BIN." >&2; exit 1
    fi
    if [[ -f "$out" ]]; then
        if [[ $force -eq 0 ]] && grep -q 'JOB DONE.' "$out"; then
            echo "SKIP     $input   (already finished; use --force to rerun)"; continue
        fi
        backup="$dir/old_$(date +%Y%m%d_%H%M%S)"; mkdir -p "$backup"; mv "$out" "$backup"/
        echo "         previous $name.out moved to $backup"
    fi
    start=$(date +%s)
    (cd "$dir" && "$exe" -in "$name.in" > "$name.out" 2>&1)
    elapsed=$(( $(date +%s) - start ))
    if ! grep -q 'JOB DONE.' "$out"; then
        echo "FAILED   $input   -> read the end of $out" >&2; failed=1
    elif grep -q "calculation *= *'scf'" "$input" && ! grep -q 'convergence has been achieved' "$out"; then
        echo "NOT CONVERGED  $input   -> SCF did not converge, see $out" >&2; failed=1
    else
        echo "DONE     $input   (${elapsed} s)"
    fi
done
exit $failed
