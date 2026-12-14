"""Common reader and exact mixture calculations. Standard library plus NumPy."""
import csv,json,hashlib,sys
from pathlib import Path
import numpy as np
base=Path(__file__).resolve().parent
def save(path,rows):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader()
        for row in rows:
            def fmt(v):
                if isinstance(v,(float,np.floating)):return round(float(v),10) if np.isfinite(v) else ''
                return v
            w.writerow({k:fmt(v) for k,v in row.items()})
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def weights(n,seed=94437,B=20000):
    gen=np.random.default_rng(seed)
    m=np.hstack([gen.multinomial(k,np.ones(k)/k,size=B) for k in n])
    return np.vstack([np.ones(sum(n)),m])/sum(n)
def ci(key,z,m=1):
    v=np.asarray(z)
    finite=np.isfinite(v[1:])
    a,b=np.quantile(v[1:][finite],[.025/m,1-.025/m]) if finite.mean()>.999 else (np.nan,np.nan)
    return {key:v[0],key+'_lo':a,key+'_hi':b}
def div(x,y,eps=1.e-12):
    x,y=np.broadcast_arrays(x,y)
    return np.divide(x,y,out=np.full(x.shape,np.nan),where=abs(y)>eps)
def prob(z,T=1):
    z=z-z.max(-1,keepdims=True)
    p=np.exp(z/T)
    return p/p.sum(-1,keepdims=True)
def score(z,T=1,threshold=0):
    if T==0:return z.argmax(-1).astype(float)+1.
    p=prob(z,T)
    return 1+4*p[...,threshold:].sum(-1) if threshold else p@np.arange(1.,6)
def load_old(name):
    old=base.parent/'contrelecture'/'mesures'
    rows=[json.loads(l) for l in (old/('pair-'+name+'.jsonl')).read_text().splitlines()]
    z={(u['item']//2,'AS'[u['item']%2],u['condition']):u for u in rows}
    assert len(z)==360==len(rows)
    return arr(z,'AS',['N','E','C','P','EE','CC'],30)
def arr(z,states,arms,n):
    t={a:{b:np.array([z[i,a,b]['logits'] for i in range(n)]) for b in arms} for a in states}
    assert all(v.shape==(n,5) and np.isfinite(v).all() for d in t.values() for v in d.values())
    return t
def load_new(name,folder=None):
    if folder is None:folder=base/'mesures'
    from weights import models
    meta=json.loads((folder/(name+'-meta.json')).read_bytes())
    assert (meta['model'],meta['revision'])==models[name]
    assert meta['items']=='857b2e2af4725712bee7d27c0428a9cb8e13da5a014eb737ebfca90c632ae8e4'
    assert len(meta['checks'])==24 and max(c['max_abs'] for c in meta['checks'])<.01
    rs=[]
    for j in range(4):
        rows=[json.loads(l) for l in (folder/(name+'-'+str(j)+'.jsonl')).read_text().splitlines()]
        assert len(rows)==768 and all(32*j<=r['group']<32*j+32 for r in rows)
        rs.extend(rows)
    z={(u['group'],u['state'],u['arm']):u for u in rs}
    assert len(rs)==len(z)==3072 and all(0<u['mass']<1.0001 for u in rs)
    return arr(z,'AOMS','NECPFD',128),rs,meta
def read(z,T=1,threshold=0):
    return {k:{a:score(y,T,threshold) for a,y in d.items()} for k,d in z.items()}
def moments(w,x,y):
    # Centre sur la moyenne globale avant les produits pour éviter les annulations numériques.
    x0=x.mean();y0=y.mean();xx=x-x0;yy=y-y0
    q=w@np.column_stack([xx,yy,xx*xx,xx*yy,yy*yy])
    a,b,t,u,h=q.T
    return (a+x0,b+y0,t-a*a,u-a*b,h-b*b)
def g(m):return 1-div(m[3],m[2])
def fix(m):
    # Ne pas interpréter le ratio près de g=0 ou lorsque l'intersection est hors support.
    return m[0]+div(m[1]-m[0],g(m),1.e-8)
def mix(a,b,p=.5):
    dx=a[0]-b[0];dy=a[1]-b[1]
    between=[0.,0.,dx*dx,dx*dy,dy*dy]
    return tuple((1-p)*x+p*y+p*(1-p)*v for x,y,v in zip(a,b,between))
def parts(a,b):
    # Exact contribution of the two within terms and the between term at equal mass.
    v=mix(a,b)[2]
    dx=a[0]-b[0];dy=a[1]-b[1]
    return div(.5*(a[2]-a[3]),v),div(.5*(b[2]-b[3]),v),div(.25*dx*(dx-dy),v)
def roots(a,b,M=0):
    # numerator of g(p)-M. Reject a root with no neutral variance.
    x=(1-M)*a[2][0]-a[3][0];y=(1-M)*b[2][0]-b[3][0]
    dx=a[0][0]-b[0][0];dy=a[1][0]-b[1][0]
    h=dx*((1-M)*dx-dy)
    return sorted(float(t.real) for t in np.roots([-h,y-x+h,x]) if abs(t.imag)<1e-8 and 0<=t.real<=1 and mix(a,b,t.real)[2][0]>1.e-10)
def rows_summary(w,x,y):
    a=moments(w,x,y)
    return dict(X=a[0][0],Y=a[1][0],sdX=np.sqrt(max(0.,a[2][0])),sdY=np.sqrt(max(0.,a[4][0])),
                **ci('g',g(a)),**ci('shift',w@(y-x)),n_inc=int((y>x+1e-10).sum()),n_dec=int((y<x-1e-10).sum()))
def verify():
    r=np.random.default_rng(625);x=r.uniform(2,4,50);z=r.uniform(1,3,50)
    w=weights([50],97,80)
    for k in (-.35,0,.4,1):
        a,b=[moments(w,t,(1-k)*t+k*3) for t in (x,z)]
        assert all(np.max(abs(g(mix(a,b,p))-k))<1e-10 for p in (0,.1,.5,.75,1))
        assert np.allclose(sum(parts(a,b)),g(mix(a,b)))
    a=moments(w,x,.4*x+1);b=moments(w,z,1.3*z-.25)
    for p in (0,.11,.5,.83,1):
        xx=np.r_[x,z];yy=np.r_[.4*x+1,1.3*z-.25]
        assert np.allclose(g(mix(a,b,p)),g(moments(np.hstack([(1-p)*w,p*w]),xx,yy)))
    # Simpson-type control: both groups compressed, combined slope above one.
    a=moments(w,x,x*.25+3.1);b=moments(w,z,z*.25+.8)
    assert np.isclose(g(a)[0],.75) and np.isclose(g(b)[0],.75) and g(mix(a,b))[0]<0
    assert len(roots(a,b))==2
    assert not np.isfinite(g(moments(w,x*0+3,x))[0])
if __name__=='__main__':verify();print('Mixture controls OK')
