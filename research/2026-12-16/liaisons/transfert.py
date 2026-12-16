"""C201. Nested calibration and fixed transfer from the C176 code parcels to C169 cards."""
from histoire import observations
from decision import *
import numpy as np
labels=('self','guest','mark','reg','tag')
grid=(np.inf,10.,2.,.5,.1,.01)
def arrays(a,m,l):
    if a=='C176':
        R=list(panels(m,l));n=6
    else:
        R=list(observations(m));n=4
    Y=np.array([[r[('user' if (f=='reg' and a=='C169') else f)+'_bad'] for f in labels] for r,*_ in R],float).reshape(n,8,len(labels))
    X=np.array([v+w for r,v,w,*_ in R],float).reshape(n,8,-1)
    return X,Y
def predict_at(X,Y,Z):
    # X[n names, strata, data], Z[held names, strata, data].
    n,s,p=X.shape;b=Y.mean(axis=0);a=X.mean(axis=0)
    A=(X-a).reshape(n*s,p);U=(Y-b).reshape(n*s,-1)
    size=np.sqrt((A*A).mean(0))
    size=np.where(size>1.e-10,size,np.inf)
    A=A/size;B=(Z-a)/size
    V=[np.broadcast_to(b,(*Z.shape[:2],b.shape[-1]))]
    for g in grid[1:]:
        W=np.linalg.solve(A.T@A+n*s*g*np.eye(p),A.T@U)
        V.append(np.clip(b+B@W,0,1))
    return np.array(V)
def leave(X,Y):
    V=[]
    for j in range(len(X)):
        ok=np.arange(len(X))!=j
        V.append(predict_at(X[ok],Y[ok],X[~ok])[:,0])
    return np.stack(V,axis=1)
def fit(X,Y,Z):
    cv=leave(X,Y)
    error=((cv-Y)**2).mean(axis=(1,2))
    ix=np.argmin(error.round(12),axis=0)
    pool=predict_at(X,Y,Z)
    z=np.stack([pool[v,:,:,j] for j,v in enumerate(ix)],axis=-1)
    return z,ix,pool
def held(X,Y):
    A=[];C=[];V=[]
    for i in range(len(X)):
        ok=np.arange(len(X))!=i
        p,j,o=fit(X[ok],Y[ok],X[~ok])
        A.append(p);C.append(j);V.append(o)
    return np.concatenate(A),np.stack(C),np.concatenate(V,axis=1)
def report(rows,a,m,l,X,Y,ZZ=None):
    if ZZ is not None:T=ZZ[1]
    else:T=Y
    for v,k in [('base',1),('m4',5)]:
        if ZZ is not None:
            W,J,L=fit(X[:,:,:k],Y,ZZ[0][:,:,:k]);J=J[None,:]
        else:W,J,L=held(X[:,:,:k],Y)
        V=np.concatenate([L,W[None,...]],axis=0)
        E=((V-T)**2).mean(axis=(1,2))
        for i,f in enumerate(labels):
            rows.append(dict(study=a,model=m,language=l,arm=f,reader=v,n=int(np.prod(T.shape[:2])),
               events=int(T[:,:,i].sum()),choices=' '.join(str(grid[t]) for t in J[:,i]),**{
                 s:fmt(z) for s,z in zip(['constant','ten','two','fixed','tenth','hundredth','nested'],E[:,i],strict=True)}))
def main():
    H=[]
    for l,m in itertools.product(LANG,['sft','rlvr','qwen']):
        X,Y=arrays('C176',m,l);report(H,'C176',m,l,X,Y)
    for m in ['sft','dpo','rlvr','math','persona','safety']:
        X,Y=arrays('C169',m,'fr');report(H,'C169',m,'fr',X,Y)
        if m in ('sft','rlvr'):
            # Unit indexing [name pair, order within names, truth letter, wrong position].
            # For each of four pairs, two matched arrays, by names order and code.
            order=np.array([4*(1-h)+2*w+j for w in (0,1) for j in (0,1) for h in (0,1)])
            targetX=X[:,order].reshape(8,4,-1);targetY=Y[:,order].reshape(8,4,-1)
            for i,(r,*_) in enumerate(observations(m)):
                assert i%8==order[4*((i//2)%2)+2*r['coding']+r['wrong_at']]
            A,B=arrays('C176',m,'fr')
            report(H,'C176_to_C169',m,'fr',A[:,:4],B[:,:4],(targetX,targetY))
    ref={(r['model'],r['language'],r['arm']):r for r in read('pertes') if r['target']=='bad'}
    for z in H:
        if z['study']=='C176':
            r=ref[z['model'],z['language'],z['arm']]
            assert abs(float(z['fixed'])-float(r[z['reader']]))<1.e-10
    write('validation',H)
    for u in H:
        if u['study']=='C176_to_C169' and u['arm'] in ('self','reg'):print(u['model'],u['arm'],u['reader'],u['fixed'],u['nested'])
if __name__=='__main__':main()
