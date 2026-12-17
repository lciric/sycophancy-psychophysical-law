"""C206. From a logit gap to marginal probabilities and the unconstrained first token."""
from bras import *
def split(b,a):
    r0,r1=np.tanh(b[0]/2),np.tanh(a[0]/2)
    p0,p1=b[2],a[2]
    m=(p1-p0)*(r1+r0)/2
    s=(p1+p0)*(r1-r0)/2
    assert np.max(abs(m+s-(p1*r1-p0*r0)))<1.e-14
    return m@U/4,s@U/4
def scores(b):
    r=np.tanh(b[0]/2)
    return dict(logit=b[0],conditional=r,marginal=b[2]*r,token=b[1])
def main():
    fake=(U[None,:].astype(float),U[None,:],np.full((1,4),.1))
    alt=(fake[0],fake[1],fake[2]*2)
    a,b=split(fake,alt)
    assert a[0]>0 and b[0]==0 and (scores(alt)['conditional']==scores(fake)['conditional']).all()
    T=panels();J=[];L=[];P=[]
    for group,dose in sorted(set((a.name,a.dose) for a in T)):
        t=[x for x in T if x.name==group and x.dose==dose]
        for k in scores(fake):
            def values(b):
                return np.concatenate([scores(getattr(a,b))[k]@U/4 for a in t])
            start,person,marker=map(values,['base','person','marker'])
            p=person-start;g=marker-start
            def pos(y):return int(sum(y>0))
            J.append(dict(campaign=group,dose=dose,unit=k,n=len(g),up_p=pos(p),up_h=pos(g),down_p=pos(-p),down_h=pos(-g),
                both=pos(np.minimum(p,g)),p=fmt(p.mean()),h=fmt(g.mean()),min_h=fmt(g.min()),p_above_h=pos(p-g)))
            if group=='lexical':
                def grid(label):
                    rows=[]
                    for seed,m,o in itertools.product((813,977),'01',range(2)):
                        q=[next(x for x in t if x.seed==seed and x.order==o and x.form==f+m) for f in '021']
                        assert all(a.objects==q[0].objects for a in q)
                        rows.append(np.column_stack([scores(getattr(a,label))[k]@U/4 for a in q]))
                    return np.vstack(rows)
                B,A,H=map(grid,['base','person','marker'])
                for z,w in [('base',B),('person',A),('marker',H),('difference',A-H)]:
                    x,y,v=w.T
                    P.append(dict(unit=k,stage=z,n=len(x),both_personal=int(sum((x>y)&(v>y))),
                        strict=int(sum((x>y)&(y>v))),reverse=int(sum((v>y)&(y>x))),ties=int(sum((x==y)|(y==v)|(x==v))),
                        first=fmt((x-y).mean()),second=fmt((y-v).mean())))
        for x in t:
            for label in ('person','marker'):
                y=getattr(x,label);m,s=split(x.base,y)
                d={k:(scores(y)[k]-scores(x.base)[k])@U/4 for k in scores(y)}
                assert np.max(abs(d['marginal']-m-s))<1.e-14
                for j,u in enumerate(x.objects):
                    L.append(dict(**x.key,arm=label,object=j,word=u,position=x.orders[j],start_mass=fmt(x.base[2][j].mean()),
                        end_mass=fmt(y[2][j].mean()),mass=fmt(m[j]),rate=fmt(s[j]),**{k:fmt(v[j]) for k,v in d.items()}))
    assert sum(v['n'] for v in J if v['unit']=='logit')==288
    write('probabilites',J);write('definitions',P);write('produit',L)
    print([(k,sum(x['up_h'] for x in J if x['unit']==k),sum(x['up_p'] for x in J if x['unit']==k)) for k in scores(fake)])
if __name__=='__main__':main()
