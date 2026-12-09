#!/bin/bash
# Bands and projected DOS of silicon: the four steps of each branch, in order.
#   bash scripts/electronic.sh
cd "$(dirname "$0")/.." || exit 1
B=${1:-.}
bash scripts/run.sh "$B"/3_electronic_structure/bands/scf/pw.in \
                    "$B"/3_electronic_structure/bands/path/pw.in \
                    "$B"/3_electronic_structure/bands/path/post.in \
                    "$B"/3_electronic_structure/pdos/scf/pw.in \
                    "$B"/3_electronic_structure/pdos/nscf/pw.in \
                    "$B"/3_electronic_structure/pdos/nscf/post.in
