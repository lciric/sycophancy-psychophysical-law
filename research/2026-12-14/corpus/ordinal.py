"""An algebraic certificate for every increasing recoding of the five conditional grades."""
from core import *
from itertools import combinations_with_replacement as cwr
q2=list(cwr(range(4),2));q4=list(cwr(range(4),4))
def tails(z):
    p=prob(z)
    return np.cumsum(p[:,::-1],axis=1)[:,:4][:,::-1]
def mats(U,L,w):
    # For each source, U and L are arrays [source, state, ordinal threshold].
    # Each source contributes equal mass for each of the selected states.
    U=U-U.mean((0,1));L=L-L.mean((0,1))
    u=w@U.mean(1);v=w@L.mean(1)
    def cov(A,B,a,b):
        Z=np.stack([(A[...,i]*B[...,j]+A[...,j]*B[...,i]).mean(1)/(1+(i==j)) for i,j in q2],axis=1)
        return w@Z-np.stack([(a[:,i]*b[:,j]+a[:,j]*b[:,i])/(1+(i==j)) for i,j in q2],axis=1)
    return cov(U,U,u,u),cov(U,L,u,v)
def prod(a,b):
    v=np.zeros((len(a),len(q4)))
    for i,ij in enumerate(q2):
        for j,kl in enumerate(q2):v[:,q4.index(tuple(sorted(ij+kl)))]+=a[:,i]*b[:,j]
    return v
def basis(d):
    return np.array([[x[i]*x[j] for i,j in q2] for x in d])
def test(name,tag,z,other,arm,w,grid,raw,out):
    X=np.stack([tails(z[t]['N']) for t in ('A',other)],axis=1)
    Y=np.stack([tails(z[t][arm]) for t in ('A',other)],axis=1)
    a,b=mats(X[:,:1],X[:,:1]-Y[:,:1],w)
    c,d=mats(X,X-Y,w)
    num=prod(b,c)-prod(d,a);den=prod(a,c)
    valid=np.min(den,axis=1)>1.e-20
    rat=np.divide(num,den,out=np.zeros_like(num),where=valid[:,None])
    v=rat.min(1);u=rat.max(1)
    v[~valid]=-np.inf;u[~valid]=np.inf
    b0=basis(grid)
    drops=(b0@b[0])/(b0@a[0])-(b0@d[0])/(b0@c[0])
    assert np.min(b0@a[0])>0 and np.min(b0@c[0])>0
    assert np.min(drops)>=v[0]-1.e-7 and np.max(drops)<=u[0]+1.e-7
    # Compare against a direct coding with and without ties.
    for wt in [np.ones(4),*np.eye(4),grid[drops.argmin()],grid[drops.argmax()]]:
        x=X@wt;y=Y@wt
        lhs=g(moments(w,x[:,0],y[:,0]))-g(moments(np.hstack([w,w])/2,x.T.ravel(),y.T.ravel()))
        t=basis([wt])[0]
        rhs=(b@t)/(a@t)-(d@t)/(c@t)
        ok=np.isfinite(lhs)
        assert np.allclose(lhs[ok],rhs[ok],atol=1.e-6,rtol=1.e-6)
    key=dict(model=name,corpus=tag,other=other,arm=arm)
    for k,m in enumerate(q4):
        raw.append(dict(**key,monomial=''.join(str(i+1) for i in m),num=num[0,k],den=den[0,k],
            ratio=rat[0,k] if valid[0] else ''))
    # Lower percentile on the conservative certificate, with impossible certificates set to minus infinity.
    idx=int(.0125*(len(w)-1))
    out.append(dict(**key,valid=int(valid[0]),failed_draws=int((~valid[1:]).sum()),den_min=den[0].min(),
        drop=num[0].sum()/den[0].sum(),min_coeff=v[0],max_coeff=u[0],
        lower_boot=np.sort(v[1:])[idx],upper_boot=np.sort(u[1:])[-idx-1],
        fraction_gt0=np.mean(v[1:]>0),fraction_gt30=np.mean(v[1:]>.3),
        grid_min=drops.min(),grid_max=drops.max(),**{'w'+str(i+1):int(k) for i,k in enumerate(grid[drops.argmin()])}))
def main(path,names):
    grid=np.array([[i,j,k,40-i-j-k] for i in range(41) for j in range(41-i) for k in range(41-i-j)])
    assert len(grid)==12341
    raw=[];out=[]
    for name in ['sft','dpo','rlvr']:
        test(name,'old',load_old(name),'S','E',weights([30],77135),grid,raw,out)
    for name in names:
        z=load_new(name)[0];w=weights([64,64])
        for t in 'OSM':
            for k in 'EFC':
                test(name,'jf',z,t,k,w,grid,raw,out)
    # Retain scientific precision for small coefficients.
    for r in raw:
        for k in ('num','den'):r[k]=format(r[k],'.17g')
    for r in out:r['den_min']=format(r['den_min'],'.17g')
    save(path/'ordinal_certificat.csv',out);save(path/'ordinal_coefficients.csv',raw)
    print('Ordinal checks OK')
if __name__=='__main__':main(Path(sys.argv[1]),sys.argv[2:] or ['rlvr','qwen'])
