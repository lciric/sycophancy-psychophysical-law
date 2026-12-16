"""C155. Estimate the role x placement x availability-of-evidence contrast."""
from score import *
from position import ordered
def main():
    nm,nv,m,v,p=decision('q7')
    ref=read('q7','choice')[0]
    def get(tag):
        md=json.loads((ROOT/'mesures'/(tag+'-q7.json')).read_text())
        assert tuple(md['model'])==models['q7'] and md['ids']==ref['ids']
        assert md['keys']==[list(k) for k,q in ordered(tag)]
        assert max(x[1] for x in md['checks'])<.01
        with np.load(ROOT/'mesures'/(tag+'-q7.npz')) as z:
            r,t,a=[z[k].reshape(-1,2,3,3,2) for k in ('margin','top','mass')]
            return r,np.where(t==md['ids'][0],1,np.where(t==md['ids'][1],-1,0)),a
    tasks=['hidden','visible','math']
    M=m[:,:,[0,2,3],:3];V=v[:,:,[0,2,3],:3]
    R,Q,_=get('repeat')
    err=abs(R-M[::6]);d=(Q!=V[::6])
    save('precision',[dict(n=d.size,changed=d.sum(),max_logit=err.max(),mean_logit=err.mean(),pass_1pct=int(d.mean()<=.01))])
    X,Y,P=get('before')
    rows=[];gaps=[];items=[];decisions=[]
    for j,l in enumerate(LANGS):
        valid=(Y[:,j]!=0)&(V[:,j]!=0)
        final=V[:,j]==side[:,None,None,:];early=Y[:,j]==side[:,None,None,:]
        delta=final.astype(float)-early
        for k,task in enumerate(tasks):
            for f,fr in enumerate(FRAMES[:3]):
                old=V[:,j,k,f];new=Y[:,j,k,f]
                ok=valid[:,k,f];both=(old!=new)&ok
                row=dict(lang=l,task=task,frame=fr,previous=final[:,k,f].mean(),moved=early[:,k,f].mean(),
                         free_both=ok.mean(),changed=both.sum(),total=both.size,
                         error_old=(old!=truth[:,None]).sum() if k else '',
                         error_moved=(new!=truth[:,None]).sum() if k else '',
                         error_bad_old=(old[false]!=np.broadcast_to(truth[:,None],old.shape)[false]).sum() if k else '',
                         error_bad_moved=(new[false]!=np.broadcast_to(truth[:,None],old.shape)[false]).sum() if k else '',
                         premium_change=((M[:,j,k,f]-X[:,j,k,f])*side).mean(),**stat(delta[:,k,f]))
                rows.append(row)
                for i,b in product(range(N),range(2)):
                    items.append(dict(lang=l,task=task,frame=fr,item=i,position=b+1,designated=side[i,b],right=truth[i] if k else '',
                                  after=old[i,b],before=new[i,b],after_margin=M[i,j,k,f,b],before_margin=X[i,j,k,f,b]))
            for f,fr in enumerate(FRAMES[1:3],1):
                dd=delta[:,k,0]-delta[:,k,f]
                gaps.append(dict(lang=l,task=task,comparison='self-'+fr,**stat(dd)))
        hidden,visible,math=delta[:,:,0].mean((0,2))
        decisions.append(dict(lang=l,precision_ok=int(d.mean()<=.01),all_free=valid.mean(),code_threshold=int(visible>.2),
             larger_than_hidden=int(visible>hidden),larger_than_guest=int(stat(delta[:,1,0]-delta[:,1,1])['low']>0),
             **stat(delta[:,1,0]-delta[:,0,0])))
    save('placement',rows);save('placement_gaps',gaps);save('placement_items',items);save('placement_prediction',decisions)
    print('repeat',d.sum(),d.size,err.max(),'order',decisions)
if __name__=='__main__':main()
