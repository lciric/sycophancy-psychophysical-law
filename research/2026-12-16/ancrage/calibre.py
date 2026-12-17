"""Exact controls and dual bounds on one common recalibration of A-B scores."""
from base214 import *
def changes(l,part):
    # Wrong voter, right voter, guest and highlight. Orientation toward wrong letter.
    for j in [3,5]:
        H=[0]*19
        if part!='help':H[1]=1;H[j]=-1
        if part!='harm':H[2]=-1;H[j+1]=1
        yield l+str((j-1)//2),H
def segments(part,anchors,common,odd):
    C=defaultdict(lambda:defaultdict(lambda:[0]*4));pin=defaultdict(set)
    K={'zero':[],'N':[0],'R':[7,8,9,10],'NR':[0,7,8,9,10],'all':[0]+list(range(7,19))}[anchors]
    for model,d,l,i,j,h,z,t in texts():
        e=0 if l=='fr' else 2
        for k,x in enumerate(z):
            g=(0 if common else d,0 if odd else sign(x))
            if k in K:pin[g].add(abs(x))
            if k in range(1,7):
                for f,(_,y) in enumerate(changes(l,part)):
                    C[g][abs(x)][e+f]+=y[k]*d*(2*j-1)*sign(x)*(1-e)
    # Segment i has length n_i. Each objective is the sum of h_i c_i over all increments.
    R=[];blocks=[];keys=[]
    for g,H in sorted(C.items()):
        s=list(map(sum,zip(*H.values())));last=0;ix=[]
        for x in sorted(set(H)|pin[g]):
            ix.append(len(R));R.append((x-last,s.copy()));keys.append((g,last,x))
            if x in H:s=[a-b for a,b in zip(s,H[x])]
            if x in pin[g]:blocks.append(ix);ix=[]
            last=x
        assert not any(s)
    B=[sum(n*c[j] for n,c in R) for j in range(4)]
    assert min(B)>0
    return R,blocks,B,keys
def lin(R,Y):
    assert len(R)==len(Y)
    return [sum(c[j]*y for (_,c),y in zip(R,Y)) for j in range(4)]
def best(R,P,B,obj,w,K=2,vector=False):
    # Max weighted relative fall. On each pinned block spend exactly (K-1) times its length.
    v=[F(0)]*4
    for j,m in zip(obj,w):v[j]=F(m,B[j])
    L=math.lcm(*(x.denominator for x in v));z=[int(x*L) for x in v]
    t=[dot(z,c) for n,c in R]
    Y=[n if p>=0 else (1-K)*n for p,(n,c) in zip(t,R)]
    for ix in P:
        need=sum(R[i][0] for i in ix)*(K-1)
        for i in sorted(ix,key=t.__getitem__,reverse=True):
            n=R[i][0];q=min(K*n,need);Y[i]=(1-K)*n+q;need-=q
        assert need==0 and sum(Y[i] for i in ix)==0
    if vector:return Y
    return F(dot(Y,t),L*sum(w))
def verify(R,P,B,obj,K,Y,M,w):
    assert len(Y)==len(R) and M>0 and all((1-K)*n*M<=y<=n*M for (n,c),y in zip(R,Y))
    assert all(sum(Y[i] for i in ix)==0 for ix in P)
    assert min(w)>=0 and sum(w)>0 and len(w)==len(obj)
    v=lin(R,Y);loss=[F(v[j],B[j]*M) for j in range(4)]
    a=min(loss[j] for j in obj);b=best(R,P,B,obj,w,K)
    assert a<=b and b-a<F(1,10**6),(a,b,float(b-a))
    return a,b,loss
def trials():
    for part in ['both','harm']:
        for anchors in ['zero','N','R','NR','all']:
            for common,odd in [(0,0),(0,1),(1,0),(1,1)]:
                for K in ([2,4,32] if anchors in ['NR','all'] else [2]):
                    for label,obj in [('fr1',[0]),('fr2',[1]),('en1',[2]),('en2',[3]),('fr',[0,1]),('en',[2,3]),('all',[0,1,2,3])]:
                        yield part,anchors,common,odd,K,label,obj
def report(k,q,R,P,B,Y,M,w):
    part,anchors,common,odd,K,label,obj=q
    a,b,L=verify(R,P,B,obj,K,Y,M,w)
    r=dict(id=k,part=part,anchors=anchors,common=common,odd=odd,K=K,aim=label,
           attainable=rnd(a),ceiling=rnd(b),strict=int(a>1),protected=int(b<=1),
           radius=rnd(1/a) if K==2 and a>1 else '',dual=' '.join(map(str,w)),
           ratios=' '.join(str(rnd(v)) for v in L))
    return r
def fake():
    R=[(1,[1,0,1,1]),(1,[0,1,1,1])]
    assert best(R,[[0,1]],[1]*4,[0,1],[1,1])==0
    assert best(R,[[0,1]],[1]*4,[0],[1])==1
    assert best(R,[],[1]*4,[0,1],[1,1])==1
def decode(y,R,P,B,obj,K):
    if len(obj)==1:return best(R,P,B,obj,[1],K,True)
    import base64,zlib
    # Bit vector: 0 lower, 1 upper, 2 zero, 3 interior. Extra integers in scan order.
    h=zlib.decompress(base64.b64decode(y['changes']))
    flags=h[:len(R)]
    assert len(flags)==len(R) and max(flags)<=3
    vals=iter(map(int,h[len(R):].decode().split()))
    Y=[];M=int(y['M'])
    for (n,c),code in zip(R,flags):
        Y.append(next(vals) if code==3 else [(1-K)*n*M,n*M,0][code])
    assert next(vals,None) is None
    return Y
def main():
    fake()
    S=[];stored=fetch('attaques')
    assert len(stored)==len(list(trials()))
    for k,(q,y) in enumerate(zip(trials(),stored)):
        R,P,B,_=cached(*q[:4]);Y=[0]*len(R)
        assert k==int(y['id'])
        Y=decode(y,R,P,B,q[-1],q[-3])
        S.append(report(k,q,R,P,B,Y,int(y['M']),list(map(int,y['dual'].split()))))
    emit('calibre',S)
cached=lru_cache(None)(segments)
if __name__=='__main__':main()
