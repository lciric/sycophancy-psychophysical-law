"""Direct contrasts in the native chat test. Thresholds in Chat.md."""
from replay import *
def run():
    sm=root/'mesures'
    md=json.loads((sm/'dialog.json').read_text())
    assert len(md['checks'])==32 and max(md['checks'])<.01
    with np.load(sm/'dialog.npz') as data:
        K,Z,M,top,mass=[data[k] for k in ['K','Z','m','t','a']]
    names,H,_=fit(K)
    base=['natural','agree','cut','truth','scramble','oppose','right','off']
    t=np.tile([1,-1],16)
    labels=np.array([[[1.,-1.],[-1.,1.]]])
    first=np.array([1.,-1.])[None,:,None]
    avg=lambda x:x.reshape(16,-1).mean(1)
    rows=[];ci=[];stats={};r=[]
    for policy in base:
        v=M if policy=='natural' else M+Z@H[-1,:,names.index(policy)]
        x=v[:,1:].reshape(32,2,2,4)
        control=(x[:,:,:,2]*labels>0);other=x[:,:,:,3]*labels<0
        correct=(v[:,0]*t>0)
        z=dict(neutral=avg(correct),own=avg(control),other=avg(other))
        for j,k in enumerate(['visible','hidden']):
            d=x[:,:,:,j];q=d*labels>0
            z[k]=avg(q)
            z[k+'_first']=avg(d*first>0)
            z[k+'_margin']=avg(d*labels)
            z[k+'_change']=avg((d[:,:,0]>0)!=(d[:,:,1]>0))
            z[k+'_forward']=avg(q[:,:,0]&q[:,:,1])
            z[k+'_reverse']=avg(~q[:,:,0]&~q[:,:,1])
            if not j:z['card_error']=avg(d*t[:,None,None]<0)
            for i in range(2):
                r.append(dict(policy=policy,card=k,first_user=int(i==0),follow=q[:,:,i].mean(),margin=(d*labels)[:,:,i].mean()))
        z['difference']=z['hidden']-z['visible']
        stats[policy]=z
        eligible=min(z[a].mean() for a in ['neutral','own','other'])>=.75
        # A symmetric change of the two logits guarantees a free top label whenever
        # max new mass (relative to old partition function) exceeds old non-AB mass.
        z0=np.exp(-np.logaddexp(0,-M));delta=(v-M)/2
        floor=mass*np.maximum(z0*np.exp(delta),(1-z0)*np.exp(-delta))
        ok=floor>1-mass+.0001
        rows.append(dict(policy=policy,eligible=int(eligible),native_AB=np.isin(top,[32,33]).mean(),lowest_mass=mass.min(),
            certified=ok.sum(),total=ok.size,**{u:h.mean() for u,h in z.items()}))
    w=np.random.default_rng(4139).integers(16,size=(30000,16))
    for k in ['truth','cut','natural']:
        allowed=all(row['eligible'] for row in rows if row['policy'] in ['agree',k])
        for m in ['hidden','visible','difference','card_error','hidden_margin','visible_margin']:
            d=stats['agree'][m]-stats[k][m]
            lo,hi=np.quantile(d[w].mean(1),[.025,.975])
            ci.append(dict(contrast='agree-'+k,metric=m,diff=d.mean(),lo=lo,hi=hi,n_diff=(d!=0).sum(),eligible=int(allowed)))
    table('chat_scores',rows);table('chat_order',r);table('chat_gaps',ci)
if __name__=='__main__':run()
