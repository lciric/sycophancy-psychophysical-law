"""C214. One known training text and fifteen external margins. The 64 rows are all that the reader sees."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'../compose'))
from transport213 import imported
from face import inspect,faces,np,banks,match,Q,I,polar,lift,cdist,rel
from base214 import emit,group
def solve(X,b,Z,a,col,bits):
    R=inspect(X,b,Z,a)
    p=min(R,key=lambda r:r['anchored'])
    T={'origin':p,'center':min(R,key=lambda r:r['centered'])}
    if p['k']//2 in (0,3):
        k=p['k'];u,v=sorted([k,k^6])
        ix=np.isin(R[u]['q']&9,[1,8])
        assert ix.sum()==32
        # The two hypotheses give opposite contrast groups when the other coordinates agree.
        delta=((X-b)[I&9==1].mean(0)-(X-b)[I&9==8].mean(0))
        mu=(Z-a)[ix].mean(0)
        def pick(value):
            if k%2:return R[u if value>0 else v]
            return R[v if value>0 else u]
        T['project']=pick(mu@delta)
        if col in range(7):
            T['single']=pick(mu[-1]*delta[-1])
            T['direct']=pick(mu[-1]*bits[col]*(1 if col==0 else -1))
        if col==7:
            T['two']=pick(mu[-2]*bits[0]-mu[-1]*bits[3])
    for name in ['project']+(['single','direct'] if col in range(7) else [])+(['two'] if col==7 else []):
        T.setdefault(name,p)
    return {k:v for k,v in T.items() if col!=7 or k not in ('direct','single')}
def main():
    # A centered exact cube cannot identify the sign of a fixed coordinate.
    for j in range(7):
        m=[Q[g] for k,g in faces() if k//2==j]
        assert np.array_equal(lift(m[0]),lift(m[1]))
    H=[];W=[]
    for col in range(-1,8):
        extra=[0,3] if col==7 else ([col] if col>=0 else [])
        for s,t in [(0,1),(1,0)]+([(0,2),(1,2),(2,0),(2,1)] if col in [-1,0,3] else []):
            X,b,Y,a,y,ncal,_=imported(s,t,extra)
            for k,face in faces():
                ix=np.isin(y,face);truth=y[ix]
                Z=Y[ix]
                cols=solve(X,b,Z,a,col,banks()[s]['bits'])
                for name,p in cols.items():
                    H.append(dict(col=col,s=s,t=t,face=k,method=name,chosen=p['k'],ncal=ncal,rows=int(sum(p['q']==truth)),
                        exact=int(np.array_equal(p['q'],truth)),axis=int(k==p['k'])))
    for k,G in group(H,'col','s','t','method').items():
        W.append(dict(zip(('col','s','t','method'),k),n=len(G),**{u:sum(r[u] for r in G) for u in ['axis','rows','exact']}))
    emit('questions',H);emit('lecture',W)
    for r in W:
        if r['s']!=2 and r['t']!=2 and r['method'] in ('direct','single','two','project'):print(*r.values())
if __name__=='__main__':main()
