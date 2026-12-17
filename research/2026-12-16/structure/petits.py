"""C215. Verify minimum removals within object and name-pair families. Use only integer certificates."""
from accord import *
def verify_bundle(A,R,proof):
    for k,i,v in proof:
        check(A,i,k,v)
        assert len(i)==len(set(i)) and set(i)<=set(R)
    left={tuple(sorted(i)) for k,i,w in proof if k=='dual'}
    size=max([len(i) for k,i,w in proof if k=='primal']+[0])
    for q in itertools.combinations(R,size+1):
        assert any(set(i)<=set(q) for i in left)
    return len(R)-size
def bundles():
    for m,B,G,bad in groups215():
        for width in [4,8]:
            for i in range(0,96,width):
                T=G[i:i+width]
                assert all(k['i']//(width//4)==i//width for k,x,y in T)
                R=[j for j in range(width) if i+j not in bad]
                yield m,B,width,i//width,T,R
def main():
    H=[];W=[]
    Z=fetch('locaux')
    for n,(m,B,width,i,G,R) in enumerate(bundles()):
        rows=[z for z in Z if int(z['n'])==n]
        A=build(G,B)
        proof=[(z['kind'],list(map(int,z['cards'].split())),list(map(int,z['values'].split()))) for z in rows]
        extra=verify_bundle(A,R,proof)
        H.append(dict(model=m,separate=B,width=width,id=i,removed=width-len(R)+extra,extra=extra))
    for k,Q0 in group(H,'model','separate','width').items():
        W.append(dict(zip(('model','separate','width'),k),groups=len(Q0),fail=sum(v['removed']>0 for v in Q0),
             removed=sum(v['removed'] for v in Q0),extra=sum(v['extra'] for v in Q0)))
    emit('echelles_locales',H);emit('cout_local',W)
if __name__=='__main__':main()
