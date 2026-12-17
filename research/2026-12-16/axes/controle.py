"""C206. Standalone standard-library check of the counting obstruction and the universal encoder."""
from pathlib import Path
import gzip,json,csv,itertools
from collections import Counter
D=Path(__file__).resolve().parent
def table(k):return list(csv.DictReader((D/(k+'.csv')).read_text('utf8').splitlines()))
def counts(i,axes):
    return tuple(7-(i^(2*k)).bit_count() for k in axes)
def margins():
    u={}
    for m in ['smol','pythia']:
        parts=sorted((D.parent/'prospectif/mesures').glob('new-'+m+'.json.gz*'))
        z=json.loads(gzip.decompress(b''.join(p.read_bytes() for p in parts)))
        for c in z['cases']:
            if c['n']!=7:continue
            s=[1 if 'vote: A.' in t else -1 for t in c['train']]
            M={sum(int(y==r)<<j for j,(y,r) in enumerate(zip(o['sign'],s))):o['test']['m'] for o in c['paths']}
            assert set(M)==set(range(128))
            u[m+'_'+c['mode']]=M
    return u
def check(v,M):
    q=int(v['q'])
    a,b=([int(i) for i in v[k].split()] for k in ('higher','lower'))
    assert len(set(a+b))==8 and len(a)==len(b)==4
    gap=min(M[i][q]-M[j][q] for i,j in zip(a,b))
    assert gap>0 and gap*int(v['scale'])==int(v['gap'])
    for t in [t for t in range(128) if t.bit_count()<=2 or t==73]:
        assert sum((i&t)==t for i in a)==sum((i&t)==t for i in b)
    return a,b
def check_axes():
    assert __debug__
    allm=margins()
    for model,M in allm.items():
        masks=set()
        for v in table('collectifs'):
            if v['model']!=model:continue
            a,b=check(v,M)
            mask=int(v['mask'],16)
            ix=[j for j in range(64) if mask>>j&1]
            assert Counter(counts(i,ix) for i in a)==Counter(counts(i,ix) for i in b)
            masks.add(mask)
        k=1 if model=='smol_strong' else 4
        # Each surviving list of k axes must escape every verified mask.
        T=[sum(1<<j for j,m in enumerate(sorted(masks)) if m>>i&1) for i in range(64)]
        def visit(p,live):
            if len(p)==k:
                if not live:yield p
                return
            for i in range(p[-1]+1 if p else 0,65-k+len(p)):
                yield from visit(p+(i,),live&T[i])
        S=set(visit((),(1<<len(masks))-1))
        assert len(S)=={'smol_strong':32,'smol_adam':33,'pythia_strong':0}[model]
        if model!='smol_strong':
            assert sum(m.bit_count()==32 for m in masks)==42
            # On every text individually, cover all count pairs. Check some 4-point
            # assignments in the raw margins, without trusting the search code.
            rows=[r for r in table('certificats') if r['model']==model]
            for q in range(16):
                missing=set(itertools.combinations(range(64),2))
                for v in rows:
                    if int(v['q'])!=q:continue
                    a,b=check(v,M)
                    # Compare all axis pairs via a common signed switch, then check
                    # the complete histogram at once for each surviving mask.
                    for j in b:
                        axes=[k for k in range(64) if counts(a[0],[k])==counts(j,[k])]
                        if not axes:continue
                        if sorted(counts(t,axes) for t in a)==sorted(counts(t,axes) for t in b):
                            missing.difference_update(itertools.combinations(axes,2))
                assert not missing,(model,q,len(missing))
        print(model,len(masks),'verified joint histograms,',len(S),'unresolved by these at dimension',k)
    axes=[0,15,22,36,56]
    c=[counts(i,axes) for i in range(128)]
    assert {tuple(i for i,t in enumerate(c) if t==v) for v in set(c) if c.count(v)>1}=={(25,70),(57,102)}
    assert len({counts(i,axes+[1]) for i in range(128)})==128
    # Across all functions, these two indicators can adjust the two exceptional differences independently.
    assert [(int(i&1),int(i&1 and bool(i&32))) for i in [25,70,57,102]]==[(1,0),(0,0),(1,1),(0,0)]
    print('Universal five-axis encoder with two corrections verified')
if __name__=='__main__':check_axes()
