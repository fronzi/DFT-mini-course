"""Generate explicit QE inputs and traceable ideal structures (no calculated geometry)."""
from pathlib import Path
import json, hashlib
import numpy as np
from ase.build import bulk, fcc111, molecule, add_adsorbate
from ase.io import write, read
from ase.visualize.plot import plot_atoms
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
PP={'Si':'Si.pbe-n-rrkjus_psl.1.0.0.UPF','Al':'Al.pbe-n-kjpaw_psl.1.0.0.UPF','H':'H.pbe-kjpaw_psl.1.0.0.UPF'}
def make(folder,atoms,ecut=50,k=(6,6,6),metal=False,calc='scf',extra='',tail='',prefix='sample',outdir='./tmp',rho=None,stress=False):
    d=ROOT/folder; d.mkdir(parents=True,exist_ok=True)
    species=list(dict.fromkeys(atoms.get_chemical_symbols()))
    masses={'Si':28.085,'Al':26.9815385,'H':1.008}
    occ="occupations='smearing', smearing='mv', degauss=0.02," if metal else "occupations='fixed',"
    text=f"""&CONTROL
 calculation='{calc}', prefix='{prefix}', outdir='{outdir}',
 pseudo_dir='{'../'*len(Path(folder).parts)}pseudo', tprnfor=.true.,{' tstress=.true.,' if stress else ''} verbosity='high',
/
&SYSTEM
 ibrav=0, nat={len(atoms)}, ntyp={len(species)}, input_dft='PBE',
 ecutwfc={ecut}, ecutrho={rho or 8*ecut}, {occ}
 {extra}
/
&ELECTRONS
 conv_thr=1.0d-9, electron_maxstep=150, mixing_beta=0.3,
/
"""
    if calc=='relax': text+="&IONS\n ion_dynamics='bfgs',\n/\n"
    text+='ATOMIC_SPECIES\n'+''.join(f'{s} {masses[s]} {PP[s]}\n' for s in species)
    text+='CELL_PARAMETERS angstrom\n'+''.join(' '.join(f'{v:.10f}' for v in row)+'\n' for row in atoms.cell)
    text+='ATOMIC_POSITIONS angstrom\n'+''.join(s+' '+' '.join(f'{v:.10f}' for v in p)+'\n' for s,p in zip(atoms.get_chemical_symbols(),atoms.positions))
    text+=tail or ('K_POINTS gamma\n' if k is None else 'K_POINTS automatic\n'+' '.join(map(str,k))+' 0 0 0\n')
    (d/'pw.in').write_text(text)
    return d
si=bulk('Si','diamond',a=5.43)
# stress=True prints the pressure: it converges more slowly than the energy (teaching point).
for e in [20,30,40,50,60,70,80]: make(f'1_cutoff/ecut_{e}',si,e,stress=True)
for r in [200,300,400,500,600]: make(f'1_cutoff/rho_{r}',si,50,rho=r,stress=True)
for n in [2,4,6,8,10,12,14]: make(f'2_kpoints/k_{n}',si,60,(n,n,n),stress=True)
# separate scratch trees prevent the NSCF grid and k path from overwriting one another.
for branch in ['bands','pdos']:
    make(f'3_electronic_structure/{branch}/scf',si,60,(8,8,8),prefix='si',outdir='../tmp')
make('3_electronic_structure/bands/path',si,60,calc='bands',extra='nbnd=8,',prefix='si',outdir='../tmp',tail='K_POINTS crystal_b\n4\n0.5 0.5 0.5 20\n0 0 0 20\n0.5 0 0.5 20\n0.5 0.25 0.75 1\n')
(ROOT/'3_electronic_structure/bands/path/post.in').write_text("&BANDS\n prefix='si', outdir='../tmp', filband='si.bands', lsym=.false.,\n/\n")
make('3_electronic_structure/pdos/nscf',si,60,(10,10,10),calc='nscf',extra='nbnd=8,',prefix='si',outdir='../tmp')
(ROOT/'3_electronic_structure/pdos/nscf/post.in').write_text("&PROJWFC\n prefix='si', outdir='../tmp', filpdos='si', DeltaE=0.02, degauss=0.01, ngauss=0,\n/\n")
slab=fcc111('Al',size=(1,1,3),a=4.05,vacuum=8.0); slab.pbc=True
covered=slab.copy(); add_adsorbate(covered,'H',1.6,'ontop'); add_adsorbate(covered,'H',1.6,'ontop')
# replace duplicate upper H with its mirror through slab centre, giving identical surfaces.
covered.positions[-1]=slab.positions[0]; covered.positions[-1,2]-=1.6
# Check inversion symmetry modulo in-plane lattice translations.
centre=slab.positions[1]
from ase.geometry import find_mic
assert np.linalg.norm(find_mic(covered.positions[-1]+covered.positions[-2]-2*centre,slab.cell,pbc=True)[0]) < 1e-8
h2=molecule('H2'); h2.set_cell([12,12,12]); h2.center(); h2.pbc=True
for name,atoms in [('clean',slab),('covered',covered),('h2',h2)]:
    make(f'4_adsorption/{name}',atoms,60,None if name=='h2' else (6,6,1),metal=name!='h2')
for name,atoms in [('si',si),('al111_clean',slab),('al111_2h',covered),('h2',h2)]:
    write(ROOT/'structures'/f'{name}.extxyz',atoms)
    write(ROOT/'structures'/f'{name}.cif',atoms)
    check=read(ROOT/'structures'/f'{name}.extxyz')
    assert check.get_chemical_symbols()==atoms.get_chemical_symbols()
    assert np.allclose(check.cell,atoms.cell) and np.allclose(check.positions,atoms.positions) and all(check.pbc)
    # pictures of the structures are drawn by scripts/plot_structures.py
manifest={}
for p in (ROOT/'pseudo').glob('*.UPF'):
    manifest[p.name]={'url':'https://pseudopotentials.quantum-espresso.org/upf_files/'+p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
(ROOT/'pseudo/manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Prepared ideal structures and inputs. No energies computed by prepare.py.')
