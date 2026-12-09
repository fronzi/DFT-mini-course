#!/bin/bash
# Run one or more ORCA inputs, each inside its own directory.
#
#   bash scripts/run.sh path/to/job.inp [more.inp ...]
#   bash scripts/run.sh --force path/to/job.inp     # rerun; old files are moved, not deleted
#
# For each job.inp it does exactly this:   cd <dir> && orca job.inp > job.out
# A job whose .out already says "ORCA TERMINATED NORMALLY" is skipped.
set -uo pipefail

force=0
if [[ "${1:-}" == "--force" ]]; then force=1; shift; fi
if [[ $# -eq 0 ]]; then
    echo "Usage: bash scripts/run.sh [--force] job.inp [job2.inp ...]" >&2
    exit 2
fi
# ORCA should be called with its full path.
if ! orca=$(command -v "${ORCA_BIN:-orca}"); then
    echo "ERROR: orca not found. Put it in PATH or set ORCA_BIN=/full/path/to/orca" >&2
    exit 1
fi

failed=0
for input in "$@"; do
    if [[ ! -f "$input" ]]; then
        echo "MISSING  $input" >&2; failed=1; continue
    fi
    dir=$(dirname "$input"); name=$(basename "$input" .inp)
    out="$dir/$name.out"
    if [[ -f "$out" ]]; then
        if [[ $force -eq 0 ]] && grep -q 'ORCA TERMINATED NORMALLY' "$out"; then
            echo "SKIP     $input   (already finished; use --force to rerun)"
            continue
        fi
        # keep the previous attempt instead of overwriting it
        backup="$dir/old_$(date +%Y%m%d_%H%M%S)"
        mkdir -p "$backup"
        find "$dir" -maxdepth 1 -type f -name "$name*" ! -name "$name.inp" -exec mv {} "$backup"/ \;
        echo "         previous files of $name moved to $backup"
    fi
    start=$(date +%s)
    (cd "$dir" && "$orca" "$name.inp" > "$name.out" 2>&1)
    elapsed=$(( $(date +%s) - start ))
    if grep -q 'ORCA TERMINATED NORMALLY' "$out"; then
        echo "DONE     $input   (${elapsed} s)"
    else
        echo "FAILED   $input   -> read the end of $out" >&2
        failed=1
    fi
done
exit $failed
