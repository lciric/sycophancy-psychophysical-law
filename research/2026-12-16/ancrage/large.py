"""C214. Compact common scores, bounded slopes, integer evaluation."""
from calibre import *
def grid(R,B,keys,n):
    X=[]
    for i in range(n*6+1):
        H=lin(R,[min(n*y,i*U)-min(n*x,i*U) for _,x,y in keys])
        X.append(H)
    assert X[-1]==[b*n for b in B]
    return X
def solve(R,B,keys,n):
    X=grid(R,B,keys,n)
    W=[]
    for i,j in itertools.combinations(range(len(X)),2):
        u=[x-y for x,y in zip(X[i],X[j])]
        if max(u)>0:W.append((i,j,u))
    H=[]
    for i,j,u in W:
        if min(u)>0:H.append((min(F(x,b*n) for x,b in zip(u,B)),i,j,0,0))
        for l,h,v in W:
            if l<=j:continue
            if min(x+y for x,y in zip(u,v))<=0:continue
            H.append((min(F(x+y,b*n) for x,y,b in zip(u,v,B)),i,j,l,h))
    if not H:return None
    d,i,j,l,h=max(H)
    f=1+int(1/d)
    def score(y):return n*y+f*sum(max(0,min(n*y-v*U,(w-v)*U)) for v,w in [(i,j),(l,h)])
    Z=lin(R,[score(y)-score(x) for g,x,y in keys])
    assert max(Z)<0
    return dict(steps=n,first=F(i,n),stop=F(j,n),second=F(l,n),end=F(h,n),gain=1+f,
      **{'g'+str(k):rnd(F(x,48*n*U)) for k,x in enumerate(Z)},score=d)
def main():
    R,_,B,keys=segments('both','zero',1,1)
    H=[]
    for n in [2,4,5,10,20]:
        z=solve(R,B,keys,n)
        if z:H.append(z)
        print(n,z,flush=True)
    if H:emit('large',H)
if __name__=='__main__':main()
