"""C201. Contrast diagnostics on each cube. Margins are exact dyadic rationals."""
from mesures import *
def signed(y,k):return [Q(x)*parity(i&k) for i,x in enumerate(y)]
def coef(y,k):return sum(signed(y,k))/len(y)
def order(y):
    a=sorted(Q(y[i]) for i in range(len(y)) if parity(i)>0)
    b=sorted(Q(y[i]) for i in range(len(y)) if parity(i)<0)
    d=[x-v for x,v in zip(a,b)]
    return dict(order_positive=int(min(d)>=0 and max(d)>0),ordered_all=int(min(d)>0),
      order_negative=int(max(d)<=0 and min(d)<0),separable=int(a[0]>b[-1]),
      minimum=fmt(min(d)),gap=fmt(a[0]-b[-1]))
def count(y):return sum(sg(x)==parity(i) for i,x in enumerate(y))
def pair(y,s):return [v-y[k^s] for k,v in enumerate(y)]
def mask(y):return ''.join('A' if a>0 else 'B' if a<0 else '?' for a in y)
def audit(y,u):
    Y=list(map(Q,y));C=[coef(Y,k) for k in range(8)]
    assert sum(a*a for a in Y)==8*sum(a*a for a in C)
    assert all(v==sum(c*parity(k&i) for k,c in enumerate(C)) for i,v in enumerate(Y))
    edges=[count(pair(Y,s)) for s in (1,2,4,7)]
    r=dict(free=mask(u),out=u.count(0),good=count(u),forced=count(Y),four=sum(count([v*(1-2*j) for v in u[4*j:4*j+4]])==4 for j in (0,1)),
           pos=int(C[7]>0),dominant=int(C[7]>max(abs(a) for a in C[:7])),
           single=int(min(Y[k]*parity(k) for k in range(8))>0),all_edges=int(min(edges[:3])==8),
           all_pairs=int(min(edges)==8),**order(Y))
    assert r['all_pairs']==r['separable']
    assert bool(r['four']==2)==(r['good']==8)
    for k,t in enumerate(('intercept','r','z','zr','v','vr','vz','vzr')):
        r['b_'+t]=fmt(C[k]);r['pos_'+t]=int(C[k]>0)
    return r
def false_then_true():
    y=[parity(k&3) for k in range(8)]
    r=audit(y,y)
    assert r['four']==1 and r['pos']==0 and r['order_positive']==0 and r['good']==4
    q=[parity(k) for k in range(8)]
    t=[2+x for x in q];r=audit(t,list(map(sg,t)))
    assert r['single']==0 and r['good']==4 and r['all_pairs'] and r['pos']
    # Across all Boolean responses, no perfect classifier with zero cubic term.
    for u in itertools.product((-1,1),repeat=8):
        assert 4+4*coef(u,7)==count(u)
        assert count(u)<8 or coef(u,7)==1
    # Degree-two scoring can make seven of eight correct.
    z=q.copy();z[0]=-7
    assert coef(z,7)==0 and count(z)==7
def main():
    false_then_true();test()
    H=[];T=[];D=[]
    for m,l in itertools.product(MODELS,LANG):
        V=bank(m,l)
        rows=[]
        for a,(y,u,p) in enumerate(V):
            r=audit(y,u);rows.append(r)
            H.append(dict(**rowkey(m,l,a),**r))
            for k in range(8):
                D.append(dict(**rowkey(m,l,a),v=parity(k&4),z=parity(k&2),r=parity(k&1),target=parity(k),
                           margin=y[k],choice=u[k],mass=p[k]))
        keys='out good forced four single pos dominant order_positive ordered_all order_negative all_edges all_pairs'.split()
        J={k:sum(r[k] for r in rows) for k in keys}
        for t in ['good','pos','order_positive','all_edges','all_pairs']:
            J[t+'_objects']=sum(all(r[t]==(8 if t=='good' else 1) for r in rows[2*i:2*i+2]) for i in range(12))
        for t in ['intercept','v','z','r','vz','vr','zr','vzr']:
            J[t+'_sign']=sum(r['pos_'+t] for r in rows)
            J[t+'_mean']=fmt(sum(coef(v[0],['intercept','r','z','zr','v','vr','vz','vzr'].index(t)) for v in V)/24)
        T.append(dict(model=m,language=l,**J))
        print(m,l,*[J[k] for k in keys],flush=True)
    write('cubes',H);write('resume',T);write('mesures',D)
if __name__=='__main__':main()
