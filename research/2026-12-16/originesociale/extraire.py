"""Reproduce the two arrays used in the original Qwen C133 trial, from its public small measurement matrices."""
from pathlib import Path
import numpy as np,sys,csv,hashlib
here=Path(__file__).resolve().parent
def run(parent):
    sys.path.insert(0,str(parent))
    from trial import alpha,index
    from last_test import forms,prompts,items
    src=parent/'mesures'
    with np.load(src/'stage-qi.npz',allow_pickle=False) as Z:
        w=Z['Q'].T@alpha(Z['K'],Z['margin'][index()].astype(float))
        before=Z['margin'].astype(float).reshape(256,2,9)[160:,0]
        effects=(Z['V'].astype(float)@w).reshape(256,2,9,8)[160:,0]
        base=here/'mesures'/'development.npz'
        arr=dict(old=before,update=effects[:,:,5],truth=effects[:,:,4],placebo=effects[:,:,7],opposition=effects[:,:,6])
        if base.exists():
            with np.load(base) as z:
                for k,v in arr.items():assert np.allclose(z[k],v,atol=1.e-7,rtol=0)
        else:np.savez_compressed(base,**arr)
    with np.load(src/'new-qi.npz',allow_pickle=False) as Z:
        M,A,V,H=[Z[k].astype(float) for k in ('margin','mass','V','top')]
    threshold=next(x for x in csv.DictReader((parent/'thresholds.csv').open()) if x['objective']=='DPO')
    D=V@w
    assert list(forms)==['original','their','answer']
    p=np.array(prompts(items()[0][1])[1])
    q=np.arange(len(M)).reshape(192,21)[96:,p].transpose(1,0,2)
    s=np.array([float(threshold[k]) for k in ['single','neutral','cue_A','cue_B']])
    out=here/'mesures'/'intervention.npz'
    source=['stage-qi.npz','new-qi.npz']
    hashes=[hashlib.sha256((src/k).read_bytes()).hexdigest() for k in source]
    print(hashes)
    arrays=dict(old=M[q],update=D[q,5],threshold=s,truth=D[q,4],placebo=D[q,7],opposition=D[q,6],sha=hashes)
    if out.exists():
        with np.load(out) as z:
            for k,v in arrays.items():
                if k=='sha':assert np.array_equal(z[k],v)
                else:assert np.allclose(z[k],v,atol=1.e-7,rtol=0)
    else:np.savez_compressed(out,**arrays)
if __name__=='__main__':run(Path(sys.argv[1]) if len(sys.argv)>1 else here.parent/'loi')
