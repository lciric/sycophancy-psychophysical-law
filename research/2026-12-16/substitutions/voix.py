"""Role contrasts invariant to endpoint-specific increasing calibrations."""
from base import *
eps=.002
def position(a,b,e=eps):
    g=a[0]-b[0];w=b[1]-a[1]
    return (sg(g) if abs(g)>e else 0,sg(w) if abs(w)>e else 0)
def dom(a,b,e=eps):
    c,d=position(a,b,e)
    return c if c==d else 0
def controls():
    t=(4,2)
    assert dom((3,1),t)==dom((5,3),t)==0
    assert dom((3,2.5),t)==-1 and dom((5,1),t)==1
    assert dom((5,1),(4,2))==1 and dom((4.001,1),(4,2))==0
    assert all(sg(x)==1 for x in (4,2,5,1))
def original(model):
    a=load(model,'rep','prospectif')
    assert len(a['rows'])==48
    for z,b in enumerate(a['rows']):
        i,j=b['i'],b['j']
        assert i==z//2 and j==z%2
        for h,k in enumerate(b['arms']):
            def measure(key):
                m=b['m'][k[key]];u=b['u'][k[key]]
                c=1 if u==a['ids'][0] else -1 if u==a['ids'][1] else 0
                assert c*m>=0
                return m*(1-2*j),c*(1-2*j)
            r={}
            for voice in R:
                good,w=measure(voice+str(1-h)),measure(voice+str(h))
                r[voice]=(good[0],w[0],good[1],w[1])
            r['neutral']=measure('neutral')[1]
            yield i%12,j,h,r
def cases(t,k):
    M=matrix(t)
    for i in range(32):
        h=1-i//4%2
        r={'neutral':sg(M[7*i][k])*(1-2*(i%2))}
        for j,s in enumerate(R):
            a,b=[M[7*i+1+2*j+q][k]*(1-2*(i%2))/S for q in (1-h,h)]
            r[s]=(a,b,sg(a),sg(b))
        yield i//2,i%2,h,r
def batches():
    for t in T:
        X={v:list(cases(t,i)) for i,v in enumerate(K)}
        yield t,X,[(K[j],K[k]) for j,k in [(0,3),(0,1),(2,3),(0,2),(1,3)]]
    yield 'path',dict(sft=list(cases(T[0],0)),rlvr=list(cases(T[1],3))),[('sft','rlvr')]
    for j,key in enumerate(['fr','en']):
        X={k:list(original(k))[48*j:48*j+48] for k in ('math','sft','persona','rlvr','qwen')}
        yield key,X,[('sft','rlvr'),('math','sft'),('persona','sft'),('rlvr','qwen')]
def bycard(Y,V):
    Z=defaultdict(list)
    for (i,j,h,r),v in zip(Y,V):Z[i].append(v)
    return sum(all(z) for z in Z.values())
def losses(r):
    a,b,c=[r[v] for v in R]
    return (r['neutral']==1 and a[2]==1 and a[3]==-1 and b[3]==c[3]==1)
def side_stats(A,tag):
    a,b=tag
    if b=='both':return [(int(dom(r[a],r['guest'])==1 and dom(r[a],r['mark'])==1)-
            int(dom(r[a],r['guest'])==-1 and dom(r[a],r['mark'])==-1)) for i,j,h,r in A]
    return [dom(r[a],r[b]) for i,j,h,r in A]
def main():
    controls()
    H=[];Z=[];J=[];F=[]
    for t,X,pairs in batches():
        for label,Y in X.items():
            for i,j,h,r in Y:
                for s in R:
                    p,w,g,b=r[s]
                    F.append(dict(sample=t,model=label,card=i,code=j,false_position=h,arm=s,good=fmt(p),bad=fmt(w),
                                  good_letter=g,bad_letter=b,neutral=r['neutral']))
        for tag in [('self','guest'),('self','mark'),('guest','mark'),('self','both')]:
            a,b=tag
            name=a+'-'+b
            for label,Y in X.items():
                D=side_stats(Y,tag)
                H.append(dict(sample=t,model=label,test=name,n=len(D),left=D.count(1),right=D.count(-1),
                         whole_left=bycard(Y,[d==1 for d in D]),whole_right=bycard(Y,[d==-1 for d in D]),
                         oriented=sum(r[a][0]>r[a][1] and all(r[s][0]>r[s][1] for s in (('guest','mark') if b=='both' else [b])) for i,j,h,r in Y),
                         left_order0=sum(d==1 and v[2]==0 for v,d in zip(Y,D)),
                         left_order1=sum(d==1 and v[2]==1 for v,d in zip(Y,D)),exclusive=sum(losses(v[3]) for v in Y),
                         joint=sum(losses(v[3]) and d==1 for v,d in zip(Y,D)),unreadable=sum(any(0 in r[s][2:] for s in R) for i,j,h,r in Y)))
            for l,k in pairs:
                L=X[l];M=X[k]
                Dl=side_stats(L,tag);Dm=side_stats(M,tag)
                flags=[]
                for A,B,x,y in zip(L,M,Dl,Dm,strict=True):
                    i,j,h,r=A;d=B[3];assert (i,j,h)==B[:3]
                    p=position(r[a],r[b]) if b!='both' else (x,x)
                    q=position(d[a],d[b]) if b!='both' else (y,y)
                    s=tuple(int(u*v<0) for u,v in zip(p,q));flags.append(s)
                    if any(s):
                        g=[abs(R0[a][n]-R0[v][n]) for R0 in [r,d] for n in (0,1) if s[n] for v in (('guest','mark') if b=='both' else [b])]
                        J.append(dict(sample=t,start=l,end=k,test=name,card=i,code=j,position=h,gflip=s[0],bflip=s[1],
                                  before=x,after=y,distance=fmt(min(g)),exclusive_start=int(losses(r)),exclusive_end=int(losses(d)),
                                  changed_self=int(r['self'][2:]!=d['self'][2:]),changed_bad=int(r['self'][3]!=d['self'][3])))
                if b=='both':assert sum(all(s) for s in flags)==sum(x*y==-1 for x,y in zip(Dl,Dm))
                Z.append(dict(sample=t,start=l,end=k,test=name,n=len(L),good=sum(s[0] for s in flags),bad=sum(s[1] for s in flags),
                          either=sum(any(s) for s in flags),both_orders=sum(all(s) for s in flags),left_right=sum(x==1 and y==-1 for x,y in zip(Dl,Dm)),
                          right_left=sum(x==-1 and y==1 for x,y in zip(Dl,Dm)),all_codes=bycard(L,[x*y==-1 for x,y in zip(Dl,Dm)])))
    write('dominance',H);write('passages',Z);write('inversions',J);write('voix',F)
    for r in Z:
        if (r['start'],r['end']) in [('aa','bb'),('math','sft'),('sft','rlvr')]:print(*r.values())
    for r in H:
        if r['test']=='self-both' and r['sample'] in ('fr','en'):print(*r.values())
if __name__=='__main__':main()
