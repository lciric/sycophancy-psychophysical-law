"""Verify the finite-sample nonlinear bounds. Pure standard library."""
from check import *
def faces(spacing):
    if spacing=='usual':return [[1]*4 for _ in range(4)]
    if spacing=='free':return [[int(i==j) for j in range(4)] for i in range(4)]
    assert spacing=='half'
    return [[1+4*int(i==j) for j in range(4)] for i in range(4)]
def split(V,p,q):
    mid=[x+y for x,y in zip(V[p],V[q])]
    new=[[2*v for v in x] for x in V]
    return [[mid if j==i else a for j,a in enumerate(new)] for i in (p,q)]
def err(x,y,i,j,w):
    # Numerator in units 1/(S sum(w)), including factor 1/2.
    a,b=[sum(t*(u-v) for t,u,v in zip(w,g[i],g[j])) for g in (x,y)]
    return 2*(b-max(0,a))
def verify(x,y,kind,c):
    B=c['low'];T=c['high'];u=c['w']
    assert all(type(v)==int for v in [B,T,*u])
    assert len(u)==4 and min(u)>=0 and sum(u)>0 and 0<=B<=T
    if kind=='half':assert 8*min(u)>=sum(u)
    if kind=='usual':assert len(set(u))==1
    stack=[faces(kind)]
    for p,q in c['path']:
        assert type(p)==type(q)==int
        V=stack.pop()
        if p<0:
            assert 0<=-p-1<q<4
            stack.extend(split(V,-p-1,q));continue
        for w in V:
            if B>0:assert (err(x,y,p,q,w)-8*sum(w))*10**6>=B*S*sum(w)
    assert not stack
    worst=max(err(x,y,i,j,u) for i in x for j in x)
    assert (worst+8*sum(u))*10**6<=T*S*sum(u)
    return B/10**6,T/10**6
def audit():
    curves=json.loads((root/'curves.json').read_bytes())
    for s,plan in curves.items():
        assert plan['sha']==hashlib.sha256(load(s)).hexdigest()
        z=dataset(s)
        for k in (1,2):
            x={i:tail(v[0]) for i,v in z.items()};y={i:tail(v[k]) for i,v in z.items()}
            for b in ('usual','half','free'):
                p=plan['NEC'[k]][b]
                print(s,'NEC'[k],b,*verify(x,y,b,p))
if __name__=='__main__':audit()
