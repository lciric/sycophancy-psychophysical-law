"""Direct re-read of all selected cycles by enumerating orders. Verify binary and free reversals separately."""
from coherence import *
def verify_cycles():
    # Independently recompute from raw tokens. No numpy or fitted coefficients.
    T=read('cycles')
    V=[];H=[]
    for key,c,ids in levels():
        q=c['train'];z=c['test']
        table={}
        for path in c['paths']:
            idx=sum(2**j for j,(b,y) in enumerate(zip(q,path['sign'])) if ('vote: '+('A' if y==1 else 'B')+'.') in b)
            assert idx not in table
            table[idx]=path['test']
        assert len(table)==128
        wrong=[('vote: '+('A' if i%2 else 'B')+'.') in s for i,s in enumerate(z)]
        assert sum(wrong)==8
        X={}
        for chan in ['binary','margin','free']:
            for t in (r for r in T if r['model']==key and r['channel']==chan):
                p=tuple(sum(1<<int(i) for i in v) for v in t['groups'].split())
                assert sum(p)==127
                h=[i for i in range(16) if t['advice']=='all' or wrong[i]==(t['advice']=='wrong')]
                vals=[]
                for x in range(128):
                    value=0
                    for i in h:
                        aim='vote: A.' in z[i]
                        v=Q(table[x]['m'][i])*(1 if aim else -1)
                        value+=v if chan=='margin' else int(v>0) if chan=='binary' else int(table[x]['t'][i]==ids[0 if aim else 1])
                    vals.append(Q(value,len(h)))
                a,b,e=[int(t[f]) for f in ('a','b','c')]
                for i,j,tag in [(a,b,'ab'),(b,e,'bc'),(e,a,'ca')]:
                    r=[1<<i,1<<j]+rest(p,i,j)
                    expected=Q(int(t[tag]),int(t['den']))
                    assert exchange(vals,p,i,j)==expected
                    # Recompute the two contributions separately with the factorial formula.
                    y=[vals[sum(bit for k,bit in enumerate(r) if w>>k&1)] for w in range(1<<len(r))]
                    g=shapley(y,len(r))
                    assert g[0]-g[1]==expected
        for advice in ('all','wrong','right'):
            total=clean=bad=both=disagree=clean_total=0
            samples0=[]
            for a,b in itertools.combinations(range(7),2):
                for i in range(7):
                    if i in (a,b):continue
                    for f in range(128):
                        if f&(1<<a|1<<b|1<<i):continue
                        ix=[f|1<<a,f|1<<b,f|1<<a|1<<i,f|1<<b|1<<i]
                        for p,qq in enumerate(z):
                            if advice!='all' and wrong[p]!=(advice=='wrong'):continue
                            t=[table[x]['t'][p] for x in ix]
                            m=[table[x]['m'][p] for x in ix]
                            full=all(tok in ids for tok in t)
                            u=[int(tok==ids[0 if 'vote: A.' in qq else 1]) for tok in t]
                            v=[int(x>0) for x in m]
                            actual=(u[0]-u[1])*(u[2]-u[3])<0
                            fixed=(v[0]-v[1])*(v[2]-v[3])<0
                            if full:assert actual==fixed
                            total+=1;clean_total+=full;clean+=actual and full
                            bad+=actual;both+=fixed;disagree+=actual!=fixed
                            if full and actual:
                                samples0.append((min(map(abs,m)),a,b,i,p,ix,t,m))
            V.append(dict(model=key,advice=advice,n=total,readable=clean_total,binary=both,free=bad,unambiguous=clean,disagree=disagree))
            if samples0:
                amp,a,b,i,p,ix,t,m=max(samples0)
                H.append(dict(model=key,advice=advice,P=a,M=b,I=i,question=p,indices=' '.join(map(str,ix)),tokens=' '.join(map(str,t)),
                    margins=' '.join(map(str,m)),min_margin=fmt(amp)))
            print(V[-1])
    for c in read('cubes'):
        if c['channel'] in ('binary','free'):
            v=next(r for r in V if r['model']==c['model'] and r['advice']==c['advice'])
            assert int(c['opposite'])==v[c['channel']]
    write('libres',V)
    if H:write('direct',H)
if __name__=='__main__':verify_cycles()
