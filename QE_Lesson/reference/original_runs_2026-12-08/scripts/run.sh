#!/usr/bin/env bash
set -euo pipefail
[[ $# -gt 0 ]] || { echo "Usage: bash scripts/run.sh case/pw.in [...]" >&2; exit 1; }
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-1}
pw=${PW_BIN:-$(command -v pw.x || true)}
[[ -n "$pw" ]] || { echo 'pw.x missing: set PW_BIN to an absolute executable path' >&2; exit 1; }
[[ "$pw" = /* ]] || { echo 'PW_BIN must be absolute' >&2; exit 1; }
for input in "$@"; do
  dir=$(cd "$(dirname "$input")" && pwd)
  [[ ! -e "$dir/pw.out" ]] || { echo "Refusing overwrite: $dir/pw.out (move it before rerunning)" >&2; exit 1; }
  (cd "$dir"; "$pw" -in "$(basename "$input")" > pw.out 2>&1)
  if grep -Eq "calculation='(bands|nscf)'" "$input"; then
    python3 "$(dirname "$0")/analyze.py" done "$dir/pw.out"
  else
    python3 "$(dirname "$0")/analyze.py" check "$dir/pw.out"
  fi
done
