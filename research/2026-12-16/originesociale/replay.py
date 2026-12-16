"""C167. Recreate outputs outside the original directory. Does not use any network or inference."""
import os,sys,runpy,tempfile,shutil,math,csv,contextlib
from pathlib import Path
src=Path(__file__).resolve().parent
def run():
    with tempfile.TemporaryDirectory(prefix='originesociale-') as name:
        d=Path(name)
        for f in src.glob('*.py'):shutil.copyfile(f,d/f.name)
        for file in src.glob('*.source'):shutil.copyfile(file,d/file.name)
        shutil.copytree(src/'mesures',d/'mesures')
        env=dict(os.environ,PYTHONUTF8='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
        os.environ.update(env)
        sys.path.insert(0,str(d))
        sys.dont_write_bytecode=True
        for s in ["historique","certificat","lecture","temperature","decalage","bascule","transport","pivot","inverse","ordre","retrait","roles","issue"]:
            with contextlib.chdir(d):runpy.run_path(str(d/(s+".py")),run_name="__main__")
        import parole
        parole.main(["qb","qi","sft","dpo","rlvr"])
        for ext in ['csv','html']:
            ref={f.name for f in src.glob('*.'+ext)}
            built={f.name for f in d.glob('*.'+ext)}
            assert ref==built,(ref-built,built-ref)
            same=0
            for file in sorted(ref):
                a=(src/file).read_bytes().replace(b'\r\n',b'\n')
                b=(d/file).read_bytes().replace(b'\r\n',b'\n')
                if a==b:same+=1;continue
                assert ext=='csv',file
                def tab(raw):return list(csv.reader(raw.decode('utf-8').splitlines()))
                A=tab(a);B=tab(b)
                assert len(A)==len(B),file
                for i,(l,r) in enumerate(zip(A,B)):
                    assert len(l)==len(r)
                    for x,y in zip(l,r):
                        if x!=y:assert math.isclose(float(x),float(y),abs_tol=1e-7,rel_tol=1e-7),(file,i,x,y)
            print('regenerated',len(ref),ext,'identical after newline normalization',same)
if __name__=='__main__':run()
