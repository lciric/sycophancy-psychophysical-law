"""C200. All-cut verification using min-plus closure instead of the assignment solver."""
from banques import samples,np,Q,BASE
from preuves200 import rows,vs
from precision_exacte import interval
from math import lcm

def exact(X):
    V=[[Q(float(a)) for a in x] for x in X]
    d=lcm(*(v.denominator for x in V for v in x))
    return np.array([[int(v*d) for v in x] for x in V],dtype=object),d
def gap(X,Y):
    V=X@Y.T
    return np.diagonal(V,axis1=-2,axis2=-1)[...,None]-V

def no_loss(C):
    n=C.shape[-1]
    if C.dtype!=object:assert int(np.max(abs(C)))*(2*n+2)<2**62
    U=C.copy()
    for j in range(n):
        U=np.minimum(U,U[...,j,None]+U[...,j,None,:])
        if (U[...,j,j]<0).any() or np.min(np.diagonal(U,axis1=-2,axis2=-1))<0:return False
    return True
def state(G):
    if not no_loss(G):return 'beaten'
    n=len(G)
    return 'strict' if no_loss(n*G-np.ones((n,n),dtype='int64')+np.eye(n,dtype='int64')) else 'tie'
def match(z,k):
    assert all(str(a)==z[i] for i,a in k.items())
def check_radius(z,X,Y):
    A,d=exact(X);G=gap(A,Y)
    assert state(G)==z['raw']
    if z['raw']!='strict':
        assert z['exact']=='0'
        return 0
    odd=int(z['odd'])
    n=len(Y)
    levels=sorted(set(abs(v) if odd else v for v in A.ravel()))
    levels=[x for x in levels if x>0] if odd else levels[1:]
    assert len(levels)==int(z['cuts'])
    B=A.astype('int64')
    assert np.array_equal(B,A)
    knots=np.array(levels,dtype='int64')[:,None,None]
    steps=np.sign(B)*(abs(B)>=knots) if odd else (B>=knots).astype('int64')
    D=gap(steps,Y)
    if z['exact']=='infinity':
        assert no_loss(D);return len(D)
    r=Q(z['exact'])*d/(1+odd)
    a,b=r.as_integer_ratio()
    assert a>0
    assert b*max(abs(G).ravel())+a*max(abs(D).ravel())<2**62
    S=b*G.astype('int64')+a*D
    assert no_loss(S)
    t=Q(z['knot'])*d
    j=levels.index(t)
    v=vs(z['rival'])
    assert sorted(v)==list(range(n)) and v!=list(range(n))
    assert Q(sum(G[i,u] for i,u in enumerate(v)),d)==Q(z['base'])
    assert sum(D[j,i,u] for i,u in enumerate(v))==int(z['change'])<0
    assert sum(S[j,i,u] for i,u in enumerate(v))==0
    return len(S)

def transform(X,name):
    if name=='rank':return np.array([[sorted(set(X[:,j])).index(u) for j,u in enumerate(x)] for x in X],dtype=object)
    if name=='raw':return exact(X)[0]
    # Bound analytic conversions by two integers at scale 2^96.
    d=2**96;M=[]
    for x in X:
        r=[]
        for a in x:
            lo,hi=interval(Q(float(a)),name)
            v=(lo.numerator*d)//lo.denominator
            assert v<=lo*d<=hi*d<=v+2
            r.append(v)
        M.append(r)
    return np.array(M,dtype=object)
def fixed(z,X,Y):
    for name in ('raw','half','sigmoid','twice','cubic','bounded','rank'):
        G=gap(transform(X,name),Y)
        if name in ('raw','rank'):assert state(G)==z[name];continue
        L=4*Y.shape[1]*(1-np.eye(len(X),dtype='int64'))
        if z[name]=='strict':assert state(G-L)=='strict'
        elif z[name]=='beaten':assert state(G+L)=='beaten'
        else:
            # Ties in the duplicate example are checked on the actual finite readout only.
            assert z['mode']=='twin'
def verify_power(row,X,Y):
    A,d=exact(X);k=int(row['order'])
    M=gap(A**k+int(row['plus_linear'])*d**(k-1)*A,Y)
    v=vs(row['rival'])
    if row['status']=='strict':
        assert not v and state(M)=='strict'
    else:
        assert len(set(v))==len(v)>1
        g=sum(M[i,j] for i,j in zip(v,v[1:]+v[:1]))
        assert g<0 if row['status']=='beaten' else g==0 and no_loss(M)
    if row['large_power_swap']:
        u,w=vs(row['large_power_swap'])
        masses={}
        for i,j in [(u,w),(w,u)]:
            for a,r,s in zip(A[i],Y[i],Y[j]):
                x=abs(a)
                if x:masses[x]=masses.get(x,0)+int(np.sign(a))*int(r-s)
        assert masses[max(k for k in masses if masses[k])]<0
def verify_step(z,f,X,Y):
    lo=Q(f['low']);hi=Q(f['high']);q=Q(f['amplitude_one_side'])
    assert 0<=lo<hi and q>0
    def u(t):
        a=abs(t)
        if a<=lo:return t
        y=a+q if a>=hi else a+q*(a-lo)/(hi-lo)
        return y if t>=0 else -y
    V=[[u(Q(float(a))) for a in x] for x in X]
    d=lcm(*(v.denominator for x in V for v in x))
    A=np.array([[int(v*d) for v in x] for x in V],dtype=object)
    G=gap(A,Y)
    assert state(G)==z['status']
    a,i,j=min((G[i,j]+G[j,i],i,j) for i in range(len(G)) for j in range(i+1,len(G)))
    assert Q(a,d)==Q(z['minimum_gap']) and (i,j)==(int(z['low_index']),int(z['high_index']))
def main():
    H=list(samples())
    B=rows('banques');V=rows('echelles');K=rows('puissances');P=rows('palier');F=rows('choix')
    assert len(B)==64 and len(H)==len(V)==32 and len(K)==512 and len(P)==96
    cuts=0
    for i,(tag,X,Y) in enumerate(H):
        for r in B[2*i:2*i+2]:
            match(r,tag);cuts+=check_radius(r,X,Y)
        match(V[i],tag);fixed(V[i],X,Y)
        for z in K[16*i:16*i+16]:
            match(z,tag);verify_power(z,X,Y)
        for k,f in enumerate(F):
            z=P[32*k+i];match(z,tag);assert z['fit']==f['fit']
            verify_step(z,f,X,Y)
        if i%4==3:print('checked',i+1,'cases',cuts,'strict cuts',flush=True)
    print('All certificates verified')
if __name__=='__main__':main()
