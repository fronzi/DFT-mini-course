from pathlib import Path
import hashlib,json,re,sys
from ase.io import read
from analyze import energy,ROOT
for name,data in json.loads((ROOT/'pseudo/manifest.json').read_text()).items():
    assert hashlib.sha256((ROOT/'pseudo'/name).read_bytes()).hexdigest()==data['sha256']
for p in ROOT.glob('**/pw.in'):
    txt=p.read_text(); nat=int(re.search(r'nat=(\d+)',txt).group(1))
    a=read(p,format='espresso-in'); assert len(a)==nat
    ppdir=re.search("pseudo_dir='([^']+)'",txt).group(1)
    assert (p.parent/ppdir).resolve()==ROOT/'pseudo'
for p in ROOT.glob('**/pw.out'):
    if "calculation='scf'" in p.with_name('pw.in').read_text():
        print(p.relative_to(ROOT),energy(p))
    else: assert 'JOB DONE.' in p.read_text()
print('All UPF hashes, input geometries, pseudo paths, completed outputs checked.')
