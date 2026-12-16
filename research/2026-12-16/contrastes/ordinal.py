"""C200. Ordinal choices require no alignment, no individual identifiers, no trained scale."""
from palier import samples,exact,cost,status,linear_sum_assignment,outcome,gap,apply,Q
from transfert import *
from scipy.special import ndtri,logit
from preuves200 import rows

def calibrate(v,w):
    n=v.size
    x=np.sort(v.ravel())
    def place(z):
        a,b=np.searchsorted(x,z,'left'),np.searchsorted(x,z,'right')
        return np.clip(.5*(a+b),.5,n-.5)/n
    return place(v),place(w)
def adjust(A,B,base,metric):
    if base=='column':
        pairs=[calibrate(x,z) for x,z in zip(A.T,B.T)]
        P,T=[np.array(s).T for s in zip(*pairs)]
    elif base=='absolute':
        p,t=calibrate(abs(A),abs(B))
        P,T=.5+.5*p,.5+.5*t
    else:P,T=calibrate(A,B)
    func={'uniform':lambda u:2*u-1,'normal':ndtri,'logistic':logit}[metric]
    if base=='absolute':return func(P)*np.sign(A),func(T)*np.sign(B)
    return func(P),func(T)
readers=list(itertools.product(('column','pooled','absolute'),('uniform','normal','logistic')))

def perturbed(A):
    V=A.copy()
    for r in rows('multiple'):
        a,b,q=[float(Q(r[k])) for k in ('low','high','increment')]
        V+=np.sign(A)*np.clip((abs(A)-a)/(b-a),0,1)*q
    # Verifies no ties or reversals were introduced by floating operations.
    t=sorted(set(zip(abs(A.ravel()),abs(V.ravel()))))
    assert all(x[0]<y[0] and x[1]<y[1] for x,y in zip(t,t[1:]))
    return V
def run_banks():
    R=[]
    for ix,(key,X,Y) in enumerate(samples()):
        rng=np.random.default_rng(20009+ix)
        P=perturbed(X)
        C=[np.column_stack([rng.permutation(v) for v in X.T]) for _ in range(8)]
        for base,metric in readers:
            def readout(A):return adjust(A,A,base,metric)[0]
            A=readout(X)
            assert np.array_equal(A,readout(P))
            V,d=exact(A)
            state=status(cost(V,Y))
            null=[]
            def hits(z):
                M=z@Y.T
                return int((linear_sum_assignment(-M)[1]==np.arange(len(Y))).sum())
            for W in C:null.append(hits(readout(W)))
            R.append(dict(**key,base=base,metric=metric,state=state,hits=hits(A),null_max=max(null),
                       null_sum=sum(null),null_complete=sum(v==len(Y) for v in null)))
    return R
def predict(A,Z,B):
    M=augment(A)
    W=np.linalg.lstsq(M,Z,rcond=None)[0]
    direct=sign(augment(B)@W)
    order=[];succession=np.zeros_like(direct)
    for it in bits:
        S=sorted(order)
        Q=augment(np.c_[A,Z[:,S]])
        W=np.linalg.lstsq(Q,Z,rcond=None)[0]
        h=np.diag(Q@np.linalg.pinv(Q))
        assert np.min(1-h)>1.e-9
        loss=(((Z-Q@W)/(1-h[:,None]))**2).mean(axis=0)
        j=min((k for k in bits if k not in S),key=lambda k:(loss[k],k))
        succession[:,j]=sign(augment(np.c_[B,succession[:,S]])@W[:,j])
        order.append(j)
    return direct,succession,''.join(map(str,order))
def run_held():
    R=[]
    ref={(z['model'],z['mode'],z['split'],int(z['fold']),z['labels'],z['method']):z
         for z in rows('transfert') if z['plan'] in ('direct','learned') and z['method'] in ('direct','sequence')}
    for key,Y,X,T,P,D in banks():
        V=perturbed(X)
        for tag,i,j,Z in splitsets(Y):
            for base,metric in [('raw','raw')]+readers:
                if base=='raw':A,B=X[i],X[j]
                else:
                    A,B=adjust(X[i],X[j],base,metric)
                    C,E=adjust(V[i],V[j],base,metric)
                    assert np.array_equal(A,C) and np.array_equal(B,E)
                U,S,order=predict(A,Z,B)
                q=dict(**key,**tag)
                if base=='raw':
                    assert int(ref[(*q.values(),'direct')]['correct'])==count(U,Y[j])['correct']
                    test=ref[(*q.values(),'sequence')]
                    assert int(test['correct'])==count(S,Y[j])['correct'] and test['order']==order
                R.append(dict(**q,base=base,metric=metric,order=order,direct=count(U,Y[j])['correct'],
                              sequence=count(S,Y[j])['correct']))
    return R
def main(out):
    A=run_banks();H=run_held()
    for base,m in readers:
        K=[z for z in A if z['base']==base and z['metric']==m and z['n']==36]
        assert len(K)==12
        print(base,m,sum(z['state']=='strict' for z in K),sum(z['state']=='tie' for z in K),
              sum(z['null_complete'] for z in K),flush=True)
    write('ordinal',A,out);write('hors_liste',H,out)
if __name__=='__main__':run(main,['ordinal','hors_liste'])
