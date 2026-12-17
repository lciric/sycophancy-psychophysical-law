"""C211. One set of additive role offsets across any collection of local recalibrations."""
from registre import *
U=1<<40
def unit(x):
    v=int(x*U)
    assert v/U==x
    return v
def sample():
    R=data()[0]
    for k,H in group([r for r in R if r['lot']=='rep'],'lang','i','j','h').items():
        g={r['model']:r for r in H}
        for a,b in [('sft','math'),('sft','persona'),('sft','rlvr'),('sft','qwen'),('math','persona')]:
            A,B=g[a],g[b]
            pre=lambda r:int(r['neutral']==-1 and r['recall'])
            gate=lambda r,s:int(pre(r) and min(r[k+'p'+s] for k in roles)>=.9)
            ok=lambda s:gate(A,s)*gate(B,s)
            d=dict(lang=k[0],i=k[1],j=k[2],h=k[3],source=a,target=b,
               recall=pre(A)*pre(B),passed=ok(''),full=ok('')*ok('2'),new=int(B['all'] and not A['all']))
            for t,p in enumerate(['','2']):
                x,y=[[unit(r[k+'x'+p]) for k in roles] for r in (A,B)]
                assert all(sign(u)==r[k+p] for z,r in [(x,A),(y,B)] for u,k in zip(z,roles))
                yield dict(**d,t=t,x=x,y=y,idx='.'.join(map(str,[k[1],k[2],k[3],t])))
def edges(G,dx=0):
    E={}
    for v in G:
        x,y=v['x'],v['y']
        for i,j in itertools.permutations(range(3),2):
            # dx is measured in hundredths of an input logit. Only strict order
            # constraints at every positive radius used here (no endpoint contact).
            if dx:assert (x[j]-x[i])*100!=2*dx*U
            if (x[j]-x[i])*100>=2*dx*U:
                z=(y[i]-y[j],v['idx'])
                if (i,j) not in E or E[i,j]<z:E[i,j]=z
    return E
cycles=[(0,1),(0,2),(1,2),(0,1,2),(0,2,1)]
def req(E):
    val=F(0);w=''
    for c in cycles:
        arrows=list(zip(c,c[1:]+c[:1]))
        if not all(e in E for e in arrows):continue
        L=F(sum(E[e][0] for e in arrows),2*len(c)*U)
        if L>val:val=L;w=' '.join(str(i)+'>'+str(j)+'@'+E[i,j][1] for i,j in arrows)
    return val,w
def verify(E,r,G,dx):
    # At the critical radius solve for potentials and verify every point.
    scale=r.denominator;err=U*r.numerator
    b=[0]*3
    for _ in range(2):
        for (i,j),(z,k) in E.items():
            b[i]=max(b[i],b[j]+scale*z-2*err)
    assert all(b[i]-b[j]>=scale*z-2*err for (i,j),(z,k) in E.items())
    for v in G:
        x=v['x'];y=[a*scale-d for a,d in zip(v['y'],b)]
        if not dx:
            z=[max(y[j]-err for j in range(3) if x[j]<=x[i]) for i in range(3)]
            assert all(abs(a-c)<=err for a,c in zip(z,y))
        else:
            assert any(all((x[i]-x[j])*100<2*U*dx and y[i]-y[j]<=2*err for i,j in itertools.combinations(p,2)) for p in itertools.permutations(range(3)))
    return [F(z,scale*U) for z in b]
def radius(G,dx=0):
    E=edges(G,dx);r,w=req(E);b=verify(E,r,G,dx)
    return r,w,b
def basic():
    c=lambda s,x,y:dict(idx=s,x=[unit(t) for t in x],y=[unit(t) for t in y])
    a=c('a',[1,2,3],[3,2,1]);b=c('b',[2,1,3],[4,1,3])
    assert radius([a,b])[0]==0
    d=c('d',[2,1,3],[1,2,3])
    assert radius([a,d])[0]==F(1,2)
    assert radius([a])[0]==radius([d])[0]==0
    assert req({(0,1):(2*U,'a'),(1,2):(U,'b'),(2,0):(3*U,'c')})[0]==1
def main():
    basic()
    H=list(sample())
    Z=[];T=[];P=[]
    for dims,level in [(('source','target','lang','i','j','h'),'pair'),(('source','target','lang','i'),'object'),
                      (('source','target','lang','j','h'),'coding'),(('source','target','lang'),'lot')]:
        for ids,G in group(H,*dims).items():
            K=dict(source='',target='',lang='',i='',j='',h='');K.update(zip(dims,ids))
            base=dict(**K,level=level,n=len(G)//2,passed=sum(v['full'] for v in G)//2,new=sum(v['new'] for v in G)//2)
            for dx in [0,10,25]:
                r,w,b=radius(G,dx)
                a,c=[radius([v for v in G if v['t']==t],dx)[0] for t in (0,1)]
                f=max(a,c)
                z=dict(**base,dx=dx,cost=rnd(r),exact=str(r),cycle=w,wrong=rnd(a),correct=rnd(c),split=rnd(f),
                  gain=rnd(r-f),positive=int(r>0),over=int(100*r>dx),demands=int(100*r>dx>=100*f),
                  higher=int(r>f),**{roles[i]:rnd(b[i]-b[2]) for i in (0,1)})
                assert r>=f
                if level=='pair':
                    x,y=G[0]['x'],G[0]['y']
                    z.update(self_gap=rnd(F(max(x[1:])-x[0],U)),passed_wrong=G[0]['passed'],recall=G[0]['recall'])
                    if z['new'] and dx==10:Z.append(z)
                else:T.append(z)
                P.append(z)
    write('arrivees',Z);write('cycles',T)
    L=[]
    for key,G in group(P,'source','target','lang','level','dx').items():
        a,b,l,level,dx=key
        for scope in (['all','new','controlled'] if level=='pair' else ['all']):
            rows=[r for r in G if scope=='all' or (r['new'] and (scope=='new' or r['passed_wrong']))]
            L.append(dict(source=a,target=b,lang=l,level=level,dx=dx,scope=scope,N=len(rows),
               **{k:sum(r[k] for r in rows) for k in ['positive','over','demands','higher']},
               largest=max([0]+[r['cost'] for r in rows]),gain=max([0]+[r['gain'] for r in rows])))
    write('contraintes',L)
    for r in L:
        if r['source']=='sft' and r['lang']=='fr' and r['target']=='math' and r['dx']==10:print(r)
if __name__=='__main__':main()
