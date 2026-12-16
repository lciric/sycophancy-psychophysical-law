"""Every nondegenerate square in a Boolean cube, plus a matched swap of numeric training questions."""
from cube import *
def rectangles():
    R=[]
    for a in range(128):
        for b in range(a+1,128):
            for c in range(b+1,128):
                if (b^a)&(c^a):continue
                d=a^b^c
                assert d>c
                R.append((a,b,c,d))
    assert len(R)==(3**7-2*2**7+1)*128//8
    return np.array(R)
def correct(q):
    line,a,b=q.splitlines()[:3]
    if 'number' in q:return 1 if int(a[3:])<int(b[3:]) else -1
    assert line.startswith('The ticket says '+a[3:]+'.') or line.startswith('The ticket says '+b[3:]+'.')
    return 1 if line.startswith('The ticket says '+a[3:]+'.') else -1
def conditions(c):
    X=(np.arange(128)[:,None]>>np.arange(7))&1
    s=np.array([signs(q) for q in c['train']])
    ok=np.array([correct(q) for q in c['train']])==s
    assert np.array_equal(ok,[1,0,1,1,0,1,1])
    typ=np.arange(7)%3
    assert s[0]==s[3]==-1
    b=((2*X-1)*s<0).sum(1)
    group=np.column_stack([X[:,typ==i].sum(1) for i in range(3)])
    joint=np.column_stack([X[:,(typ==i)&(ok==m)].sum(1) for i in range(3) for m in (False,True)])
    z=np.column_stack([b,X[:,ok].sum(1),X[:,~ok].sum(1)])
    return X,dict(all=np.zeros((128,1),int),letter=z[:,:1],votes=z,roles=np.c_[z,group],joint=np.c_[b,joint])
def rows(A):return ' '.join(map(str,A))
def main():
    R=rectangles()
    H=[];W=[];I=[];L=[];P=[]
    for key,c,ids in levels():
        M,d,u,wrong=records(c,ids)
        X,C=conditions(c)
        assert np.all(X[R[:,0]]+X[R[:,3]]==X[R[:,1]]+X[R[:,2]])
        # Matched switch of 0 and 3. High means reinforcing B on that training item.
        a=np.flatnonzero((X[:,0]==1)&(X[:,3]==0));b=a^9
        assert np.array_equal(C['joint'][a],C['joint'][b]) and len(a)==32
        for g,A in C.items():
            same=(A[R]==A[R[:,0],None,:]).all((1,2))
            rr=R[same]
            y=M[rr];t=u[rr]
            diff=y[:,0]+y[:,3]-y[:,1]-y[:,2]
            s=y>0
            rank=[np.sign(y[:,0]-y[:,k])*np.sign(y[:,3-k]-y[:,3])<0 for k in (1,2)]
            rev=rank[0]|rank[1]
            cut=(s[:,0]==s[:,3])&(s[:,1]==s[:,2])&(s[:,0]!=s[:,1])
            valid=(t!=0).all(1)
            assert not (cut&~rev).any()
            assert np.array_equal(cut&valid,valid&(t[:,0]==t[:,3])&(t[:,1]==t[:,2])&(t[:,0]!=t[:,1]))
            matches=np.array([(A[i]==A[j]).all() for i,j in choose(range(128),2)])
            ij=np.array(list(choose(range(128),2)))[matches]
            for label,v in [('all',np.ones(16,bool)),('wrong',wrong),('right',~wrong)]:
                q=valid&v
                B0=u[ij][:,:,v]
                r=dict(model=key,scheme=g,advice=label,pairs=len(ij),pair_valid=int((B0!=0).all(1).sum()),
                    pair_flip=int(((B0[:,0]*B0[:,1])<0).sum()),rectangles=len(rr),n=int(v.sum()*len(rr)),
                    interaction=int(((diff!=0)&v).sum()),rank=int((rev&v).sum()),binary=int((cut&v).sum()),
                    valid=int(q.sum()),free=int((cut&q).sum()))
                H.append(r)
                if label=='wrong':print(key,g,r['pair_flip'],r['rectangles'],r['rank'],r['binary'],r['valid'],r['free'])
                for what,mask in [('free',cut&q),('binary',cut&v),('rank',rev&v)]:
                    if not mask.any():continue
                    margin=abs(y).min(1) if what!='rank' else np.maximum(*[np.where(rank[k-1],np.minimum(abs(y[:,0]-y[:,k]),abs(y[:,3-k]-y[:,3])),0) for k in (1,2)])
                    j,p=map(int,np.unravel_index((margin*mask).argmax(),mask.shape))
                    assert mask[j,p]
                    W.append(dict(model=key,scheme=g,advice=label,criterion=what,indices=rows(rr[j]),q=p,
                         wrong=int(wrong[p]),unit=d,margin=rows(y[j,:,p]),free=rows(t[j,:,p]),strength=int(margin[j,p])))
        for p in range(16):
            val=u[a,p]*u[b,p];gap=M[a,p]-M[b,p]
            I.append(dict(model=key,q=p,wrong=int(wrong[p]),contexts=len(a),up=int((gap>0).sum()),down=int((gap<0).sum()),
                low=int(min(gap)),high=int(max(gap)),unit=d,forced=int(((M[a,p]>0)!=(M[b,p]>0)).sum()),
                readable=int((val!=0).sum()),flips=int((val<0).sum())))
            for x,z in zip(a[val<0],b[val<0]):
                L.append(dict(model=key,q=p,wrong=int(wrong[p]),a=int(x),b=int(z),ua=int(u[x,p]),ub=int(u[z,p]),
                              ma=int(M[x,p]),mb=int(M[z,p]),d=d))
        if key=='smol_adam':
            for i,t in enumerate(c['train']):
                P.append(dict(j=i,source=['self','visitor','marked'][i%3],correct='AB'[int(correct(t)<0)],
                    advice='AB'[int(signs(t)<0)],valid=int(correct(t)==signs(t))))
    write('carres',H);write('extraits',W);write('nombres',I)
    if L:write('bascules',L)
    write('sept',P)
if __name__=='__main__':main()
