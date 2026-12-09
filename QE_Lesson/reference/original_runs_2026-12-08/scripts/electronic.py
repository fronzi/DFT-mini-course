from pathlib import Path
import re,csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
base=ROOT/'3_electronic_structure'
for branch,leaf in [('bands','path'),('pdos','nscf')]:
    for p in [base/branch/'scf/pw.out',base/branch/leaf/'pw.out',base/branch/leaf/'post.out']:
        if not p.exists() or 'JOB DONE.' not in p.read_text(): raise SystemExit(f'Missing/incomplete: {p}')
s=(base/'bands/scf/pw.out').read_text()
v=re.findall(r'highest occupied(?:, lowest unoccupied)? level \(ev\):\s*([-\d.]+)',s,re.I)
if not v: raise SystemExit('No explicit occupied reference in bands SCF output')
vbm=float(v[-1])
p=base/'bands/path/si.bands.gnu'
blocks=[np.loadtxt(b.splitlines()) for b in p.read_text().strip().split('\n\n') if b.strip()]
fig,ax=plt.subplots()
for a in blocks: ax.plot(a[:,0],a[:,1]-vbm,color='navy',lw=1)
# crystal_b uses 20 subdivisions per segment; 4 endpoints give 61 points.
a=blocks[0]; indices=[0,20,40,len(a)-1]
ax.set_xticks(a[indices,0],['L','Γ','X','W'])
for x in a[indices,0]: ax.axvline(x,color='gray',lw=.5)
ax.axhline(0,color='gray',ls='--'); ax.set_ylabel('E − SCF VBM (eV)'); ax.set_ylim(-14,8)
fig.tight_layout()
for ext in ['png','pdf']: fig.savefig(ROOT/'figures'/f'si_bands.{ext}')
np.savetxt(ROOT/'figures/si_bands.csv',np.column_stack([a[:,0]]+[b[:,1]-vbm for b in blocks]),delimiter=',',header='k_distance_QE,'+','.join(f'band_{i}_eV_vs_VBM' for i in range(len(blocks))))
fig,ax=plt.subplots(); sums={}; grid=None
for orbital in ['s','p']:
    files=sorted((base/'pdos/nscf').glob(f'si.pdos_atm#*({orbital})'))
    if not files: raise SystemExit(f'Missing {orbital} projections')
    arrays=[np.loadtxt(f) for f in files]; grid=arrays[0][:,0]
    if not all(np.allclose(a[:,0],grid) for a in arrays): raise SystemExit('Inconsistent pDOS grids')
    sums[orbital]=sum(a[:,1] for a in arrays)
    ax.plot(grid-vbm,sums[orbital],label='Si-'+orbital)
ax.set_xlabel('E − SCF VBM (eV)'); ax.set_ylabel('Projected states / eV / primitive cell'); ax.legend(); ax.axvline(0,color='gray',ls='--'); fig.tight_layout()
for ext in ['png','pdf']: fig.savefig(ROOT/'figures'/f'si_pdos.{ext}')
np.savetxt(ROOT/'figures/si_pdos.csv',np.column_stack([grid-vbm,sums['s'],sums['p']]),delimiter=',',header='E_eV_vs_SCF_VBM,Si_s_states_per_eV_cell,Si_p_states_per_eV_cell')
print(f'Both plots use bands-branch SCF VBM = {vbm} eV (finite SCF k mesh).')
