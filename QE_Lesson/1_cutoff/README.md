# 1. Cutoff convergence

Silicon, 2 atoms, PBE, 6×6×6 k-points. Two series: `ecut_XX` (wavefunction cutoff XX Ry, density
cutoff 8 times larger) and `rho_XXX` (density cutoff XXX Ry at `ecutwfc` = 50 Ry).

```bash
bash ../scripts/run.sh ecut_*/pw.in rho_*/pw.in     # 12 jobs, about 50 s
python plot_cutoff.py                               # table + ecut_convergence.png, rho_convergence.png
python plot_cutoff.py ../reference/runs/1_cutoff    # the same from the stored outputs
```

Look for `!    total energy` and `P=` in each `pw.out`.
