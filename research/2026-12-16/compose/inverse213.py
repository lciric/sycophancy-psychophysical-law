"""C213. Restrict changes to one table of 32 weak exchanges between two optimizers."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'../manquants'))
from opposition import examples,solve
from base212 import np,weak
from commun213 import emit,fetch,F
from scipy.optimize import linprog,milp,Bounds,LinearConstraint
def directions():
    H,t=examples([0,1],0,3)
    assert t==[(int(i),a,b) for i in weak for a in range(2) for b in range(2)]
    return np.array(H,dtype=np.int64).reshape(32,4,16)
def costs(base):
    return np.array([int((k^base).bit_count()) for k in range(4)])
def whiten(H):
    A=H.reshape(-1,16).astype(float)
    _,s,V=np.linalg.svd(A,full_matrices=False)
    return ((A@V.T)/s).reshape(H.shape)
def trial(H,base,limit):
    # Floating exploration only. One positive atom per context, unit total weight.
    X=whiten(H).reshape(-1,16);n=len(X);J=np.eye(n)
    A=np.vstack([np.c_[X.T,np.zeros((16,n))],np.r_[np.ones(n),np.zeros(n)],np.c_[J,-J],np.c_[np.zeros((32,n)),J.reshape(32,4,n).sum(1)]])
    lo=np.r_[np.zeros(16),1,np.full(n+32,-np.inf)]
    hi=np.r_[np.zeros(16),1,np.zeros(n),np.ones(32)]
    c=np.r_[np.zeros(n),np.tile(costs(base),32)]
    z=milp(c,integrality=np.r_[np.zeros(n),np.ones(n)],bounds=Bounds(0,1),
       constraints=LinearConstraint(A,lo,hi),options=dict(time_limit=limit,mip_rel_gap=0.,node_limit=12000))
    print(base,z.message,z.fun,z.mip_dual_bound,z.mip_node_count,flush=True)
    if z.x is None:return
    g=z.x[n:].reshape(32,4)
    use=np.where(g.max(1)>.5,g.argmax(1),base)
    verify(H,use,base)
def verify(H,use,base):
    tag,h,w=solve(H[np.arange(32),use].tolist())
    print(tag,sum(costs(base)[use]),''.join(map(str,use)),list(map(int,h)),flush=True)
if __name__=='__main__':
    H=directions()
    for b in (0,3):
        verify(H,np.full(32,b),b)
        trial(H,b,70.)
