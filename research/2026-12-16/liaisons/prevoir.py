"""C201. Leave out both parcels associated with a pair of names. Refit for all pair permutations."""
from decision import *
import numpy as np
perm=np.array(list(itertools.permutations(range(6))),int)
def fit(A,B,Y):
    # A has permutation, training pair, presentation, feature. B has one held-out pair.
    n=A.shape[1]*A.shape[2]
    MX=A.mean(axis=1,keepdims=True)
    X=(A-MX).reshape(len(A),n,-1);V=B-MX[:,0]
    scale=np.sqrt(np.mean(X*X,axis=1,keepdims=True))
    scale=np.where(scale>1.e-10,scale,np.inf)
    X=X/scale;V=V/scale
    Y0=Y.mean(axis=0)
    T=(Y-Y0).reshape(n,-1)
    U=X.transpose(0,2,1)
    W=np.linalg.solve(U@X+n*.5*np.eye(X.shape[2]),U@T)
    return np.clip(Y0+V@W,0,1)
def model(P):
    fields=['self','guest','mark']
    if 'reg_bad' in P[0][0]:fields+=['reg','tag']
    arms=[(f,k) for k in ('bad','error_good') for f in fields]
    Y=np.array([[z[f+'_bad'] if k=='bad' else 1-z[f+'_right'] for f,k in arms] for z,*_ in P],float).reshape(6,8,-1)
    def val(j):return np.array([a[j] for a in P]).reshape(6,8,-1)
    X=val(1)
    choices={'m4':val(2),'choice':val(3),'m8':np.concatenate([val(2),val(4)],axis=-1)}
    A={'stratum':np.zeros_like(Y),'base':np.zeros_like(Y)}
    for k in choices:A[k]=np.zeros_like(Y)
    L={k:np.zeros((720,len(arms))) for k in choices}
    for t in range(6):
        j=np.arange(6)!=t
        A['stratum'][t]=Y[j].mean(axis=0)
        A['base'][t]=fit(X[j][None,...],X[t][None,...],Y[j])[0]
        for k,R in choices.items():
            B=np.concatenate([np.broadcast_to(X,(len(perm),6,8,1)),R[perm]],axis=-1)
            preds=fit(B[:,j],B[:,t],Y[j])
            A[k][t]=preds[0]
            L[k]+=((preds-Y[t])**2).sum(axis=1)/48
    brier={k:((x-Y)**2).mean(axis=(0,1)) for k,x in A.items()}
    for k,M in L.items():assert np.max(abs(brier[k]-M[0]))<1.e-12
    return arms,Y,A,L,brier
def metric(a):
    s=np.round(a,12)
    return dict(observed=fmt(s[0]),mean_shuffle=fmt(s.mean()),max_shuffle=fmt(s.max()),
                trials=len(a),less=int((s<s[0]).sum()),upper=fmt((s>=s[0]).mean()))
def average(ag):
    return sum(ag)/len(ag)
def main():
    H=[];D=[];Q0=[];V={};T=[]
    for m,l in itertools.product(MODELS,LANG):
        P=list(panels(m,l))
        arms,Y,A,L,brier=model(P)
        for j,(f,t) in enumerate(arms):
            key=dict(model=m,language=l,arm=f,target=t)
            rec=dict(**key,events=int(Y[:,:,j].sum()))
            rec.update({k:fmt(u[j]) for k,u in brier.items()})
            H.append(rec)
            for k,M in L.items():
                gain=brier['base'][j]-M[:,j]
                D.append(dict(**key,rule=k,**metric(gain)))
                V[m,l,f,t,k]=gain
            for i in range(48):
                X={k:fmt(v[i//8,i%8,j]) for k,v in A.items()}
                T.append(dict(**key,item=i//4,coding=(i//2)%2,wrong_at=i%2,truth=int(Y[i//8,i%8,j]),**X))
        print(m,l,[(k,round(v[0],5)) for k,v in brier.items()],flush=True)
    for f,t,k in itertools.product(('self','guest','mark','reg','tag'),('bad','error_good'),('m4','choice','m8')):
        groups=[m for m in MODELS if (m,'fr',f,t,k) in V]
        bylang=[average([V[m,l,f,t,k] for m in groups]) for l in LANG]
        joint=((bylang[0][:,None]+bylang[1][None,:])*.5).ravel()
        for l,v in zip(('fr','en','both'),bylang+[joint]):
            Q0.append(dict(language=l,arm=f,target=t,rule=k,models=len(groups),**metric(v)))
    for f,D0 in [('pertes',H),('pertes_nulles',D),('previsions',T),('gains',Q0)]:write(f,D0)
if __name__=='__main__':main()
