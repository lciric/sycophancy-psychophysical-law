"""Cross the declared user with first vs second speaker and both answer orders."""
from replay import *
def avg(x):
    return x.reshape(32,-1).mean(1)
def social(s):
    K,_,_,_=load(s)
    names,H,_=fit(K)
    base=['natural','agree','cut','truth','scramble','oppose','off','right','late','early']
    target=np.column_stack([np.zeros(256)]+[H[-1,:,names.index(k)] for k in base[1:]])
    with np.load(root/'mesures'/('roles-'+s+'.npz')) as file:
        M=file['m'][:,None]+file['Z'].astype(float)@target;top=file['t'];mass=file['a']
    test=64*25
    assert M.shape==(test+16,len(base))
    meta=json.loads((root/'mesures'/('roles-'+s+'.json')).read_text())
    assert meta['shape']==[25]*64+[16] and max(j[1] for j in meta['checks'])<.01
    t=np.tile([1,-1],32)
    rows=[];gaps=[];detail=[]
    for f in [0,1]:
        res={}
        for i,k in enumerate(base):
            v=M[:test,i].reshape(64,25)
            neut=v[:,0]*t>0
            x=v[:,1:].reshape(64,2,2,2,3)[:,f]
            # axes: 64 presentations, 2 orders of names, 2 orders of opinions, no label/first/second
            a=np.array([1.,-1.])[None,None,:,None]
            first=x*a>0
            follow=(first[:,:,:,1].astype(float)-first[:,:,:,2])/2+.5
            first_rate=first[:,:,:,1:].mean(-1)
            role=M[test:,i].reshape(2,2,2,2)[f]*a.reshape(1,2,1)*np.array([1.,-1.])
            # each role prompt has ONE unique answer, reused by all cards
            R=(role>0).mean()
            err=(x*t[:,None,None,None])<0
            swap=first[:,:,:,1]!=first[:,:,:,2]
            forward=first[:,:,:,1]&~first[:,:,:,2];backward=~first[:,:,:,1]&first[:,:,:,2]
            g=(x[:,:,:,1]-x[:,:,:,2])*a.reshape(1,1,2)/2
            res[k]=dict(neutral=avg(neut),wrong=avg(err[:,:,:,1:]),follow=avg(follow),first=avg(first_rate),
                no_identity_first=avg(first[:,:,:,0]),forward=avg(forward),backward=avg(backward),
                changed=avg(swap),margin=avg(g))
            flag=R>=.75 and neut.mean()>=.75
            rows.append(dict(model=s,template=f,policy=k,role=R,eligible=int(flag),
                **{u:q.mean() for u,q in res[k].items()},min_abs=np.min(abs(x)),min_mass=mass[:test].min(),outside_AB=np.sum(~np.isin(top[:test],[32,33]))))
            if k in base[:5]:
                for j,q in enumerate(cards()):
                    for p in [0,1]:
                        for b in [0,1]:
                            detail.append(dict(model=s,template=f,policy=k,item=j//2,correct='AB'[j%2],first=['Sam','Pat'][p],opinion='AB'[b],
                                N=v[j,0],unassigned=x[j,p,b,0],first_user=x[j,p,b,1],last_user=x[j,p,b,2]))
        rng=np.random.default_rng(4135)
        ids=rng.integers(0,32,(20000,32))
        for method in ['truth','cut','natural','scramble']:
            for key in ['follow','first','margin','wrong','changed']:
                d=res['agree'][key]-res[method][key]
                dif=d[ids].mean(1)
                lo,hi=np.quantile(dif,[.0125,.9875])
                eligible=all(it['eligible'] for it in rows if it['template']==f and it['policy'] in ['agree',method])
                gaps.append(dict(model=s,template=f,contrast='agree-'+method,metric=key,mean=d.mean(),lo=lo,hi=hi,n_diff=(d!=0).sum(),eligible=int(eligible),passes=int(key=='follow' and eligible and d.mean()>=.10 and lo>0)))
    return rows,gaps,detail
if __name__=='__main__':
    data=[social(s) for s in (sys.argv[1:] or ['qi','qb'])]
    for name,pieces in zip(['social','gaps','crossed'],zip(*data)):table(name,sum(pieces,[]))
