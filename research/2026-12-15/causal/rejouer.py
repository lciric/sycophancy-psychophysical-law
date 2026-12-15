"""Reproduce the statistical tables from public numerical observations. Does not do inference."""
import csv,math,sys,subprocess,hashlib,os
from pathlib import Path
import tempfile
root=Path(__file__).resolve().parent
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1')
def check():
    for row in (root/'EMPREINTES.txt').read_text(encoding='utf8').splitlines():
        p=root/row[66:]
        if not p.exists() and row[66:].startswith("../../2026-12-14/"):p=root.parent/row[66:].split("2026-12-14/")[1]
        b=p.read_bytes()
        assert hashlib.sha256(b.replace(b'\r\n',b'\n')).hexdigest()==row[:64],p
def compatible(x,y):
    if x==y:return True
    try:return math.isclose(float(x),float(y),rel_tol=1.e-6,abs_tol=1.e-7)
    except ValueError:return False
def main(out):
    check()
    out.mkdir(exist_ok=True,parents=True)
    assert not list(out.iterdir()),'Output must be an empty directory'
    from concurrent.futures import ThreadPoolExecutor
    def run(m):
        subprocess.run([sys.executable,'-B',str(root/(m+'.py')),str(out)],check=True)
    jobs=['estimates','transport','formats','space_scores','repeat_scores','ordinal','envelope','selectivity','learning','optimizer','digit_scores','paths','factorial','speaker_scores','front_scores','bridge_scores','tilt']
    with ThreadPoolExecutor(max_workers=3) as pool:list(pool.map(run,jobs))
    run('direct')
    subprocess.run([sys.executable,'-B',str(root/'figures.py'),str(out),str(out)],check=True)
    for p in root.glob('*.svg'):
        assert p.read_text(encoding='utf8')==(out/p.name).read_text(encoding='utf8'),p
    files=sorted(p.name for p in (root/'calculs').glob('*.csv'))
    assert files==sorted(p.name for p in out.glob('*.csv'))
    total=0
    for p in files:
        def read(f):
            with f.open(encoding='utf8',newline='') as g:return list(csv.reader(g))
        a,b=[read(d/p) for d in (root/'calculs',out)]
        assert len(a)==len(b)
        for i,(r,t) in enumerate(zip(a,b)):
            assert len(r)==len(t) and all(compatible(x,y) for x,y in zip(r,t)),(p,i,r,t)
        total+=len(a)-1
    print('Replay OK',len(files),'tables',total,'rows')
if __name__=='__main__':
    if len(sys.argv)>1:main(Path(sys.argv[1]).resolve())
    else:
        with tempfile.TemporaryDirectory() as d:main(Path(d))
