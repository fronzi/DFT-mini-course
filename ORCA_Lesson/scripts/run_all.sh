#!/bin/bash
# Run every calculation of the lesson, in order (about 20 minutes on one core).
#   bash scripts/run_all.sh
# Finished jobs are skipped, so the script can be restarted at any time.
cd "$(dirname "$0")/.." || exit 1
bash scripts/run.sh \
    1_convergence/*/*/*.inp \
    2_scf_geometry/*/*.inp \
    3_vibrations/a_water/*.inp 3_vibrations/b_co2/*.inp 3_vibrations/d_water_diffuse/*.inp \
    4_electronic_structure/*/*.inp \
    5_tddft/*/*.inp \
    6_more_orca/*/*.inp \
    7_neb/a_reactant_HCN/*.inp 7_neb/b_product_HNC/*.inp \
    3_vibrations/c_benzene/*.inp \
    7_neb/c_neb_ts/*.inp
