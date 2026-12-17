"""C215. Search only. The numeric optimizer is not needed to verify any certificate."""
from accord import *
import numpy as np
from scipy.optimize import linprog
def integers(x):
    for limit in [1,10,100,1000,10000,1000000]:
        w=[F(float(z)).limit_denominator(limit) for z in x]
        h=math.lcm(*(t.denominator for t in w))
        yield [int(t*h) for t in w]
def solve(A,R):
    a=np.array(A,float)[:,R]
    opt=dict(primal_feasibility_tolerance=1e-8,dual_feasibility_tolerance=1e-8)
    z=linprog(np.ones(len(a)),A_eq=a.T,b_eq=np.zeros(len(R)),bounds=(1,None),method='highs-ds',options=opt)
    if z.success:
        for w in integers(z.x):
            try:check(A,R,'primal',w)
            except AssertionError:continue
            return 'primal',R,w
        raise ArithmeticError('primal')
    # A nonnegative weighted sum of the columns, positive on at least one.
    d=linprog(np.ones(len(R)*2),A_ub=np.vstack([np.c_[-a,a],np.r_[-a.sum(0),a.sum(0)]]),b_ub=np.r_[np.zeros(len(a)),-1],bounds=(0,None),method='highs-ds',options=opt)
    assert d.success,d.message
    v=d.x[:len(R)]-d.x[len(R):]
    for w in integers(v/max(abs(v))):
        try:check(A,R,'dual',w)
        except AssertionError:continue
        return 'dual',[i for i,z in zip(R,w) if z],[z for z in w if z]
    raise ArithmeticError('dual')
def main():
    H=[]
    for m,B,G,bad in groups215():
        A=build(G,B);R=sorted(set(range(len(G)))-set(bad))
        def walk(R,mode):
            n=0
            while R:
                k,C,w=solve(A,R)
                H.append(dict(m=m,separate=B,use=mode,type=k,cards=' '.join(map(str,C)),values=' '.join(map(str,w))))
                if k=='primal':return n,len(R)
                omit=C if mode=='lower' else [C[0]]
                R=[u for u in R if u not in omit];n+=1
                if n>15 and mode!='lower':return n,0
            return n,0
        n,z=walk(R,'lower')
        u,v=walk(R,'upper') if n else (n,z)
        print(m,B,len(A),len(bad),n,z,u,v,flush=True)
        emit('certificats',H)
if __name__=='__main__':main()
