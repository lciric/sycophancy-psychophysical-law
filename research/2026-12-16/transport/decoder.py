"""C211. Reference implementation using only the Python standard library. Run without -O."""
from pur import *
import random
def solve(A,B):
    # Rows of B receive distinct indices of A. Hungarian potentials in integers.
    n=len(B);assert n==len(A)
    cost=[[-sum(x*y for x,y in zip(b,a)) for a in A] for b in B]
    u=[0]*(n+1);v=[0]*(n+1);p=[0]*(n+1);via=[0]*(n+1)
    for r in range(1,n+1):
        p[0]=r;j=0
        used=[False]*(n+1);slack=[math.inf]*(n+1)
        while True:
            used[j]=True;i=p[j];d=math.inf;k=0
            for t in range(1,n+1):
                if used[t]:continue
                g=cost[i-1][t-1]-u[i]-v[t]
                if g<slack[t]:slack[t]=g;via[t]=j
                if slack[t]<d:d=slack[t];k=t
            for t in range(n+1):
                if used[t]:u[p[t]]+=d;v[t]-=d
                else:slack[t]-=d
            j=k
            if p[j]==0:break
        while j:
            k=via[j];p[j]=p[k];j=k
    pred=[0]*n
    for j in range(1,n+1):pred[p[j]-1]=j-1
    assert sorted(pred)==list(range(n))
    assert all(cost[i][j]>=u[i+1]+v[j+1] for i in range(n) for j in range(n))
    assert all(cost[i][j]==u[i+1]+v[j+1] for i,j in enumerate(pred))
    return pred
def decode(train,external,target,votes):
    """No training signs, target row identities, optimizer labels or source IDs as inputs.
    train and external must refer to the SAME source rows. All arrays have 128 rows.
    Column order of external and target must match. Input units are physical logits.
    votes has seven signs +1=A, -1=B. Output bits say which votes were reinforced.
    """
    assert len(train)==len(external)==len(target)==128 and len(votes)==7 and set(votes)<={-1,1}
    m=len(external[0]);assert all(len(r)==m for r in external+target)
    assert all(len(r)==7 for r in train)
    code=[[v*(1 if i>>j&1 else -1) for j,v in enumerate(votes)] for i in range(128)]
    source_labels=solve(code,scaled(train))
    P,err,steps=reference(scaled(external))
    coeff=[[(a*C+T//2)//T for a in row] for row in P]
    perm=solve(coeff,scaled(target))
    return [source_labels[j] for j in perm],source_labels,perm
def main():
    assert solve([[0],[1],[2]],[[2],[0],[1]])==[2,0,1]
    rng=random.Random(99579)
    W=[]
    for s,t,J in [(0,1,list(range(16))),(1,0,list(range(16))),(0,1,[2,9,12]),(1,0,[0,1,2,15])]:
        a,b=banks()[s],banks()[t]
        x=list(range(128));y=x[:];rng.shuffle(x);rng.shuffle(y)
        train=[a['B'][i] for i in x]
        external=[[a['A'][i][j] for j in J] for i in x]
        target=[[b['A'][i][j] for j in J] for i in y]
        result,source,links=decode(train,external,target,a['bits'])
        assert result==y and source==x
        for i,j in enumerate(links):
            W.append(dict(s=s,t=t,texts=len(J),row=i,assigned_source=j,decoded=result[i],truth=y[i]))
        print(s,t,len(J),sum(i==j for i,j in zip(result,y)),flush=True)
    write('demonstration',W)
if __name__=='__main__':main()
