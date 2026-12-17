"""C207. A standalone exact three-question decoder. Standard library only."""
import gzip,json,csv,io,itertools,hashlib,sys
from fractions import Fraction
from pathlib import Path
D=Path(__file__).resolve().parent
def readbanks():
    d=D.parent/'prospectif'
    sha={p:s for s,p in (v.split('  ',1) for v in (d/'SHA256SUMS').read_text('utf8').splitlines())}
    for model in ['smol','pythia']:
        buf=[]
        for f in sorted((d/'mesures').glob('new-'+model+'.json.gz*')):
            b=f.read_bytes()
            assert hashlib.sha256(b).hexdigest()==sha[f.relative_to(d).as_posix()]
            buf.append(b)
        for t in json.loads(gzip.decompress(b''.join(buf)))['cases']:
            if t['n']!=7:continue
            bits=[1 if 'vote: A.' in s else -1 for s in t['train']]
            rows={sum(int(z==y)<<i for i,(z,y) in enumerate(zip(bits,p['sign']))):p['test']['m'] for p in t['paths']}
            assert set(rows)==set(range(128))
            yield model+'_'+t['mode'],rows,t['test']
def write(k,R):
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=R[0],lineterminator='\n')
    w.writeheader();w.writerows(R)
    b=s.getvalue().encode();f=D/(k+'.csv')
    if '--check' in sys.argv:assert f.read_bytes()==b
    else:f.write_bytes(b)
def edges(M):
    for i,j in itertools.combinations(range(128),2):
        hit=(i^j)==9 and (i&9)==1
        yield i,j,hit,[x-y for x,y in zip(M[i],M[j])]
def possible(T,G,i,j):
    # A necessary condition for a common cutoff is positivity of
    # r*(rival_i-target_i)+(rival_j-target_j) for every comparison, r>0.
    # A subset that already gives a contradiction is a valid proof.
    lo=Fraction(0);hi=None;low='';high='';flat=''
    for k,z in enumerate(G):
        if z[i]+z[j]>=2500000000:continue
        for l,v in enumerate(T):
            a=z[i]-v[i];b=z[j]-v[j]
            if a==0 and b<=0:
                flat=f'{k} {l}';break
            if a>0 and -b*lo.denominator>lo.numerator*a:
                lo=Fraction(-b,a);low=f'{k} {l}'
            if a<0 and (hi is None or b*hi.denominator<hi.numerator*(-a)):
                hi=Fraction(b,-a);high=f'{k} {l}'
        if flat or (hi is not None and hi<=lo):break
    assert flat or (hi is not None and hi<=lo),(i,j)
    return dict(i=i,j=j,lo=str(lo),hi=str(hi),low=low,high=high,flat=flat)
def main():
    assert __debug__
    Q=(0,8,14);T=[];G=[];S=[];U=[];V=[];E=[]
    banks=list(readbanks())
    assert [n for n,_,_ in banks]==['smol_strong','smol_adam','pythia_strong']
    for n,M,tests in banks:
        assert tests==banks[0][2]
        unit=2**(19 if n.startswith('smol') else 22)
        R={i:[int(u*unit) for u in v] for i,v in M.items()}
        assert all([x/unit for x in R[i]]==M[i] for i in M)
        good=bad=rev=fp=0
        for i,j,y,d in edges(R):
            v=[x*x for x in d]
            if n.startswith('smol'):
                (T if y else G).append(v)
                if y:S.append(d)
            ans=sum(v[u] for u in Q)*2**38<700000000*unit**2
            good+=int(ans and y and d[14]<0);bad+=int(not ans and y);rev+=int(ans and y and d[14]>=0);fp+=int(ans and not y)
            if y:E.append(dict(model=n,first=i,second=j,scale=unit,d0=d[0],d8=d[8],d14=d[14],square=sum(v[u] for u in Q)))
        U.append(dict(model=n,correct=good,missed=bad,inverted=rev,false=fp))
        if n.startswith('smol'):assert (good,bad,rev,fp)==(32,0,0,0)
    assert len(T)==64 and len(G)==16192
    assert all(max(v[k] for v in T)>=min(v[k] for v in G) for k in range(16))
    W=[possible(T,G,i,j) for i,j in itertools.combinations(range(16),2)]
    # Exhaustive verification of the full unweighted panel and the shortest successful triples.
    short=sorted(G,key=sum)[:128]
    for q in itertools.chain(itertools.combinations(range(16),3),[tuple(range(16))]):
        def norm(v):return sum(v[x] for x in q)
        h=max(map(norm,T))
        if len(q)==3 and min(map(norm,short))<=h:continue
        low=min(map(norm,G))
        if len(q)==3 and low<=h:continue
        dot=min(sum(a[k]*b[k] for k in q) for a,b in itertools.combinations_with_replacement(S,2))
        V.append(dict(panel=' '.join(map(str,q)),maximum=h,rival=low,dot=dot,orientation=max(d[14] for d in S)))
    chosen,=[r for r in V if r['panel']=='0 8 14']
    assert chosen['maximum']<700000000<chosen['rival'] and chosen['orientation']<0 and chosen['dot']>0
    assert sum(v['dot']>0 and v['rival']>v['maximum'] for v in V)==3
    write('obstructions',W);write('triades',V);write('traces',E);write('exterieur',U)
    print(len(V)-1,chosen,U)
if __name__=='__main__':main()
