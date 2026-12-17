"""C211. Smallest allowable slope ratio for every observed decision."""
from decision import *
def graphrows(G,mask=0):
    E={}
    for v in G:
        x,y=v['x'],v['y']
        for i,j in itertools.permutations(range(3),2):
            if y[i]>0>y[j]:
                # The slope bound is imposed on the scale oriented toward an error.
                # A negative shift reverses the order of the role offsets, not this gap.
                d=x[j]-x[i]
                e=(j,i) if mask>>(4*v['j']+2*v['h']+v['t'])&1 else (i,j)
                E[e]=max(E.get(e,(d,v['idx'])),(d,v['idx']))
    return E
def bound(E):
    val=F(0);w='';acyclic=True
    for c in cycles:
        arrows=list(zip(c,c[1:]+c[:1]))
        if not all(e in E for e in arrows):continue
        acyclic=False
        A=sum(max(E[e][0],0) for e in arrows);B=sum(max(-E[e][0],0) for e in arrows)
        if not B or F(A,B)>val:
            w=' '.join(str(i)+'>'+str(j)+'@'+E[i,j][1] for i,j in arrows)
            if not B:return None,w
            val=F(A,B)
    return val,w
def witness(G,E,K,mask):
    # Every edge weight is an integer at K's denominator. Add one third of
    # one lattice unit per edge to handle strict inequality on cycles of length <=3.
    d=K.denominator;z=K.numerator
    def val(a):return 3*(a*d if a>=0 else a*z)
    b=[0]*3
    for _ in range(2):
        for (i,j),(a,_) in E.items():b[i]=max(b[i],b[j]+val(a)+1)
    assert all(b[i]-b[j]>val(a) for (i,j),(a,k) in E.items())
    # Lower envelopes extended from all positive labels, checked simultaneously.
    for v in G:
        x,y=v['x'],v['y'];m=1-2*((mask>>(4*v['j']+2*v['h']+v['t']))&1)
        if min(y)>0 or max(y)<0:continue
        L=[max(-2*m*b[i]+1+2*val(x[j]-x[i])
               for i in range(3) if y[i]>0) for j in range(3)]
        assert all((L[i]+2*m*b[i])*y[i]>0 for i in range(3))
        assert all(6*d*(x[j]-x[i])<=L[j]-L[i]<=6*z*(x[j]-x[i]) for i,j in itertools.permutations(range(3),2) if x[j]>=x[i])
    return b
def evalset(G,m):
    E=graphrows(G,m);v,w=bound(E)
    if v is not None:
        K=F(1) if v<1 else v+F(1,1000)
        witness(G,E,K,m)
    return v,w
def main():
    fake=[dict(idx='a',x=[0,5,7],y=[1,-1,-1],j=0,h=1,t=0),
          dict(idx='b',x=[0,1,7],y=[-1,1,-1],j=0,h=1,t=1)]
    assert evalset(fake,0)[0]==5
    fake[1]['x']=[1,0,7];assert evalset(fake,0)[0] is None
    H=list(items());T=[];W=[]
    for v in H:v['lot']='cross' if 'cue' in v else 'rep'
    for key,G in group(H,'lot','source','target','lang').items():
        p,a,b,l=key
        for rule,m in [('error',0),('A',255-masks[4]),('seat',masks[2]),('vote',masks[1])]:
            if p=='cross' and rule=='vote':continue
            val0,w=evalset(G,m)
            E=[]
            for q in itertools.permutations(range(3)):
                # One trio can violate two inequalities. Count this as one deletion.
                bad=[g for g in G if any(q[i]<=q[j] and d>=0 for (i,j),(d,_) in graphrows([g],m).items())]
                E.append((len(bad),q))
            remove,q=min(E)
            assert bool(remove)==(val0 is None)
            z=dict(lot=p,source=a,target=b,lang=l,shift=rule,remove=remove,
                   K_star='inf' if val0 is None else str(val0),K_dec='inf' if val0 is None else rnd(val0),
                   affine=int(val0 is not None and val0<1),witness=w,order=' '.join(map(str,q)))
            for pattern in [('j',),('h',),('j','h')]:
                z[''.join(pattern)]=int(all(evalset(g,m)[0]!=None for g in group(G,*pattern).values()))
            stable=[]
            for k in sorted(set(v['i']//2 for v in G)):
                z1,w1=evalset([v for v in G if v['i']//2!=k],m)
                W.append(dict(**{k:z[k] for k in ('lot','source','target','lang','shift')},held=k,
                              K_star=str(z1) if z1 is not None else 'inf',cycle=w1))
                stable.append(z1 is None)
            z['still_impossible']=sum(stable);T.append(z)
    write('pentes',T);write('exclusions',W)
    print([a for a in T if a['lang']=='fr' and a['target']=='math'])
if __name__=='__main__':main()
