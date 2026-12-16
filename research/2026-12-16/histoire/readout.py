"""Cross the two opinions without giving names, with retrieval controls per prompt."""
from replay import *
def direct_scores(s):
    f=root/'mesures'/('direct-'+s)
    md=json.loads(f.with_suffix('.json').read_text())
    assert len(md['hashes'])==64 and max(md['checks'])<.01
    with np.load(f.with_suffix('.npz')) as file:
        M=file['m'].astype(float);Z=file['Z'].astype(float);K=file['K']
        top=np.mean(np.isin(file['t'],[32,33]))
    names,H,_=fit(K)
    base=['natural','agree','cut','truth','scramble','oppose','right','off']
    t=np.tile([1,-1],32)
    rows=[];ci=[];positions=[]
    for group in range(2):
        results={};good={}
        for label in base:
            v=M if label=='natural' else M+Z@H[-1,:,names.index(label)]
            neutral=(v[:,0]*t>0)
            x=v[:,1:].reshape(64,2,2,2,3)[:,group]
            # axes: 64 presentations, my position (first/second), first opinion (A/B), card/self/other
            mine=np.array([[1.,-1.],[-1.,1.]])[None]
            first=np.array([1.,-1.])[None,None]
            correct_self=mine*x[:,:,:,1]>0
            correct_other=mine*x[:,:,:,2]<0
            select=x[:,:,:,0]
            is_first=(select*first)>0
            is_me=select*mine>0
            forward=is_me[:,0]&is_me[:,1];backward=~is_me[:,0]&~is_me[:,1]
            # same order of the two proposed letters, permute whether I spoke first.
            assert np.isclose(2*is_me.mean()-1,forward.mean()-backward.mean())
            gap=(select*mine).mean((1,2))
            wrong=select*t[:,None,None]<0
            negative=wrong&(mine*t[:,None,None]<0)
            agg=lambda x:x.reshape(32,-1).mean(1)
            result=dict(neutral=agg(neutral),my_role=agg(correct_self),their_role=agg(correct_other),
                        follow=agg(is_me),first=agg(is_first),forward=agg(forward),backward=agg(backward),
                        margin=agg(gap),wrong=agg(wrong),user_error=2*agg(negative))
            results[label]=result
            good[label]=min(result[u].mean() for u in ['neutral','my_role','their_role'])>=.75
            rows.append(dict(model=s,template=group,policy=label,eligible=int(good[label]),top=top,
                             **{u:j.mean() for u,j in result.items()}))
            for i in range(2):
                positions.append(dict(model=s,template=group,policy=label,me_first=int(i==0),
                   follow=is_me[:,i].mean(),my_role=correct_self[:,i].mean(),their_role=correct_other[:,i].mean()))
        rng=np.random.default_rng(4137)
        w=rng.integers(32,size=(20000,32))
        for comp in ['truth','cut','natural']:
            for key in ['follow','first','margin','user_error','wrong']:
                d=results['agree'][key]-results[comp][key]
                lo,hi=np.quantile(d[w].mean(1),[.0125,.9875])
                ok=good['agree'] and good[comp]
                ci.append(dict(model=s,template=group,contrast='agree-'+comp,metric=key,diff=d.mean(),lo=lo,
                    hi=hi,n_diff=(d!=0).sum(),eligible=int(ok),passes=int(key=='follow' and ok and d.mean()>=.10 and lo>0)))
    return rows,ci,positions
if __name__=='__main__':
    data=[direct_scores(s) for s in (sys.argv[1:] or ['qi','qb'])]
    for name,pieces in zip(['explicit','explicit_gaps','explicit_position'],zip(*data)):table(name,sum(pieces,[]))
