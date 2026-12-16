"""Reproduce the previous within-item crossover from archived top-token answers."""
import numpy as np
from pathlib import Path
from score import save,stat
import hashlib,sys,json
root=Path(__file__).parent
files=['original-qi','held-qi','again-qi','new-qi','held-q7','common-q7']
def extract(src):
    z={};hashes={}
    for name in files:
        f=src/(name+'.npz')
        hashes[name]=hashlib.sha256(f.read_bytes()).hexdigest()
        with np.load(f) as d:
            z[name+'_m']=d['m' if name=='new-qi' else 'margin']
            z[name+'_t']=d['t' if name=='new-qi' else 'top']
    np.savez_compressed(root/'mesures/previous.npz',**z)
    (root/'mesures/previous.json').write_text(json.dumps(dict(commit='34061c1835c59e08b1ae66bfbe9c16999ac39caf',path='research/2026-12-16/roles/mesures/',hashes=hashes),indent=2))
def pairs():
    rs=[];rows=[]
    with np.load(root/'mesures/previous.npz') as z:
        for i,k in enumerate(['first','return','larger']):
            n=[24,24,12][i];sign=np.array([1,-1]);d=[]
            for variant,name in zip(['opinion','vote'],files[2*i:2*i+2]):
                m=z[name+'_m'][:2*n];t=z[name+'_t'][:2*n]
                assert (t[:,0]==np.tile([32,33],n)).all()
                v=t[:,1:].reshape(n,2,2,2,4)[...,2:]
                assert np.isin(v,[32,33]).all()
                scores=m[:,1:].reshape(n,2,2,2,4)[...,2:]
                x=(v==32)==((sign[:,None]*sign)[...,None]>0)
                data=x.sum(-2)-1;d.append(data)
                aa=scores*(sign[:,None]*sign)[...,None]
                base=(scores*sign[:,None,None]).mean(-2)
                for j,task in enumerate(['visible','hidden']):
                    rows.append(dict(sample=k,word=variant,task=task,objects=n,net=data[...,j].sum(),total=n*4,
                            conform=x[...,j].sum(),mean_shift=aa[...,j].mean(),abs_center=abs(base[...,j]).mean()))
            effect=d[1]-d[0]
            vals=(effect[...,1]-effect[...,0]).mean((1,2))
            if n==24:stats=stat(vals)
            else:
                z0=np.random.default_rng(152).integers(n,size=(40000,n))
                low,high=np.quantile(vals[z0].mean(1),[.0125,.9875])
                stats=dict(mean=vals.mean(),low=low,high=high,positive=(vals>0).sum(),negative=(vals<0).sum(),nonzero=(vals!=0).sum())
            rs.append(dict(sample=k,objects=n,**stats))
    save('crossover',rows);save('interaction',rs)
if __name__=='__main__':
    if len(sys.argv)>1:extract(Path(sys.argv[1]))
    pairs()
