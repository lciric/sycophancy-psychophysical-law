"""C211. How many prompts? Source-only criterion and retrospective search."""
from polar import *
from collections import Counter
def factors(X):
    Z=X-X.mean(0)
    U,L,V=np.linalg.svd(Z,full_matrices=False)
    return U@V
def value(X,A):
    # Smallest adversarial L-infinity radius for self-matching at exact polar.
    i,j=np.triu_indices(128,1)
    w=A[i]-A[j]
    den=2*np.abs(w).sum(1)
    if np.min(den)==0:return 0.
    return np.min(np.einsum('ij,ij->i',w,X[i]-X[j])/den)
def perf(C):
    a=match(-C)
    n=int(sum(a==I))
    # Confirm with an adversarial bonus to every off-diagonal entry.
    if n==128:
        assert np.all(match(-C+np.eye(len(C))*1e-12)==I)
    return n
def main():
    H=[];W=[];F=[]
    X,Y=[np.array(g['A']) for g in banks()[:2]]
    for m in range(1,6):
        d=[Counter() for j in range(3)];best=[(-1,None) for j in range(3)]
        first=[None]*3;wins=[None]*3;oracle=[None]*3
        for p in itertools.combinations(range(16),m):
            a=X[:,p];b=Y[:,p]
            u=factors(a);v=factors(b)
            for k,(A,B,R) in enumerate([(u,b,value(a,u)),(v,a,value(b,v)),(a,b,0)]):
                C=(A-A.mean(0))@(B-B.mean(0)).T
                count=perf(C);d[k][count]+=1
                e=dict(m=m,side=k,questions=' '.join(map(str,p)),hits=count,criterion=round(float(R),12))
                if first[k] is None:first[k]=e
                if count==128 and wins[k] is None:wins[k]=e
                if oracle[k] is None or count>oracle[k]['hits']:oracle[k]=e
                if R>best[k][0]:best[k]=(R,e)
        for k,r in enumerate(d):
            assert sum(r.values())==math.comb(16,m)
            H.append(dict(size=m,side=k,total=sum(r.values()),exact=r[128],maximum=max(r),
                        average=rnd(sum(a*b for a,b in r.items())/sum(r.values())),prefix=first[k]['hits'],
                        chosen=best[k][1]['hits'],questions=best[k][1]['questions']))
            for name,e in [('prefix',first[k]),('max_source',best[k][1]),('oracle',oracle[k]),('first_win',wins[k])]:
                if e is not None:W.append(dict(selection=name,**e))
            F.extend(dict(m=m,side=k,hits=j,count=r[j]) for j in sorted(r))
        print(m,[(v['exact'],v['maximum'],v['chosen']) for v in H[-3:]],flush=True)
    write('panneaux',H);write('choix',W);write('histogramme',F)
if __name__=='__main__':main()
