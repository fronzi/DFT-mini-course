# 2. k-point convergence

Silicon, 2 atoms, PBE, 60/480 Ry. Folder `k_N` uses an unshifted N×N×N grid, N = 2 … 14.

```bash
bash ../scripts/run.sh k_*/pw.in                    # 7 jobs, about 50 s
python plot_kpoints.py                              # table + k_convergence.png
python plot_kpoints.py ../reference/runs/2_kpoints  # the same from the stored outputs
```

Look for `number of k points=` in each `pw.out`: symmetry reduces the grid.
