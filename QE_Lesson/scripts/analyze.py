"""Require actual successful SCF outputs. No missing-value interpolation."""
from pathlib import Path
import argparse,re,csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
RY=13.605693122994

def energy(path):
    text=Path(path).read_text()
    if 'JOB DONE.' not in text or 'convergence NOT achieved' in text or 'convergence has been achieved' not in text:
        raise ValueError(f'Incomplete/nonconverged SCF: {path}')
    vals=re.findall(r'^!\s+total energy\s+=\s+([-+\d.EeDd]+)\s+Ry',text,re.M)
    if not vals: raise ValueError(f'No final energy: {path}')
    return float(vals[-1].replace('D','E'))

def convergence(section,stem,natoms=2):
    dirs=sorted((ROOT/section).glob(stem+'_*'),key=lambda p:int(p.name.split('_')[-1]))
    missing=[str(d/'pw.out') for d in dirs if not (d/'pw.out').exists()]
    if missing: raise ValueError('Run all cases first; missing: '+', '.join(missing))
    rows=[(int(d.name.split('_')[-1]),energy(d/'pw.out')) for d in dirs]
    err=[(e-rows[-1][1])*RY*1000/natoms for _,e in rows]
    dest=ROOT/section/f'{stem}_convergence'
    with dest.with_suffix('.csv').open('w') as f:
        w=csv.writer(f); w.writerow(['cutoff_Ry' if stem!='k' else 'k_grid_n','energy_Ry_cell','delta_meV_atom_vs_last']); w.writerows([(x,e,de) for (x,e),de in zip(rows,err)])
    plt.figure(); plt.plot([r[0] for r in rows],err,'o-'); plt.axhline(1,color='gray',ls='--'); plt.axhline(-1,color='gray',ls='--')
    plt.xlabel('Grid n (n × n × n)' if stem=='k' else ('ecutrho (Ry)' if stem=='rho' else 'ecutwfc (Ry), ecutrho = 8 ecutwfc'))
    plt.ylabel('E − E(last case) (meV/atom)'); plt.tight_layout()
    for ext in ['png','pdf']: plt.savefig(dest.with_suffix('.'+ext))
    plt.close(); print(dest.with_suffix('.csv').read_text())

def adsorption():
    vals={n:energy(ROOT/'4_adsorption'/n/'pw.out') for n in ['clean','covered','h2']}
    e=(vals['covered']-vals['clean']-vals['h2'])*RY/2
    output=ROOT/'4_adsorption/adsorption.csv'
    with output.open('w') as f:
        w=csv.writer(f); w.writerow(['quantity','value','unit']); w.writerows([(n,v,'Ry/cell') for n,v in vals.items()]); w.writerow(['Eads_fixed_geometry_per_H',e,'eV/H'])
    print(f'Fixed-geometry electronic adsorption energy = {e:.8f} eV/H relative to 1/2 H2. No ZPE/entropy or relaxation.')

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['check','done','cutoff','kpoints','adsorption']); p.add_argument('file',nargs='?'); a=p.parse_args()
    try:
        if a.mode=='done':
            if 'JOB DONE.' not in Path(a.file).read_text(): raise ValueError('Calculation did not finish: '+a.file)
            print('Non-SCF calculation finished; no SCF energy extracted.')
        elif a.mode=='check': print(f'{energy(a.file):.10f} Ry/cell')
        elif a.mode=='cutoff': convergence('1_cutoff','ecut'); convergence('1_cutoff','rho')
        elif a.mode=='kpoints': convergence('2_kpoints','k')
        else: adsorption()
    except (OSError,ValueError) as e: p.exit(1,str(e)+'\n')
