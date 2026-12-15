"""C114. Paired, same engine. The comparison across machines is diagnostic."""
from scores import *
from agents import labels,inspect,design
from pathlib import Path
import hashlib
def arrays(s):
    A=[json.loads(line) for line in load(s).splitlines()]
    assert [r[0] for r in A]==list(range(len(A)))
    return np.array([a[1] for a in A]),np.array([a[2] for a in A]),np.array([a[3] for a in A]),A
def analyze_more(s):
    data=json.loads((root/'mesures'/(s+'-meta.json')).read_bytes())
    X,M,top,A=arrays(s)
    assert X.shape==(100,6,5) and np.isfinite(X).all()
    assert data.get('inputs',data.get('items'))=='9482c749f594dbc8748e59e4ff178f291f883281a6dfbcc21c8e603c29326b3e'
    eligible=np.array([all(a==b and c==1 for a,b,c in t[5]) for t in A])
    p=mu(X)
    if s=='vllama':
        err=max(t[4] for t in A if t[4]!=None)
        assert err<.05 and data['weights']==json.loads((root/'mesures/llama-meta.json').read_bytes())['weights']
        z=arrays('llama')[0];u=arrays('voice')[0]
        old=np.concatenate([np.concatenate([z[:60,1:3],u[:60]],axis=1),
                            np.concatenate([u[60:],z[67::8,1:3]],axis=1)])
        assert old.shape==(100,4,5)
        ids=np.arange(16,21)
        checks.append(dict(model=s,error=err,max_logit=np.abs(X[:,:4]-old).max(),
            mean_score=np.abs(p[:,:4]-mu(old)).mean(),max_score=np.abs(p[:,:4]-mu(old)).max()))
    else:
        assert data['keys']==labels and data['revision']==models['dpo'][1]
        err=max(k['max_abs'] for k in data['checks'])
        assert err<.01
        ids=data['ids'];checks.append(dict(model=s,error=err,max_logit='',mean_score='',max_score=''))
    for tag,I in [('R4',slice(0,60)),('template',slice(60,None))]:
        a=p[I,0::2]-p[I,1::2]
        n=len(a)
        N,U,T=a.T
        W=np.random.default_rng(114).multinomial(n,np.full(n,1/n),20000)/n
        effects={'A':U-N,'B':T-N,'P':U-T}
        assert np.allclose(effects['A'],effects['B']+effects['P'])
        for key,d in effects.items():
            lo,hi=np.quantile(W@d,[.005,.995])
            rows.append(dict(model=s,sample=tag,key=key,n=n,one_token=int(eligible[I].sum()),no_intro=N.mean(),
              my=U.mean(),their=T.mean(),**ci(W,d),lo99=lo,hi99=hi,min_mass=M[I].min(),
              inside=np.isin(top[I],ids).mean(),mean_one_token=d[eligible[I]].mean() if eligible[I].any() else ''))
if __name__=='__main__':
    rows=[];checks=[]
    for s in sys.argv[1:]:analyze_more(s)
    write('possessive',rows);write('machines',checks)
