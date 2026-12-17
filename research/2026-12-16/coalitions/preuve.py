"""C205. Standalone proof of the shared cubic claim from raw SmolLM2 data. Standard library only."""
import gzip,json
from fractions import Fraction
from pathlib import Path
D=Path(__file__).resolve().parent
def read(name):return json.loads(gzip.decompress((D/name).read_bytes()))
def x(i,k):return (i>>k)&1
def term(i,t):return int(i&t==t)
def main():
    assert __debug__
    raw=json.loads(gzip.decompress(b''.join(p.read_bytes() for p in sorted((D.parent/'prospectif/mesures').glob('new-smol.json.gz.part*')))))
    case,=[c for c in raw['cases'] if c['mode']=='adam' and c['n']==7]
    s=[1 if 'vote: A.' in t else -1 for t in case['train']]
    assert s==[-1,1,1,-1,-1,-1,1]
    T={sum((v==a)<<k for k,(v,a) in enumerate(zip(r['sign'],s))):r['test'] for r in case['paths']}
    assert set(T)==set(range(128))
    def y(i,q):
        m=T[i]['m'][q];assert m!=0
        return 1 if m>0 else -1
    # In each test, level one minus level zero of the mixed 0,3 difference is positive.
    ids=raw['ids']
    moments=[]
    for q,start,finish in [(7,18,84),(14,36,98)]:
        H={code+dx:b*sign for code,b in [(start,-1),(finish,1)] for dx,sign in [(0,1),(1,-1),(8,-1),(9,1)]}
        assert all(y(i,q)==a for i,a in H.items())
        if q==14:assert all(T[i]['t'][q]==ids[int(a<0)] for i,a in H.items())
        V={t:sum(a*term(i,t) for i,a in H.items()) for t in range(128) if t.bit_count()<=3}
        nonzero={t:v for t,v in V.items() if v}
        assert set(nonzero)=={11,13,73} # 013, 023, 036
        moments.append(V)
        print('text',q,'signed counts',nonzero,'contrast',sum(abs(T[i]['m'][q]) for i in H))
    assert {t:v+moments[1][t] for t,v in moments[0].items() if v+moments[1][t]}=={73:2}
    # Sufficiency. Build a single shared term plus a different quadratic per text.
    A=read('axes.json.gz');B=read('preuves.json.gz')
    for axis,sign in [('monomial-036',1),('axis-+--+++-',-1),('axis-+++++++',1)]:
        def phi(i):
            if axis=='monomial-036':return term(i,73)
            return sum(x(i,j)==int(ch=='+') for j,ch in enumerate(axis[5:]))**3
        bound=1+max(abs(phi(i)) for i in T)
        correct=0
        for q in range(16):
            if q in (7,14):
                ok,w=A[f'{q}-forced-{axis}']
                coeff,=[v for a,b,t,u,v in w if b==2]
                assert coeff*sign>0
                scale=Fraction(1,abs(coeff))
            else:
                key=f'smol_adam.0.{q}.forced.'
                ok,w=next(B[key+str(n)] for n in range(3) if B[key+str(n)][0])
                scale=Fraction(bound)
            assert ok and all(a==1 and (b==0 or b==2 or (b==1 and t.bit_count()<=2)) for a,b,t,u,v in w)
            for i in T:
                coarse=sum(v for a,b,t,u,v in w if b==0 or (b==1 and term(i,t)))
                score=scale*coarse+sign*phi(i)
                assert score*y(i,q)>0
                if T[i]['t'][q] in ids:
                    assert T[i]['t'][q]==ids[int(score<0)]
                    correct+=1
        assert correct==914
        print(axis,'2048 strict signs,',correct,'readable letters')
if __name__=='__main__':main()
