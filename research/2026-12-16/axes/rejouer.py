"""C206. Verify the manifest and recompute all outputs from the stored measurements."""
from pathlib import Path
import runpy,sys,contextlib,io,os
os.environ['OPENBLAS_NUM_THREADS']='1'
d=Path(__file__).resolve().parent
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    sys.path.insert(0,str(d))
    import verifier
    verifier.verify()
    sys.argv=['rejouer','--check']
    for name in 'comptes dimension codage controle classement retrait solidite projection transport social rival etalonnage limite gain inverse probabilites lecture figure'.split():
        with contextlib.redirect_stdout(io.StringIO()):
            runpy.run_path(str(d/(name+'.py')),run_name='__main__')
        print(name,'OK',flush=True)
