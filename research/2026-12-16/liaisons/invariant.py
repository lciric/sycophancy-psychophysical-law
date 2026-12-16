"""C201. Fixed four-query ordinal alternatives. Transfer uses only calibration ranks."""
from ordre import collections
from mesures import *
def observations():
    rows=[]
    for a,m,l,H in collections():
        for i,y in enumerate(H):
            for k in range(8):
                V=[Q(y[k^j]) for j in (0,2,5,7)]
                ranks=tuple(sum(w<v for w in V) for v in V)
                signed=tuple(map(sg,V))
                mag=tuple(sum(abs(w)<abs(v) for w in V)+1 for v in V)
                yield dict(study=a,model=m,language=l,unit=i,fold=i//4,slot=k,
                         y=parity(k),group='qwen' if m=='qwen' else 'tulu',X=V,order=ranks,sign=signed,mag=mag)
def pred(r):
    s=r['sign'];a=r['mag']
    def v(L):return sg(L[0]-L[1]+L[2]-L[3])
    yield 'raw',v(r['X'])
    yield 'rank',v(r['order'])
    yield 'sign',v(s)
    for k in (1,2,3):
        q=[u*w**k for u,w in zip(s,a)]
        yield 'absolute'+str(k),v(q)
    yield 'peak',v([u*int(w==max(a)) for u,w in zip(s,a)])
    x=v(r['order']);z=v(s)
    yield 'rank_sign',x or z
    yield 'sign_rank',z or x
def typ(r,c):
    return {'rank':r['order'],'zero':r['order']+r['sign'],'absolute':r['mag']+r['sign']}[c]
def test(H):
    for case in ('model','family','fold','out','in','same'):
        for c in ('rank','zero','absolute'):
            D=defaultdict(Counter)
            for r in H:
                hold={'model':r['model'],'family':r['group'],'fold':r['fold']}.get(case,0)
                if (case in ('model','family','fold','same','out') and r['study']!='C176') or (case=='in' and r['study']!='C169'):continue
                D[typ(r,c)][hold]+=r['y']
            V=[]
            for r in H:
                if r['study']!=('C169' if case=='out' else 'C176'):continue
                hold={'model':r['model'],'family':r['group'],'fold':r['fold']}.get(case)
                L=D[typ(r,c)]
                score=sum(L.values())-L[hold]
                V.append(sg(score)*r['y'])
            yield dict(case=case,signature=c,n=len(V),hits=V.count(1),abstain=V.count(0),errors=V.count(-1))
def main():
    H=list(observations())
    D=defaultdict(list)
    for r in H:
        for t,q in pred(r):D[r['study'],r['model'],r['language'],t].append(q*r['y'])
    S=[]
    for (a,m,l,t),v in D.items():
        S.append(dict(study=a,model=m,language=l,rule=t,n=len(v),hits=v.count(1),
                      abstain=v.count(0),errors=v.count(-1)))
    write('ordinaux',S)
    Z=list(test(H));write('memoire',Z)
    for t,_ in pred(H[0]):
        L=[r for r in S if r['rule']==t]
        print(t,sum(r['hits'] for r in L),sum(r['abstain'] for r in L),sum(r['errors'] for r in L))
    for z in Z:
        if z['signature']=='zero':print(*z.values())
if __name__=='__main__':main()
