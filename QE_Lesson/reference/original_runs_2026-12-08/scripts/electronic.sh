#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
bash scripts/run.sh 3_electronic_structure/bands/scf/pw.in 3_electronic_structure/bands/path/pw.in
(cd 3_electronic_structure/bands/path; "${BANDS_BIN:-bands.x}" -in post.in > post.out)
bash scripts/run.sh 3_electronic_structure/pdos/scf/pw.in 3_electronic_structure/pdos/nscf/pw.in
(cd 3_electronic_structure/pdos/nscf; "${PROJWFC_BIN:-projwfc.x}" -in post.in > post.out)
