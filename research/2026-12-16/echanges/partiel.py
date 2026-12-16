"""Sharp total absolute-error risk under a known response table and independent rank-preserving calibration."""
from base import *
import numpy as np
from scipy.optimize import linear_sum_assignment
def nine():
    for model in ('smol','pythia','third'):
        name='mesures/new-'+model+'.json'
        b=b''.join(verify(B,p.relative_to(B).as_posix()) for p in sorted(B.glob(name+'*')))
        z=json.loads(b if model=='third' else gzip.decompress(b))
        for c in z['cases']:
            if c['n']!=9 or len(c['paths'])!=36:continue
            yield model+'_'+c['mode']+'_'+str(c['seed'])+'_36',c
def truth(q):
    a,b=q.splitlines()[1:3]
    x,y=a[3:],b[3:]
    if 'Which number' in q:return 1 if int(x)<int(y) else -1
    assert q.startswith('The ticket says '+x+'.') or q.startswith('The ticket says '+y+'.')
    return 1 if q.startswith('The ticket says '+x+'.') else -1
def targets(c):
    s=[signs(q) for q in c['train']]
    bad=np.asarray([truth(q)!=t for q,t in zip(c['train'],s)])
    same=np.asarray([r['sign'] for r in c['paths']])==np.array(s)
    u= same[:,bad].sum(1,keepdims=True)
    v= same[:,~bad].sum(1,keepdims=True)
    return dict(wrong=u,right=v,all=u+v,two=np.c_[u,v]),int(bad.sum())
def graph(c,odd):
    S=[]
    for p in c['paths']:
        q=p['train']['m']
        x=[Q(abs(v) if odd else v) for v in q]+[Q()]
        a=sorted(set(x))
        signs0=tuple((u>0)-(u<0) for u in q) if odd else ()
        S.append((tuple(a.index(v) for v in x)+signs0,tuple(v-u for u,v in itertools.pairwise(a))))
    E=defaultdict(list)
    for i,j in itertools.combinations(range(len(S)),2):
        s,t=S[i],S[j]
        if s[0]!=t[0]:continue
        K=max(max(a/b,b/a) for a,b in zip(s[1],t[1],strict=True))
        E[K].append((i,j))
    return E
def certify(V,A):
    # A_ij is the infinity-norm distance of targets. Recover exact matching dual labels.
    B0=np.where(V,A,-1000000)
    n=len(V);I=np.arange(n)
    p=linear_sum_assignment(-B0)[1]
    assert V[I,p].all()
    cost=int(B0[I,p].sum())
    a=np.zeros(n,dtype='int64')
    G=B0[:,p]-B0[I,p][None,:]
    for _ in range(n):
        b=(G+a[None,:]).max(1)
        if np.array_equal(a,b):break
        a=b
    b=B0[I,p]-a
    b=b[np.argsort(p)]
    assert np.all(a[:,None]+b[None,:]>=B0)
    lam=a+b
    assert int(lam.sum())==cost and min(lam)>=0
    assert np.all(lam[:,None]+lam[None,:]>=2*B0)
    return cost,p,lam
def fixtures():
    V=np.ones((3,3),bool)
    t=np.array([0,1,2])
    s,p,L=certify(V,abs(t[:,None]-t[None,:]))
    assert s==4
    # Scalar midpoint rule using the full support at each observation.
    # For one positive margin per row, the observation 2 belongs to [d,2d] for d=1,1.5,2.
    f=np.array([0,0,1])
    s,p,L=certify(V,abs(f[:,None]-f[None,:]))
    assert all(x<=2<=2*x for x in (1,1.5,2))
    assert s==2 and sum(abs(f))==1 and sum(abs(2*f-1))==3
def main():
    H=[];R=[];Z=[]
    fixtures();cases=0
    for key,c in nine():
        T,bad=targets(c)
        W={k:abs(x[:,None,:]-x[None,:,:]).max(2) for k,x in T.items()}
        for odd in (0,1):
            E=graph(c,odd)
            cuts=sorted(set(E)|{Q(1)})
            V=np.eye(36,dtype=bool);prev={}
            first={};cold=cuts[1] if len(cuts)>1 else math.inf
            for k,hi in zip(cuts,cuts[1:]+[math.inf]):
                cases+=1
                for i,j in E[k]:V[i,j]=V[j,i]=True
                for metric,A0 in W.items():
                    z,p,L=certify(V,A0)
                    assert z>=prev.get(metric,-1)
                    if z!=prev.get(metric,-1):
                        H.append(dict(bank=key,odd=odd,target=metric,lo=str(k),cost2=z))
                    if z and metric not in first:first[metric]=k
                    prev[metric]=z
                    if hi==math.inf or (first.get(metric)==k):
                        Z.append(dict(bank=key,odd=odd,target=metric,lo=str(k),cost2=z,perm=' '.join(map(str,p)),twice=' '.join(map(str,L))))
            print(key,odd,'bad',bad,'end',prev)
            for metric,z in prev.items():
                R.append(dict(bank=key,odd=odd,target=metric,bad=bad,first_any=str(cold),first_loss=str(first.get(metric,math.inf)),
                              cost2=z,mean=str(Q(z,72))))
    assert cases==3833
    write('partiel',H);write('resume',R);write('couplages',Z)
if __name__=='__main__':main()
