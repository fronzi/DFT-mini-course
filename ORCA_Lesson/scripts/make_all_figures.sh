#!/bin/bash
# Regenerate every figure of the lesson from finished ORCA outputs.
#
#   bash scripts/make_all_figures.sh              # from your own runs (folders 1_... 7_...)
#   bash scripts/make_all_figures.sh reference    # from the stored reference outputs
#
# With "reference" the figures are also copied to figures/ (used by slides and notes).
cd "$(dirname "$0")/.." || exit 1
B=${1:-.}
PY=${PYTHON:-python3}
set -e
$PY scripts/convergence.py "$B/1_convergence"
$PY scripts/energy_forces.py "$B/2_scf_geometry/a_single_point/water_sp.out"
$PY scripts/optimization.py "$B/2_scf_geometry/b_optimization/water_opt.out"
$PY scripts/spectra.py "$B/3_vibrations/a_water/water_freq.out"
$PY scripts/spectra.py "$B/3_vibrations/b_co2/co2_freq.out"
$PY scripts/spectra.py "$B/3_vibrations/c_benzene/benzene_freq.out" --fwhm 15
$PY scripts/spectra.py "$B/3_vibrations/d_water_diffuse/water_freq_TZVPD.out"
$PY scripts/levels_pdos.py "$B/4_electronic_structure/a_water/water_orbitals.out"
$PY scripts/levels_pdos.py "$B/4_electronic_structure/b_benzene/benzene_orbitals.out" --emin -30 --emax 8
for job in 4_electronic_structure/a_water/water_orbitals 4_electronic_structure/b_benzene/benzene_orbitals 5_tddft/a_formaldehyde_tda/formaldehyde_tddft; do
    [ -f "$B/${job}_HOMO.cube" ] || bash scripts/make_cubes.sh "$B/$job.out"
done
$PY scripts/plot_cube.py "$B"/4_electronic_structure/a_water/*.cube
$PY scripts/plot_cube.py "$B"/4_electronic_structure/b_benzene/*HOMO.cube "$B"/4_electronic_structure/b_benzene/*LUMO.cube --iso 0.03 --view 35 -60
$PY scripts/plot_cube.py "$B"/5_tddft/a_formaldehyde_tda/*HOMO.cube "$B"/5_tddft/a_formaldehyde_tda/*LUMO.cube --view 20 20
$PY scripts/uvvis.py "$B/5_tddft/a_formaldehyde_tda/formaldehyde_tddft.out"
$PY scripts/uvvis.py "$B/5_tddft/b_formaldehyde_full_tddft/formaldehyde_full.out"
$PY scripts/neb.py "$B/7_neb/c_neb_ts/hcn_hnc_neb.out"
if [ "$B" = "reference" ]; then
    $PY scripts/plot_basis.py
    $PY scripts/plot_basis.py --element H
    mkdir -p figures
    for f in 1_convergence/convergence 2_scf_geometry/a_single_point/water_sp_scf 2_scf_geometry/a_single_point/water_sp_forces \
             2_scf_geometry/b_optimization/water_opt_opt 3_vibrations/a_water/water_freq_spectra 3_vibrations/b_co2/co2_freq_spectra \
             3_vibrations/c_benzene/benzene_freq_spectra 4_electronic_structure/a_water/water_orbitals_levels_pdos \
             4_electronic_structure/b_benzene/benzene_orbitals_levels_pdos 5_tddft/a_formaldehyde_tda/formaldehyde_tddft_uvvis \
             7_neb/c_neb_ts/hcn_hnc_neb_neb; do
        cp "reference/$f.png" "reference/$f.pdf" figures/
    done
    cp reference/4_electronic_structure/a_water/water_orbitals_{density,HOMO,LUMO}.png figures/
    cp reference/4_electronic_structure/b_benzene/benzene_orbitals_{HOMO,LUMO}.png figures/
    cp reference/5_tddft/a_formaldehyde_tda/formaldehyde_tddft_{HOMO,LUMO}.png figures/
    echo "figures/ updated"
fi
