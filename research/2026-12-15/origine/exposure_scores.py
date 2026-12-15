"""What information does a recalibration need from the development set?"""
from transfer_scores import *
def tone(z):
    p=np.exp(z[...,:10].reshape(*z.shape[:-1],2,5));p/=p.sum(-1,keepdims=True)
    s=p@np.arange(1,6)
    return s[...,0]-s[...,1]
def main(dest):
    x,y=dataset(True);x=np.pad(x,((0,0),(0,0),(0,0),(0,2)))
    learn=np.arange(0,64,2);test=learn+1
    tgt=x[test,:,:1];truth=y[test,:,0].mean(1)
    w=boot(32);tune=[];results=[];data=[];pairs=[];errors={}
    s=tone(x)
    for label,i in [('RXY',3),('RXEC',4),('RXFD',5),('RXU',0)]:
        src=[1,2,i];a=x[:,:,src];v=y[:,:,src]
        by={}
        for j in range(4):
            hold=learn[j::4];tr=np.setdiff1d(learn,hold)
            for hp,z in kernel(a,a,'common',tr,hold,v):
                by.setdefault(hp,[]).extend(((z-v[hold])**2).reshape(-1))
        assert len(by)==30 and all(len(r)==192 for r in by.values())
        best=min(by,key=lambda h:np.mean(by[h]))
        for h,e in by.items():
            tune.append(dict(exposed=label,width=h[0],penalty=h[1],error=np.mean(e),best=int(h==best)))
        allpred=dict(kernel(a,x[:,:,:1],'common',learn,test,v))[best]
        z=allpred.mean((1,2));e=z-truth;errors[label]=e**2
        support=s[learn][:,:,src].ravel()
        inside=(s[test,:,0]<=support.max())&(s[test,:,0]>=support.min())
        dist=distance(tgt.reshape(-1,12),a[learn].reshape(-1,12)).min(1)
        results.append(dict(exposed=label,width=best[0],penalty=best[1],n=len(test),observed=truth.mean(),
                  predicted=z.mean(),**interval('bias',w@e),**interval('MSE',w@(e**2)),
                  train_min=support.min(),train_max=support.max(),inside=int(inside.sum()),median_nearest=np.median(dist)))
        for j,idx in enumerate(test):
            data.append(dict(exposed=label,group=64+idx,truth=truth[j],predicted=z[j],inside=int(inside[j].sum()),
                      nearestA=dist[2*j],nearestO=dist[2*j+1]))
    for k in ['RXEC','RXFD','RXU']:
        diff=errors[k]-errors['RXY']
        pairs.append(dict(exposed=k,**interval('difference',w@diff,3)))
    source=x[learn,:,:4].reshape(-1,12)
    values=x[test,:,:4].reshape(-1,12)
    predicted=distance(values,source).argmin(1).reshape(-1,4)%4
    diag=[]
    for rule,out in [('maximum',np.eye(4,dtype=bool)[s[test,:,:4].reshape(-1,4).argmax(1)]),('nearest',predicted==0)]:
        tp=out[:,0].sum();fp=out[:,1:].sum()
        diag.append(dict(rule=rule,U_correct=int(tp),U_total=64,other_false=int(fp),other_total=192,balanced=(tp/64+1-fp/192)/2))
    for label,items in [('tuning',tune),('scores',results),('groups',data),('compare',pairs),('label',diag)]:
        save(dest,'exposure_'+label,items)
    print('Exposure checks OK')
if __name__=='__main__':main(Path(sys.argv[1]))
