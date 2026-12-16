"""C198. Refine tied leverages by the sorted row of the complete projector. Exact integer arithmetic."""
from rigidite import *
WITNESSES={"6":[1,36,55,20,57,13,14,7,48,24,31],"7":[45,123,89,53,126,2,11,71,85,96,68],"8":[219,26,160,126,158,115,230,136,61,76,46,248],"9":[35,138,282,111,473,186,126,498,213,63,271,265,436],"10":[6,580,486,344,259,371,188,315,981,566,79,33,318,712]}
def strong(F,p):
    k=1+sum((x^(1<<j)) not in F for x in F for j in range(p))
    seen=set()
    bad=tied=0
    for i,j,D in signature(F,p):
        if len(set(D))!=len(F):
            tied+=1
            G=F.copy()
            if i>=0:G[i]^=1<<j
            _,P,H=setup(G,p)
            assert tuple(P[x][x] for x in range(len(G)))==D
            profiles=[(d,tuple(sorted(v))) for d,v in zip(D,P)]
            if len(set(profiles))!=len(F):bad+=1
        seen.add(tuple(sorted(D)))
    return dict(candidates=k,distinct=len(seen),tied=tied,unsettled=bad,certified=int(len(seen)==k and bad==0))
def run(out):
    Z=[]
    with open(ROOT/'listes.csv',encoding='utf8') as f:
        for r in csv.DictReader(f):
            F=list(map(int,r['catalogue'].split()))
            Z.append(dict(n=r['n'],subset=r['subset'],kind=r['kind'],**strong(F,7)))
    write(Z,out/'profils.csv')
    print('confirmed',sum(r['certified'] for r in Z),'/',len(Z),'candidates',sum(r['candidates'] for r in Z))
    W=[]
    for p,F in WITNESSES.items():
        p=int(p)
        z=strong(F,p)
        assert z['candidates']==1+len(F)*p and z['certified']==1
        for i,j,d in signature(F,p):
            X=F.copy()
            if i>=0:X[i]^=1<<j
            assert d==direct(X,p)
        W.append(dict(p=p,n=len(F),**z,rows=' '.join(map(str,F))))
        print(p,len(F),z)
    write(W,out/'petits.csv')
if __name__=='__main__':
    if '--check' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            run(Path(td))
            for f in ('profils.csv','petits.csv'):assert (Path(td)/f).read_bytes()==(ROOT/f).read_bytes()
    else:run(ROOT)
