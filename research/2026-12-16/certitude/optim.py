"""C216. Propose exact affine minimax certificates from numerical vertices. No scores used by proof."""
from proposer import *
def solve(rows,n):
    piv={}
    for h in rows:
        a=list(map(F,h))
        for i,v in sorted(piv.items()):
            if a[i]:a=[s-a[i]*b for s,b in zip(a,v)]
        i=next((k for k in range(n) if a[k]),None)
        if i is None:continue
        a=[s/a[i] for s in a]
        for j,v in piv.items():
            if v[i]:piv[j]=[s-v[i]*b for s,b in zip(v,a)]
        piv[i]=a
        if len(piv)==n:break
    assert len(piv)==n
    return [piv[i][-1] for i in range(n)]
def proposals(Z,y):
    # For A c + s*t = b at an active row, s=+1 means target above the prediction.
    A=[list(z)+[1] for z in Z]
    T=np.asarray(A,dtype=float)
    b=np.asarray(y,dtype=float)/scale
    M=np.c_[np.r_[T,-T],-np.ones(128)]
    z=linprog([0]*7+[1],A_ub=M,b_ub=np.r_[b,-b],bounds=(None,None),method='highs',
          options=dict(threads=1,primal_feasibility_tolerance=1e-10,dual_feasibility_tolerance=1e-10))
    assert z.success
    v=b-T@z.x[:-1]; idx=sorted(range(64),key=lambda j:-abs(v[j]))
    s=[1 if x>0 else -1 for x in v]
    sol=solve([A[j]+[s[j],y[j]] for j in idx],8)
    d=math.lcm(*(x.denominator for x in sol))
    coef=[int(x*d) for x in sol]
    assert max(abs(y[j]*d-dot(A[j],coef[:7])) for j in idx)==coef[7]
    h=np.abs(z.ineqlin.marginals).reshape(2,64).sum(0)
    J=[i for i in idx if h[i]>1e-9]
    W=solve([[A[i][j] for i in J]+[0] for j in range(7)]+[[s[i] for i in J]+[1]],len(J))
    e=math.lcm(*(x.denominator for x in W));w=[int(x*e) for x in W]
    assert dot(w,[y[i] for i in J])*d==sum(map(abs,w))*coef[7]
    return dict(den=d,coefficients=string(coef[:7]),radius=coef[7],indices=string(J),weights=string(w))
def main():
    H=[]
    for (t,k),X,Z,_ in tables():
        for j,y in enumerate(zip(*X)):
            H.append(dict(model=t,face=k,column=j,**proposals(Z,y)))
        if k%4==0:print(t,k,flush=True)
    emit('optimum',H)
if __name__=='__main__':main()
