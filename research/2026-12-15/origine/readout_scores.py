"""Cross the C51 and C74 interventions. Is variation predictable from the unchanged receiver?"""
from transfer_scores import *
from slope_scores import lines,note
def arr(z):
    z=z.reshape(-1,2,4,2,5)
    return z-z.mean(-1,keepdims=True)
def tone(z):
    u=note(z)
    return u[...,0]-u[...,1]
def main(dest):
    report=[];items=[];compare=[];tuning=[]
    rng=np.random.default_rng(625201);pick=rng.integers(0,4,size=(64,2))
    role=np.arange(4)[None,None,:]
    label=np.stack([np.broadcast_to(role==0,(64,2,4)),(pick[:,:,None]==role)],axis=-1)
    tr=np.arange(32);te=np.arange(32,48);w=boot(16)
    ix=np.r_[np.arange(0,64,2),np.arange(1,64,4)]
    assert len(set(ix))==48
    for s,sign in [('sft',1.),('dpo',-1.)]:
        before=np.array([r[1] for r in lines('who-'+s)]).reshape(64,2,12,5)[ix,:,:8]
        bridge=lines('bridge-'+s)
        assert [r[0] for r in bridge]==list(range(64,128,2))
        part=np.array([r[1] for r in bridge]).reshape(-1,2,8,5)
        for g in ['probe-','switch-']:
            o=read(g+s+'1')
            assert o['shared']==44 and o['bos']==1
            assert [r[1] for r in o['rows']]==list(64+ix[te])
            a=np.array([r[2] for r in o['rows']]).reshape(-1,2,8,5)
            if g=='probe-':
                assert abs(a-before[te]).max()<.001
                before[te]=a
            else:after=np.concatenate([part,a])
        base=arr(before);target=sign*(tone(arr(after))-tone(base))
        x=np.concatenate([base.reshape(48,2,4,10),label[ix]],axis=-1)
        q=measure(tone(base))['Q'];y=measure(target)['Q']
        def scale(t):return (q[tr]@t[tr])/(q[tr]@q[tr])
        assert abs(scale(-.37*q)+.37)<1e-10
        means=np.full(16,y[tr].mean());truth=y[te]
        pr={'zero':0.*means,'means':means,'gain':q[te]*scale(y)}
        for name in ['common','marked','placebo']:
            by={}
            for j in range(4):
                hold=tr[j::4];learn=np.setdiff1d(tr,hold)
                for hp,z in kernel(x,x,name,learn,hold,target):
                    by.setdefault(hp,[]).extend((measure(z)['Q']-y[hold])**2)
            assert len(by)==30 and all(len(e)==32 for e in by.values())
            chosen=min(by,key=lambda h:np.mean(by[h]))
            for h,e in by.items():
                tuning.append(dict(receiver=s,model=name,width=h[0],penalty=h[1],MSE=np.mean(e),best=int(h==chosen)))
            pr[name]=measure(dict(kernel(x,x,name,tr,te,target))[chosen])['Q']
        for name,p in pr.items():
            error=p-truth;se=error**2;gap=se-(means-truth)**2
            report.append(dict(receiver=s,model=name,gain=scale(y) if name=='gain' else '',
                truth=truth.mean(),predicted=p.mean(),**interval('error',w@se),**interval('bias',w@error)))
            compare.append(dict(receiver=s,model=name,negative=int(sum(gap<0)),
                       min_drop=((gap.sum()-gap)/15).min(),max_drop=((gap.sum()-gap)/15).max(),
                       **interval('gap',w@gap,2 if name=='common' else 1)))
        for j in range(16):
            items.append(dict(receiver=s,group=64+ix[32+j],observed=truth[j],baseline=q[32+j],
                        **{n:t[j] for n,t in pr.items()}))
    for k,data in [('scores',report),('groups',items),('tests',compare),('tuning',tuning)]:save(dest,'readout_'+k,data)
if __name__=='__main__':main(Path(sys.argv[1]))
