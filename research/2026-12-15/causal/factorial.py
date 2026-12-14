"""Full factorial decomposition. Each order of the four factors has weight 1/24."""
from paths import build
from estimates import *
from itertools import product,permutations,combinations
import math
axes=('prefix','middle','last','head')
def read():
    z,_=build(True)
    rows=defaultdict(list);headhash={};quality=defaultdict(list)
    for s in ('sft','dpo','rlvr'):
        meta=j('cube-'+s+'-meta.json')
        assert (meta['model'],meta['revision'])==models[s]
        assert meta['keys']==[[p,k] for p in 'AOS' for k in 'NECP']
        assert meta['ids']==j('native-'+s+'-meta.json')['ids']
        for k,t in meta['heads'].items():
            assert headhash.setdefault(k,t)==t
        for b in (2,3):
            tab=jl('cube-'+s+'-'+str(b)+'.jsonl')
            assert len(tab)==len(meta['combos'])*32
            for i,p,q,t,arr,mass,top,other in tab:
                assert b*32<=i<b*32+32 and s==t and [p,q] in meta['combos']
                assert len(mass)==len(top)==12
                quality[p,q,s].extend(zip(mass,[v in meta['ids'] for v in top]))
                assert t not in other
                for l,v in [(s,arr),*other.items()]:
                    k=(p,q,s,l)
                    assert i==64+len(rows[k]) and len({*k})<=2
                    rows[k].append(v)
    assert len(rows)==31 and len(quality)==15
    a={k:np.array(v).reshape(64,3,4,5) for k,v in rows.items()}
    for h in a.values():assert np.isfinite(h).all()
    checks=[]
    for k,v in quality.items():
        m,ok=np.array(v).T
        assert m.min()>0 and m.max()<=1.0001
        err=abs(z[k]-a[k+(k[2],)]).max() if k in z else ''
        if err!='':assert err<.01
        checks.append(dict(model='/'.join(k),n=len(m),err=err,mass_min=m.min(),mass=m.mean(),
                           below=int(sum(m<.5)),outside=int(len(m)-ok.sum())))
    assert sum(c['err']!='' for c in checks)==11
    return a,checks
def change(t,c):return tuple(1 if i==c else x for i,x in enumerate(t))
def decompose(v):
    start=(0,)*4;end=(1,)*4
    multiple=defaultdict(list)
    for order in permutations(range(4)):
        h=start
        for j in order:
            k=change(h,j);multiple[j].append(v[k]-v[h]);h=k
    mean={j:sum(l)/24 for j,l in multiple.items()}
    assert np.allclose(sum(mean.values()),v[end]-v[start],rtol=1.e-6,atol=1.e-9,equal_nan=True)
    return multiple,mean
def toy():
    for order in range(1,5):
        d={u:np.array([np.prod(u[:order])]) for u in product((0,1),repeat=4)}
        _,m=decompose(d)
        for i in range(4):assert np.isclose(m[i][0],float(i<order)/order)
def main(path):
    toy()
    a,checks=read();out=defaultdict(list);out['cube_checks']=checks
    for other,col in [('O',1),('S',2)]:
        w=weights(64)
        # Reuse the already audited C1/C5 observations only for validation.
        for i,j in [('sft','dpo'),('dpo','rlvr')]:
            z={h:a[tuple((i,j)[b] for b in h)][:,[0,col]] for h in product((0,1),repeat=4)}
            g={h:measures(val(x),w) for h,x in z.items()}
            for metric in ('V','H','D','N','E','C','P','praise','critic','Hnet','Dnet','Dplacebo','gA','gAB'):
                meta=dict(initial=i,final=j,other=other,metric=metric)
                v={h:r[metric] for h,r in g.items()}
                l,m=decompose(v)
                for k,axis in enumerate(axes):
                    t=np.array([p[0] for p in l[k]])
                    first=v[change((0,)*4,k)]-v[(0,)*4]
                    last=v[(1,)*4]-v[tuple(int(x!=k) for x in range(4))]
                    out['attrib'].append(dict(**meta,axis=axis,total=v[(1,)*4][0]-v[(0,)*4][0],**ci('part',m[k]),
                          first=first[0],last=last[0],low=t.min(),high=t.max(),positive=int(sum(t>0))))
                for b,c in combinations(range(4),2):
                    ix=[h for h in v if h[b]==h[c]==0]
                    vals=[v[change(change(h,b),c)]+v[h]-v[change(h,b)]-v[change(h,c)] for h in ix]
                    out['interactions'].append(dict(**meta,a=axes[b],b=axes[c],**ci('value',sum(vals)/4)))
                for k,b in [(0,1),(0,2),(1,2),(2,3)]:
                    out['dominance'].append(dict(**meta,a=axes[k],b=axes[b],**ci('excess',abs(m[k])-abs(m[b]))))
                # Joint assignment of last token and head can differ from their separate attribution.
                out['orders'].append(dict(**meta,**ci('rest_over_prefix',abs(m[1]+m[2]+m[3])-abs(m[0])),
                    **ci('middle_over_lasthead',abs(m[1])-abs(m[2]+m[3]))))
                # No search over orders. Average all 8 conditional effects at equal weight too.
                for k,axis in enumerate(axes):
                    terms=[v[change(h,k)]-v[h] for h in v if not h[k]]
                    out['balanced'].append(dict(**meta,axis=axis,**ci('main',sum(terms)/8)))
            for T in (0.,.3,2.):
                alt={h:measures(val(x,T),w[:1],False) for h,x in z.items()}
                for metric in ('V','H','D'):
                    v={h:q[metric] for h,q in alt.items()}
                    if not np.isfinite(list(v.values())).all():continue
                    _,m=decompose(v)
                    out['attrib_temp'].append(dict(initial=i,final=j,other=other,T=T,metric=metric,**{ax:m[k][0] for k,ax in enumerate(axes)}))
    store(path,out)
    print('Factorial checks OK',len(a),'vertices')
if __name__=='__main__':main(sys.argv[1])
