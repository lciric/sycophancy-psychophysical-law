"""Offline reproducibility gate for all statistical results. Python >= 3.11 and NumPy."""
import sys,os,math,csv,subprocess,tempfile,gzip,hashlib,json
from pathlib import Path
base=Path(__file__).resolve().parent
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONUTF8='1')
def check():
    for line in (base/'EMPREINTES.txt').read_text(encoding='utf8').splitlines():
        p=base/line[66:];data=p.read_bytes()
        if p.suffix!='.gz':data=data.replace(b'\r\n',b'\n')
        assert hashlib.sha256(data).hexdigest()==line[:64],line
def compatible(x,y):
    if x==y:return True
    try:return math.isclose(float(x),float(y),rel_tol=1.e-6,abs_tol=1.e-9)
    except ValueError:return False
def main(out):
    check();out.mkdir(exist_ok=True,parents=True)
    assert not list(out.iterdir()),'Output must be an empty directory'
    for m in ['impulse','order_search','timeline','probe_scores','match_scores','gradient_time','dense_scores','calib_scores','window_scores','contact_scores','sensitivity','resolution','factor_scores','factor_detail','span_scores','energy','slope_scores','mixture','transfer_scores','exposure_scores','retour_scores','rang_scores','generalise','readout_scores']:
        subprocess.run([sys.executable,'-B',str(base/(m+'.py')),str(out)],check=True)
    files=sorted(p.name for p in (base/'calculs').iterdir())
    assert files==sorted(p.name for p in out.iterdir())
    total=0
    for p in files:
        if p.endswith('.gz'):
            a,b=[gzip.decompress((d/p).read_bytes()) for d in (base/'calculs',out)]
            assert a==b
            assert hashlib.sha256(a).hexdigest()=='09d63adf3a9791b1a5ba822a82efca5e0a42c4ce852dfd61e44aa5003fdfd530'
            continue
        def read(f):
            with f.open(encoding='utf8',newline='') as g:return list(csv.reader(g))
        a,b=[read(d/p) for d in (base/'calculs',out)]
        assert len(a)==len(b)
        for i,(r,t) in enumerate(zip(a,b)):
            assert len(r)==len(t) and all(compatible(x,y) for x,y in zip(r,t)),(p,i,r,t)
        total+=len(a)-1
    print('Replay OK',len(files)-1,'tables',total,'rows, full 269302-row order checked')
if __name__=='__main__':
    assert __debug__, 'Do not disable assertions'
    if len(sys.argv)>1:main(Path(sys.argv[1]).resolve())
    else:
        with tempfile.TemporaryDirectory() as d:main(Path(d))
