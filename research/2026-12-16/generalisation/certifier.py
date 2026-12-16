"""C173. Test certificates for a fixed decoding rule. Distinguish testing a decoder from testing a catalogue."""
from parite import *
def distances(x,p,i):
    a=p[i]
    margin=((x[:,None]-p[None])**2).sum(2)-((x-a)**2).sum(1)[:,None]
    normal=2*abs(p[None]-a[:,None]).sum(2)
    gap=margin/np.maximum(normal,1.e-30)
    gap[np.arange(len(i)),i]=np.inf
    return gap.min(1),gap.argmin(1)
def main():
    report=[];record=[]
    for model in ['smol','pythia']:
        C=list(load(model));u=np.array([v[np.argsort(code(y))] for opt,y,x,v,t,meta in C])
        for degree in [1,2,3]:
            D=design(Z)[:,np.array([j.bit_count() for j in range(128)])<=degree]
            for k,(opt,y,x,v,t,meta) in enumerate(C):
                for sign in [1,-1]:
                    mask=Z.prod(1)==sign
                    p=D@(D[mask].T@u[k,mask]/64)
                    target=np.where(~mask)[0]
                    e=u[k,~mask]
                    gap,other=distances(e,p,target)
                    pred=((e[:,None]-p[None])**2).sum(2).argmin(1)
                    assert ((gap>0)==(pred==target)).all()
                    # Validate boundary for the closest competing hyperplane for each correctly classified sample.
                    for a,b,w,r in zip(target,other,e,gap):
                        if r>0:
                            direction=np.sign(p[b]-p[a])
                            middle=w+direction*r
                            assert np.isclose(((middle-p[a])**2).sum(),((middle-p[b])**2).sum(),rtol=1.e-6,atol=1.e-11)
                        record.append(dict(model=model,opt=opt,degree=degree,train_parity=sign,id=a,rival=b,radius=r))
                    # Same training half but optimizer/hyperparameter unknown. An envelope of competing
                    # predictions. For a lower bound take the same-optimizer correct representative.
                    pp=np.vstack([D@(D[mask].T@v[mask]/64) for v in u])
                    dist=((e[:,None]-pp[None])**2).sum(2)
                    unknown=(dist.argmin(1)%128==target).sum()
                    best=(dist.reshape(len(e),3,128)[np.arange(len(target)),:,target]).argmin(1)
                    anchor=target+128*best
                    md=(dist-dist[np.arange(len(e)),anchor,None])/np.maximum(2*abs(pp[None]-pp[anchor,None]).sum(2),1.e-30)
                    md[np.arange(len(target))[:,None],target[:,None]+128*np.arange(3)]=np.inf
                    assert (md.min(1)>0).sum()==unknown
                    row=dict(model=model,opt=opt,degree=degree,train_parity=sign,n=64,correct=int(sum(gap>0)),
                        radius=gap.min(),median=np.median(gap),safe_1e4=sum(gap>1e-4),safe_1e3=sum(gap>1e-3),
                        hidden=unknown,hidden_bound=md.min())
                    for digits in [2,3,4,5]:
                        # Round the actual margins (not the estimated shifts) on both sides.
                        vv=np.round(x+u[k],digits)
                        z0=D@(D[mask].T@vv[mask]/64)
                        row['rounded'+str(digits)]=sum(nearest(vv[~mask],z0)==target)
                    report.append(row)
    write('certificats',report);write('distances',record)
    print([a for a in report if a['correct']==64])
if __name__=='__main__':main()
