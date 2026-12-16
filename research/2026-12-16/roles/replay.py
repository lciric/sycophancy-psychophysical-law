"""C149. Recreate outputs outside the original directory. Does not use any network or inference."""
import os,sys,subprocess,tempfile,shutil,hashlib,zipfile,math,csv
from pathlib import Path
src=Path(__file__).resolve().parent
def run():
    with tempfile.TemporaryDirectory(prefix='roles-') as name:
        d=Path(name)
        for f in src.glob('*.py'):shutil.copyfile(f,d/f.name)
        shutil.copytree(src/'mesures',d/'mesures')
        env=dict(os.environ,PYTHONUTF8='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
        for s in ['score','backscore','protect','validate','neighbors','losses','whoscore','geometry','switch','replication','namereturn','audit','figure']:
            subprocess.run([sys.executable,'-B',s+'.py'],cwd=d,env=env,check=True)
        for ext in ['csv','svg']:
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
