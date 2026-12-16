"""C165 extraction. The features are from the Qwen C119 and C133 previous local public measurement archive."""
from pathlib import Path
import numpy as np,sys,hashlib
here=Path(__file__).resolve().parent
def run(parent):
    sys.path.insert(0,str(parent))
    from trial import labels
    from last_test import forms,prompts,items
    src=parent/'mesures'
    with np.load(here/'mesures'/'intervention.npz') as z:
        sig=z['sha']
    for k,file in enumerate(['stage-qi.npz','new-qi.npz']):
        assert sig[k]==hashlib.sha256((src/file).read_bytes()).hexdigest()
    with np.load(src/'stage-qi.npz') as z:
        Q=z['Q'].astype(float);K=z['K'].astype(float)
    with np.load(src/'new-qi.npz') as z:
        V=z['V'].astype(float).reshape(192,21,-1)
    p=prompts(items()[0][1])[1][0]
    M=V[96:][:,p].reshape(864,-1)@Q.T
    assert M.shape==(864,256) and K.shape==(256,256)
    print(Q.shape, np.linalg.cond(M),np.linalg.eigvalsh(K)[[0,-1]])
    file=here/'mesures'/'kernel.npz'
    y=labels()
    raw=dict(K=K,M=M,truth=y['truth'],update=y['agree'],opposition=y['oppose'],placebo=y['scramble'])
    if file.exists():
        with np.load(file) as z:
            for k,v in raw.items():assert np.allclose(z[k],v,atol=1.e-9,rtol=0)
    else:np.savez_compressed(file,**raw)
if __name__=='__main__':run(Path(sys.argv[1]) if len(sys.argv)>1 else here.parent/'loi')
