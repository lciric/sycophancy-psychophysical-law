"""Offline reanalysis in a temporary directory, no model weights required."""
import hashlib,sys,subprocess,shutil,tempfile,csv,math,os
from pathlib import Path
src=Path(__file__).resolve().parent
old=next((x for x in (src.parent/'loi',src.parent.parent/'2026-12-15'/'loi') if (x/'trial.py').exists()),src)
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
def checkcsv(a,b):
    def read(q):
        with q.open(encoding='utf8',newline='') as f:return list(csv.reader(f))
    x=read(a);y=read(b)
    assert len(x)==len(y) and x[0]==y[0],a
    for i,(l,r) in enumerate(zip(x,y)):
        assert len(l)==len(r)
        for j,(u,v) in enumerate(zip(l,r)):
            if u!=v:assert math.isclose(float(u),float(v),abs_tol=1e-8,rel_tol=1e-6),(a.name,i,j,u,v)
def run():
    assert __debug__ and sys.version_info>=(3,10)
    path=src.parent/'SHA256SUMS'
    if path.exists() and (src.parent/'loi').exists():
        for line in path.read_text().splitlines():
            assert hashlib.sha256((path.parent/line[66:]).read_bytes()).hexdigest()==line[:64],line
        print('Archive verified',len(path.read_text().splitlines()))
    import numpy as np
    with tempfile.TemporaryDirectory() as d:
        wd=Path(d)/'histoire'
        shutil.copytree(src,wd,ignore=shutil.ignore_patterns('*.csv','*.svg','*.html','history-*.npz','__pycache__'))
        dest=wd.parent/'loi'
        (dest/'mesures').mkdir(parents=True)
        for p in ['trial.py','last_test.py']+['mesures/'+k+'-'+s+'.npz' for k in ['stage','new'] for s in ['qb','qi']]:
            shutil.copyfile(old/p,dest/p)
        def execute(f):
            subprocess.run([sys.executable,'-B',f+'.py'],cwd=wd,env=env,check=True)
            print('recomputed',f,flush=True)
        for f in ['replay','social','center','coalitions','readout','effects','dialog','readtrace','transport','figure','atlas']:
            execute(f)
        # Exact artificial nullspace from an FP32 file is a sensitivity test, not the proof.
        if '--rounding' in sys.argv: execute('decode')
        verified=0
        for p in src.glob('*.csv'):
            if p.name in ['rank.csv','identification.csv'] and '--rounding' not in sys.argv:continue
            checkcsv(p,wd/p.name);verified+=1
        for s in ['qb','qi']:
            p='history-'+s+'.npz'
            with np.load(src/p) as a,np.load(wd/p) as b:
                assert np.array_equal(a['labels'],b['labels']) and np.allclose(a['H'],b['H'],rtol=1e-8,atol=1e-10)
        for p in ['Trajectoires.svg','Explorer.html']:
            assert (wd/p).read_bytes()==(src/p).read_bytes()
        print('verified',verified,'tables, 2 trajectory files and 2 figures')
if __name__=='__main__':run()
