"""C198. Rebuild supplied catalogues, before and after a single transcription error."""
from rigidite import *
import numpy as np
def generate(out):
    Z=[]
    for n in (24,36):
        for k in range(19600,19632):
            F=list(map(int,np.random.default_rng(k).permutation(128)[:n]))
            pool=[(x,j) for x in F for j in range(7) if (x^(1<<j)) not in F]
            pool.sort(key=lambda t:(tuple(1-2*((t[0]>>j)&1) for j in range(7)),t[1]))
            x,j=pool[np.random.default_rng([198,n,k]).integers(len(pool))]
            G=F.copy();G[F.index(x)]^=1<<j
            for kind,V in [('intact',F),('bit',G)]:
                Z.append(dict(n=n,subset=k,kind=kind,catalogue=' '.join(map(str,V))))
    write(Z,out/'listes.csv')
if __name__=='__main__':
    if '--check' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            generate(Path(td))
            assert (Path(td)/'listes.csv').read_bytes()==(ROOT/'listes.csv').read_bytes()
    else:generate(ROOT)
