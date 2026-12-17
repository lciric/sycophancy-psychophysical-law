"""C211. Removing the weak cue, changing the observation point and breaking the bijection."""
from polar import *
from certificat import SCALE
from collections import Counter
def run(A,B):
    return match(-(B@A.T))
def blend(Y,f):
    Z=Y.copy();Y0,Y1=Y[weak],Y[weak^9]
    Z[weak]=(Y0+Y1)/2+f*(Y0-Y1)/2
    Z[weak^9]=(Y0+Y1)/2-f*(Y0-Y1)/2
    return Z
def quant(X,n):return np.rint(X*(2.**n))/(2.**n)
def records():
    X,Y=[np.array(t['A']) for t in banks()[:2]]
    for s,t in [(0,1),(1,0)]:
        yield s,t,X,Y
        X,Y=Y,X
def main():
    H=[];Z=[];P=[];W=[]
    for s,t,X,Y in records():
        A=polar(X,16)
        # Compare transformation on the source, target or both. Preserve ties explicitly.
        for n in range(0,21):
            x=quant(X,n);y=quant(Y,n);a=polar(x,16)
            for name,R,S in [('target',A,y),('refit',a,Y),('stored',quant(A,n),Y),('both',a,y)]:
                pred=run(R,S)
                # With ties, the raw count for one solver is not an identification certificate.
                C=S@R.T
                adv=match(-C+np.eye(len(C))*1e-12)
                z=score(I,pred)
                H.append(dict(s=s,t=t,stage=name,precision=n,unique_a=len(np.unique(R,axis=0)),unique_y=len(np.unique(S,axis=0)),
                         stable=int(np.all(adv==I)),**z))
        print(s,t,[(k,[r['precision'] for r in H if r['stage']==k and r['s']==s and r['stable']][:2]) for k in ('target','refit','stored','both')])
        for k in range(17):
            U,L,V=np.linalg.svd(cp(X),full_matrices=False)
            a=cp(X)-(U[:,:k]*L[:k])@V[:k]
            if k<16:
                for kind,R in [('drop',a),('truncate',polar(X,k+1))]:
                    p=run(R,Y)
                    Z.append(dict(s=s,t=t,kind=kind,k=k if kind=='drop' else k+1,**score(I,p)))
        for f in [-1,0,1e-6,1e-4,.001,.01,.1,.25,.5,1,2,4,8,16]:
            R=blend(Y,f);C=R@A.T
            p=match(-C)
            shift=match(-C+np.eye(128)*1e-12)
            W.append(dict(s=s,t=t,multiplier=f,unique=len(np.unique(R,axis=0)),adverse=sum(shift==I),
                      objective_gain=rnd((C[I,p]-np.diag(C)).sum()),**score(I,p)))
        for k in range(128):
            J=I[I!=k];j=J
            R=polar(X[j],16)
            for name,p in [('both_recomputed',j[run(R,Y[j])]),('both_fixed',j[run(A[j],Y[j])]),
                 ('target_only',run(A,Y[j])),('target_centered',run(A,cp(Y[j])))]:
                P.append(dict(s=s,t=t,missing=k,mode=name,hits=int((p==j).sum()),omitted=int(k not in p),
                         exact=int((p==j).all())))
        print([(n,sum(d['exact'] for d in P if d['mode']==n and d['s']==s)) for n in ['both_recomputed','both_fixed','target_only','target_centered']])
    write('arrondis',H);write('retraits',P);write('signal',W);write('dimensions',Z)
if __name__=='__main__':main()
