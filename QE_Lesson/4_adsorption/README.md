# 4. Hydrogen on Al(111)

Three independent calculations: `clean` (3-layer slab), `covered` (same slab with one H on each
face, 1.6 Å above an Al atom) and `h2` (the molecule in a 12 Å box).

```bash
bash ../scripts/run.sh h2/pw.in clean/pw.in covered/pw.in    # about 1 min
python adsorption_energy.py                                  # the three energies and E_ads
python adsorption_energy.py ../reference/runs/4_adsorption
```

The geometry is fixed and not relaxed: the number is a workflow example, not a prediction.
