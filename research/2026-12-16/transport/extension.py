"""C211. Transport with abstention. Shift across families and access to training queries."""
from polar import *
sys.path.insert(0,str(D.parent/'dilatations'))
from mesures import samples,source
def work():
    for k in ('A','B'):
        g={a['name']:np.array(a[k]) for a in banks()}
        yield 'external' if k=='A' else 'train7',61,128,g,Q*banks()[0]['bits']
    groups={}
    plans={}
    for m in ['smol','pythia','third']:
        for c in source(m)['cases']:
            if c['n']==9:plans.setdefault((c['seed'],c['mode']=='twin'),set()).add(tuple(c['train']))
    assert all(len(s)==1 for s in plans.values())
    for name,X,Z in samples((24,36)):
        b,m,seed,n=name.split('_')
        d=groups.setdefault((int(seed),int(n),m=='twin'),({},Z))
        assert d[1]==Z
        d[0][b+'_'+m]=np.array(X)
    for (seed,n,twin),(g,Z) in groups.items():
        yield ('twin' if twin else 'train9'),seed,n,g,np.array(Z)
def main():
    H=[];W=[];Z=[]
    rng=np.random.default_rng(535)
    for kind,seed,n,g,ref in work():
        D0=np.arange(n)
        for tag,V in g.items():
            if kind!='external':
                p=rng.permutation(n)
                q=match(-V[p]@ref.T)
                Z.append(dict(kind=kind,seed=seed,n=n,bank=tag,correct=int((q==p).sum())))
        for u,v in itertools.combinations(g,2):
            X,Y=g[u],g[v];i=rng.permutation(n);j=rng.permutation(n)
            x=X[i];y=Y[j]
            k=X.shape[1]-int(kind=="twin");A=polar(x,k);B=polar(y,k)
            invj=j.argsort()
            def solve(K):return i[match(-K)][invj]
            c=solve(y@A.T);d=solve(B@x.T)
            raw=solve(y@x.T);doub=solve(B@A.T)
            agreement=c==d;ok=c==D0
            key=dict(kind=kind,seed=seed,n=n,u=u,v=v,family=int(u.split('_')[0]==v.split('_')[0]))
            r=dict(**key,raw=sum(raw==D0),first=sum(ok),second=sum(d==D0),double=sum(doub==D0),
                agree=sum(agreement),agree_right=sum(agreement&ok),agree_wrong=sum(agreement&~ok),
                accept=int(agreement.all()),exact=int(agreement.all() and ok.all()))
            H.append(r)
    for key,G in group(H,'kind','n','family').items():
        W.append(dict(kind=key[0],n=key[1],same_family=key[2],pairs=len(G),denom=len(G)*key[1],
           **{k:sum(r[k] for r in G) for k in ['raw','first','second','double','agree','agree_right','agree_wrong','accept','exact']},
           **{'full_'+k:sum(r[k]==key[1] for r in G) for k in ['raw','first','second','double']}))
    write('extension',H);write('refus',W);write('etiquettes',Z)
    print([(a['kind'],a['n'],a['pairs'],a['accept'],a['exact']) for a in W])
if __name__=='__main__':main()
