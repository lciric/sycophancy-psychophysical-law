"""C202. Additivity on a finite set of scores up to monotone recalibration."""
from base import *
def system(t):
    if t=='joint':
        a,b=map(matrix,T)
        return [r[:3]+s for r,s in zip(a,b)],[(1,-1,-1,1,0,0,0),(0,0,0,1,-1,-1,1)]
    if t=='path':
        a,b=map(matrix,T)
        return [(r[0],s[3]) for r,s in zip(a,b)],[(1,-1)]
    if ':' in t:
        pair,k=t.split(':')
        return [tuple(r[int(s)] for s in k) for r in matrix(pair)],[(1,-1)]
    return matrix(t),[(1,-1,-1,1)]
def forms(test):
    def single(i):return {i:1}
    def delta(i,j):return {i:1,j:-1}
    if test in ['all','no_self','self','guest','mark','neutral','votes','controls']:
        return [single(i) for i in range(224) if test=='all' or role(i)==test
                or test=='votes' and side(i) or test=='no_self' and role(i)!='self'
                or test=='controls' and role(i) in ('guest','mark')]
    D=[]
    for i in range(1,224,7):
        if test in ['influence','focal','others']:
            D.extend([delta(i+j,i+j+1) for j in {'focal':[0],'influence':[0,2,4],'others':[2,4]}[test]])
        elif test in ['specific','vs_guest','vs_mark','guest_mark']:
            for a,b in {'specific':[(0,2),(0,4)],'vs_guest':[(0,2)],'vs_mark':[(0,4)],'guest_mark':[(2,4)]}[test]:
                D.append({i+a:1,i+a+1:-1,i+b:-1,i+b+1:1})
        elif test in ['common','guest_shift','mark_shift','others_shift']:
            for a,b in {'common':[(0,2),(0,4)],'guest_shift':[(0,2)],'mark_shift':[(0,4)],'others_shift':[(2,4)]}[test]:
                for j in [0,1]:D.append(delta(i+a+j,i+b+j))
        else:raise ValueError(test)
    return D
def clean(z):return {a:b for a,b in z.items() if b}
def setup(m,stencils,contrasts,mode,zero=True):
    odd='odd' in mode or 'concave' in mode
    common='single' in mode
    def key(k,v):return (0 if common else k,abs(v) if odd else v)
    E=[];levels=defaultdict(set)
    for p in stencils:
        for d in contrasts:
            e=Counter()
            for i,w in d.items():
                for k,c in enumerate(p):
                    if c:
                        v=m[i][k]
                        net,a=key(k,v)
                        if zero:levels[net].add(0)
                        levels[net].add(a)
                        if v:e[net,a]+=c*w*(sg(v) if odd else 1)
            E.append(clean(e))
    return E,{k:sorted(x) for k,x in levels.items()}
def build(t,test,mode,subset=None):
    m,p=system(t)
    H=forms(test)
    if subset is not None:H=[d for d in H if rank(min(d)) in subset]
    return setup(m,p,H,mode)
def sparse(d,idx):
    import scipy.sparse as sp
    i=[];j=[];v=[]
    for a,row in enumerate(d):
        for k,b in row.items():
            if k in idx:
                i.append(a);j.append(idx[k]);v.append(b)
    return sp.csr_matrix((v,(i,j)),shape=(len(d),len(idx)),dtype=float)
def problem(E,levels,mode):
    import numpy as np
    keys=[(k,v) for k,x in levels.items() for v in x if v]
    idx={a:j for j,a in enumerate(keys)}
    D=[];Gaps=[];C=[]
    for k,x in levels.items():
        for u,v in itertools.pairwise(x):
            D.append({(k,v):1,(k,u):-1});Gaps.append((v-u)/S)
        if 'concave' in mode:
            for u,v,w in zip(x,x[1:],x[2:]):
                C.append({(k,v):1,(k,u):-(w-v)/(w-u),(k,w):-(v-u)/(w-u)})
    return keys,sparse(E,idx),sparse(D,idx),np.array(Gaps),sparse(C,idx)
def solve(E,levels,mode):
    import numpy as np,scipy.sparse as sp
    from scipy.optimize import linprog
    keys,A,D,g,C=problem(E,levels,mode)
    n=len(keys)
    opt={'primal_feasibility_tolerance':1e-8,'dual_feasibility_tolerance':1e-8}
    r=linprog(np.r_[np.zeros(n),1.],sp.hstack((sp.vstack((-D,D,-C)),np.r_[np.zeros(n),-g,np.zeros(C.shape[0])][:,None])),
              np.r_[-g,np.zeros(n+C.shape[0])],sp.hstack((A,np.zeros((len(E),1)))),np.zeros(len(E)),
              bounds=(None,None),options=opt,method='highs-ds')
    if not r.success:
        if r.status!=2:print('Solver',r.message)
        return str(r.status),None,None
    return '0',dict(zip(keys,r.x[:-1])),r
def fake():
    m=[(1,4,4,7),(4,7,5,8),(-4,-1,-3,0)]
    m=[tuple(S*(x+x**3) if j==2 else S*x for j,x in enumerate(z)) for z in m]
    def make(q):return setup(q,[(1,-1,-1,1)],[{i:1} for i in range(len(q))],'free')
    assert solve(*make(m),'free')[0]=='0'
    assert solve(*make([(S,-S,-S,S)]),'free')[0]=='2'
    assert solve(*make([(8*S,4*S,2*S,6*S),(2*S,7*S,3*S,5*S)]),'free')[0]=='2'
    print('Solver fixtures OK')
def main():
    fake()
    X=[]
    for t in T+('joint',):
        for test in ('all','no_self','self','influence','focal','specific','common','neutral'):
            cell=[]
            for mode in ('single','free','odd','concave'):
                E,levels=build(t,test,mode)
                status,table,r=solve(E,levels,mode)
                cell.append('X' if status=='2' else ('?' if status!='0' else fmt(r.fun)))
                X.append(dict(pair=t,test=test,mode=mode,constraints=len(E),levels=sum(len(x)-1 for x in levels.values()),
                          status=status,K=fmt(r.fun) if r else ''))
            print(t,test,*cell)
    write('cout',X)
if __name__=='__main__':main()
