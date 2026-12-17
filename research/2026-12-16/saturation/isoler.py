"""C207. Exact tests for 32 exchanges, by squared integer distance and inner products."""
from paires import *
def setup(Y,a=0,b=3):
    i,j=np.triu_indices(128,1)
    T=pairs(a,b);u,v=T.T
    flag=np.zeros((128,128),bool);flag[u,v]=True
    assert (u<v).all()
    other=np.column_stack([i[~flag[i,j]],j[~flag[i,j]]])
    assert len(other)==8096
    D=Y[u]-Y[v];F=Y[other[:,0]]-Y[other[:,1]]
    assert max(abs(int(Y.min())),abs(int(Y.max())))**2*64<2**63-1
    return D,F,T,other
def summary(Y,scale,a=0,b=3):
    d,f,T,O=setup(Y,a,b)
    t=np.sum(d*d,1);u=np.sum(f*f,1)
    h=int(t.max());l=int(t.min());p=int(u.min())
    g=d@d.T
    mark=lambda n:' '.join(map(str,n))
    # Absolute strict cut between squared distances h and p.
    # For any oriented reference of squared length q, retain pairs below k*q.
    # This works uniformly iff h/l < p/h (strict criterion with the reference
    # pair included). The same is necessary when the anchor can be reused.
    return dict(minimum=l,maximum=h,rival=p,scale=scale,near=int(h<p),
        orient=int(g.min()>0),dot=int(g.min()),light=mark(T[t.argmin()]),heavy=mark(T[t.argmax()]),
        nearest_rival=mark(O[u.argmin()]),lo=str(Q(h,l)) if l else '',hi=str(Q(p,h)) if h else '',
        uniform=int(h*h<p*l),x2=int(h<4*l and 4*h<p),gap=fmt((math.sqrt(p)-math.sqrt(h))/scale),
        radius=fmt((math.sqrt(p)-math.sqrt(h))/(4*math.sqrt(Y.shape[1])*scale)))
def shortlist(Y):
    # Reduced list of non-target constraints via masking on queried subsets.
    d,f,t,o=setup(Y)
    return d,d*d,f*f,(d[:,None,:]*d[None,:,:]).reshape(-1,Y.shape[1])
def check(p,R):
    d,t,f,g=R
    q=t[:,p].sum(1)
    if np.min(g[:,p].sum(1))<=0:return False
    return np.min(f[:,p].sum(1))>q.max()
def main():
    H=[];L=[];P=[];W=[];Z=[];V=[]
    C=cubes()
    for c in C:
        for i,j in itertools.combinations(range(7),2):
            h=summary(c.M,c.scale,i,j)
            H.append(dict(model=c.key,a=i,b=j,**h))
        print(c.key,H[-19],flush=True)
        for obj in range(8):
            idx=np.arange(16)//2!=obj
            W.append(dict(model=c.key,omitted=c.objects[obj*2],**summary(c.M[:,idx],c.scale)))
    ranks=lambda c:(c.M[:,None,:]>c.M[None,:,:]).sum(1)*2+(c.M[:,None,:]==c.M[None,:,:]).sum(1)-1
    for name in ['raw','rank']:
        bank=[c.M if name=='raw' else ranks(c) for c in C[:2]]
        R=[shortlist(M) for M in bank]
        d,e=[u[0] for u in R]
        cr=d@e.T
        assert max(abs(int(d.min())),abs(int(d.max())))*max(abs(int(e.min())),abs(int(e.max())))*16<2**63
        for c,Y in zip(C,bank):
            V.append(dict(model=c.key,units=name,crossdot=cr.min(),**summary(Y,c.scale if name=='raw' else 2)))
        todo={'sgd','adam','common','transfer'}
        for n in range(1,17):
            wins=Counter();first={}
            for p in itertools.combinations(range(16),n):
                yes=[check(p,v) if (k in todo or 'common' in todo or 'transfer' in todo) else False for k,v in zip(['sgd','adam'],R)]
                ok={'sgd':yes[0],'adam':yes[1],'common':all(yes),'transfer':all(yes) and np.min(d[:,p]@e[:,p].T)>0}
                for k,v in ok.items():
                    if v and k in todo:
                        wins[k]+=1
                        if k not in first:first[k]=p
            for k in sorted(todo):
                P.append(dict(units=name,test=k,n=n,tried=math.comb(16,n),pass_count=wins[k],first=' '.join(map(str,first.get(k,[])))))
                if wins[k]:
                    for c,Y in zip(C,bank):
                        if k=='sgd' and c is C[1] or k=='adam' and c is C[0]:continue
                        L.append(dict(units=name,test=k,model=c.key,columns=' '.join(map(str,first[k])),**summary(Y[:,first[k]],c.scale if name=='raw' else 2)))
                    todo.remove(k)
            if not todo:break
            print(name,n,sorted(todo),flush=True)
    save('rayon',H);save('separer',V);save('supprimer',W);save('panels',P);save('solutions',L)
    print(V)
if __name__=='__main__':main()
