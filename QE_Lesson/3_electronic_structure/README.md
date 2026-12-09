# 3. Bands and projected DOS

Two branches, each with its own scratch folder `tmp/`:
`bands/scf` → `bands/path` (`calculation='bands'`, L–Γ–X–W) → `bands.x` (`post.in`);
`pdos/scf` → `pdos/nscf` (10×10×10 grid) → `projwfc.x` (`post.in`).

```bash
bash ../scripts/electronic.sh                       # the six steps in order, about 30 s
python plot_bands_pdos.py                           # si_bands_pdos.png
python plot_bands_pdos.py ../reference/runs/3_electronic_structure
```

Both panels use the same energy zero: the highest occupied level of `bands/scf/pw.out`.
