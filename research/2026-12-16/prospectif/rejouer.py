"""Recompute the CSV results offline in a private temporary directory. Uses no PyTorch, no weights, no network."""
import os,sys,runpy,csv,hashlib,shutil,tempfile,io,contextlib,math
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
src=Path(__file__).resolve().parent
def compare(a,b):
    if a.read_bytes()==b.read_bytes():return 'identique'
    def rows(p):return list(csv.reader(p.open(encoding='utf-8-sig',newline='')))
    u,v=rows(a),rows(b)
    assert len(u)==len(v),a
    for i,(l,r) in enumerate(zip(u,v)):
        assert len(l)==len(r),a
        for j,(x,y) in enumerate(zip(l,r)):
            if x!=y:assert math.isclose(float(x),float(y),abs_tol=1.e-8,rel_tol=1.e-6),(a,i,j,x,y)
    return 'tolérance numérique'
def main():
    if (src/'SHA256SUMS').exists():
        for l in (src/'SHA256SUMS').read_text('utf8').splitlines():
            v,n=l.split('  ',1)
            assert hashlib.sha256((src/n).read_bytes()).hexdigest()==v,n
    sys.argv=sys.argv[:1]
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td)
        for f in src.glob('*.py'):shutil.copyfile(f,tmp/f.name)
        for sub in ['mesures']:shutil.copytree(src/sub,tmp/sub)
        sys.path.insert(0,str(tmp))
        for name in ['reparer','sansliste','etoile','reconstruction','mechanism_eval','bridge_eval','lexical_eval','choix_eval','social_eval','bilingue_eval','historique','synthese']:
            with contextlib.redirect_stdout(io.StringIO()):
                runpy.run_path(str(tmp/(name+'.py')),run_name='__main__')
            print(name,'OK',flush=True)
        tables={p.name for p in tmp.glob('*.csv')}
        assert tables=={p.name for p in src.glob('*.csv')},tables.symmetric_difference({p.name for p in src.glob('*.csv')})
        a=[compare(src/f,tmp/f) for f in sorted(tables)]
        print(len(a),'tableaux vérifiés dont',a.count('identique'),'identiques octet par octet')
if __name__=='__main__':main()
