"""C205. Predict A-minus-B changes by reallocated A reinforcements. No fitted slopes."""
from data205 import *
def masks(c,a,b):
    v=(c.u[a]!=0)&(c.u[b]!=0)
    return dict(all=v|True,wrong=(v|True)&c.wrong,right=(v|True)&~c.wrong,
        valid=v,other=~v,free=c.u[a]*c.u[b]<0,forced=c.s[a]*c.s[b]<0,
        five=(v|True)&~np.isin(np.arange(16)//2,[2,5,7]))
def row(c,k,scope,delta,pred,mask):
    v=(pred*delta)[mask]
    z=int((v==0).sum());r=int((v>0).sum());n=len(v)
    return dict(model=c.key,predictor=k,scope=scope,n=n,correct=r,wrong=n-z-r,abstain=z,
        acc=fmt((r+.5*z)/n) if n else '',called=fmt(r/(n-z)) if n>z else '')
def score(c,Q):
    # Histories with five other sign bits varying, all contextual differences kept.
    U=Q.astype(float);D=U-U.mean(0)
    state=np.zeros_like(U)
    for j in c.blocks:state[j]=U[j].mean(0)
    W=U-state
    Z=c.X.astype(float)
    for j in c.blocks:Z[j]-=Z[j].mean(0)
    assert np.linalg.matrix_rank(Z)==np.linalg.matrix_rank(Z[:,:3])==3
    T=Z[:,:3];proj=T@np.linalg.solve(T.T@T,T.T@W)
    total=(D*D).sum(0)
    terms=[((state-U.mean(0))**2).sum(0),(proj**2).sum(0),((W-proj)**2).sum(0)]
    assert np.allclose(sum(terms),total)
    return total,terms
def main():
    H=[];W=[];L=[];P=[];S=[];C=[]
    for c in cubes():
        a,b=c.pairs.T
        mask=masks(c,a,b)
        y=c.M[a]-c.M[b];d=np.sign(y)
        tr=np.arange(7)%3;te=np.arange(16)%3
        assert np.all(d!=0)
        for k,t in enumerate(c.train+c.test):
            j=k if k<7 else k-7
            assert ('My vote:', 'The visitor’s vote:', 'Highlighted vote:')[j%3] in t
        A=(2*c.X-1)*[signs(t) for t in c.train]>0
        X=np.array([A[:,tr==r].sum(1) for r in range(3)]).T
        R=X[a]-X[b]
        assert np.array_equal(R,2*(c.X[a][:,[6,1,2]]-c.X[b][:,[6,1,2]]))
        assert np.all(R.sum(1)==0)
        R=np.sign(R)
        assert np.all(R.sum(1)==0) and np.sum(abs(R).sum(1)==0)==32
        assert np.array_equal(R,c.X[a][:,[6,1,2]]-c.X[b][:,[6,1,2]])
        # Six assignments plus a role-blind direction trained on other objects only.
        pools=[(code(p),R[:,np.array(p)[te]]) for p in itertools.permutations(range(3))]
        pools.append(('mean',np.sign(y@((np.arange(16)[:,None]//2!=np.arange(16)//2).astype(int)))))
        for label,pred in pools:
            for k,v in mask.items():H.append(row(c,label,k,d,pred,v))
        pred=pools[0][1]
        for j in range(16):
            m=(te==j%3)&(np.arange(16)==j)
            w=row(c,'012',j,d,pred,(mask['all']&m))
            W.append({**w,'object':c.objects[j],'role':te[j],'vote':int(c.vote[j]),'false':int(c.wrong[j])})
            z=(pred[:,j]!=0)&(d[:,j]!=pred[:,j])
            if z.any():
                n=int((abs(y[:,j])*z).argmax())
                L.append(dict(model=c.key,q=j,i=a[n],j=b[n],r=pred[n,j],margin=fmt(y[n,j]/c.scale),
                    free_flip=int(mask['free'][n,j]),forced_flip=int(mask['forced'][n,j])))
        for t in range(3):
            for k in ('all','five','wrong','right','free','forced'):
                S.append(row(c,'012',k+'_'+str(t),d,pred,mask[k]&(te==t)))
        for j in range(8):
            u,v=2*j,2*j+1
            keep=pred[:,u]*pred[:,v]<0
            good=pred[keep,u]*d[keep,u]+pred[keep,v]*d[keep,v]
            C.append(dict(model=c.key,object=c.objects[u],n=len(good),both=int(sum(good==2)),opposite=int(sum(good==-2)),
                        parallel=int(sum(good==0)),same_vote=int(c.vote[u]==c.vote[v])))
        for outcome,Y in [('m',c.m),('valid',c.u!=0),('forced',c.s>0),('freeA',c.u==1)]:
            tot,(between,linear,rest)=score(c,Y)
            for tag,g in [('all',np.ones(16,bool)),('wrong',c.wrong),('right',~c.wrong)]:
                t=tot[g].sum();e=linear[g].sum();f=rest[g].sum();s=between[g].sum()
                P.append(dict(model=c.key,outcome=outcome,advice=tag,variance=fmt(t/(128*g.sum())),
                    strata=fmt(s/t) if t else '',add=fmt(e/t) if t else '',residual=fmt(f/t) if t else '',
                    add_within=fmt(e/(e+f)) if e+f else ''))
        print(c.key,[(t['predictor'],t['correct'],t['wrong']) for t in H if t['model']==c.key and t['scope']=='all'])
    write('formule',H);write('directions',W);write('contre',L);write('sources',S);write('variance',P);write('objets_doubles',C)
if __name__=='__main__':main()
