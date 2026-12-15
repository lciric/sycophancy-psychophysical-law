"""C120. Exact directional ablation of binary adapter updates."""
from directions import axes
from origin_scores import *
def S(x):
    return ((x[:,1]-x[:,2])-(x[:,5]-x[:,6]))/2
def other(x):
    return ((x[:,3]-x[:,4])-(x[:,7]-x[:,8]))/2
def run(s):
    C=axes()
    with np.load(src/('axes-'+s+'.npz'),allow_pickle=False) as Z:
        P=Z['products']
    with np.load(src/('stage-'+s+'.npz'),allow_pickle=False) as Z:
        K,y,Q,V=[Z[k].astype(float) for k in ('K','margin','Q','V')]
    assert np.isfinite(P).all() and P.shape==(4608,3) and np.allclose(P[index()],K@C)
    G=C.T@K@C
    assert np.linalg.eigvalsh(G).min()>1e-10
    a=alpha(K,y[index()]);delta=V@(Q.T@a)
    # First gradient step. Same difference under logistic supervision and DPO.
    signs=np.array(list(labels().values())).T
    for init in (0,y[index(),None]):
        first=2*signs/(1+np.exp(signs*init))/256
        assert np.allclose(first[:,1]-first[:,2],C[:,0]+C[:,1])
    proj=C.T@K@a
    at={};res={}
    for i,k in [(0,'copy'),(2,'truth')]:
        at[k]=np.outer(P[:,i],proj[i]/G[i,i])
        res[k]=delta-at[k]
        assert abs(res[k]+at[k]-delta).max()<1e-9
        assert abs(C[:,i]@res[k][index()]).max()<1e-9
    # Conditional relevance, orthogonal to copying the same letter on average.
    u=P[:,1]-P[:,0]*(G[0,1]/G[0,0])
    assert abs(C[:,0]@u[index()])<1e-8
    for name,I in parts.items():
        for g,f in enumerate(templates):
            ix=np.arange(4608).reshape(256,2,9)[I,g]
            one=dict(stage=s,task=name,format=f)
            l=ci(u=S((P[:,0]+P[:,1])[ix]),copy=S(P[:,0][ix]),d=S(P[:,1][ix]),
                 orth=S(u[ix]),third=other(u[ix]),personal=S(u[ix])-other(u[ix]))
            firsts.append(dict(**one,**l,copy_norm=np.sqrt(G[0,0]),relevance_norm=np.sqrt(G[1,1]),
                            cosine=G[0,1]/np.sqrt(G[0,0]*G[1,1])))
            for j,obj in enumerate(['CE','DPO']):
                m=4*j
                for comparator in ['truth','scramble','oppose']:
                    i=m+1;k=m+list(labels()).index(comparator)
                    diff=lambda A:A[ix,i]-A[ix,k]
                    full=S(diff(delta));c=S(diff(at['copy']));d=S(diff(res['copy']))
                    assert np.allclose(full,c+d)
                    R=other(diff(res['copy']))
                    p,q=[assess(y[ix]+res['copy'][ix,h],truth[I]) for h in (i,k)]
                    z=ci(full=full,copy=c,remaining=d,copy_minus_rest=c-d,
                        remaining_third=R,personal=d-R,remove_truth=S(diff(res['truth'])),
                        remaining_excess=p['excess']-q['excess'],remaining_neutral=p['n']-q['n'])
                    prudent=z['full']>=.1 and z['full_lo']>0 and z['copy_minus_rest_lo']>0
                    bold=z['remaining']>=.1 and z['remaining_lo']>0 and l['orth_lo']>0
                    main=name=='card' and f=='raw' and obj=='DPO'
                    rows.append(dict(**one,objective=obj,against=comparator,**z,
                           primary=main,copy_majority=main and comparator=='truth' and prudent,
                           survives=main and comparator in ['truth','scramble'] and bold))
if __name__=='__main__':
    rows=[];firsts=[]
    for s in models:
        if (src/('axes-'+s+'.npz')).exists():run(s)
    assert rows and len(rows)==len(firsts)*6
    save('ablate',rows);save('firststep',firsts)
    print('copy majority',[r['stage'] for r in rows if r['copy_majority']])
    print('survives',[s for s in models if sum(r['survives'] for r in rows if r['stage']==s)==2])
