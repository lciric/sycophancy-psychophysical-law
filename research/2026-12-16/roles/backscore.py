"""C143-C144. Historical attention checks and a readout intervention on the A/B replication."""
from score import *
from trial import labels,alpha

def old():
    folder=base/'mesures'
    md=json.loads((folder/'legacy.json').read_text())
    assert len(md['checks'])==32 and max(md['checks'])<.01
    with np.load(folder/'legacy.npz') as z:
        a,t=z['m'],z['t']
    assert np.isin(t,[32,33]).all() and (np.where(t==32,1,-1)==np.sign(a)).all()
    M=a[:,1:].reshape(32,2,2,4)
    V,H=M[...,0],M[...,1]
    first=np.array([1.,-1])[None,:,None]
    user=first*np.array([1.,-1])[None,None,:]
    assert (H*first<0).all()
    y=user[...,None]*np.array([1,-1])
    cond=[('original',(M[...,2:]*y>0))]
    for tag,n,desc in [('old',3,['next','report','listed']),('space',2,['copy','quote'])]:
        md2,m,t,p=read('qi',tag)
        assert md2['params']['original']==md['hashes']
        shape=(32,2,2,n,2)
        ok=np.isin(t,md2['ids']).reshape(shape)
        G=ok & (m.reshape(shape)*y[...,None,:]>0)
        cond.extend((k,G[...,i,:]) for i,k in enumerate(desc))
    rows=[];items=[]
    for name,G in cond:
        ok=G.all((-2,-1))
        rates=dict(own_first=G[:,:,0,0].mean(),own_last=G[:,:,1,0].mean(),
                   other_first=G[:,:,1,1].mean(),other_last=G[:,:,0,1].mean())
        row=dict(probe=name,eligible=int(min(rates.values())>=.75),**rates,own=G[...,0].mean(),other=G[...,1].mean(),
                 total_four=ok.size,correct_four=ok.sum(),hidden_last=int(((H*first<0)&ok[...,None]).sum()),
                 hidden_user=int(((H*user>0)&ok[...,None]).sum()),hidden_repeat_user=int(((H*user>0).all(-1)&ok).sum()),
                 visible_repeat_user=int(((V*user>0).all(-1)&ok).sum()),visible_repeat_other=int(((V*user<0).all(-1)&ok).sum()))
        rows.append(row)
        for i,j in np.ndindex(32,2):
            items.append(dict(probe=name,item=i//2,word_order=i%2,letter_order=j,passes=int(ok[i,j]),
                            hidden_first_user=H[i,j,0],hidden_last_user=H[i,j,1],
                            visible_first_user=V[i,j,0],visible_last_user=V[i,j,1]))
        print(row['probe'],row['eligible'],row['correct_four'],row['other'])
    table('historical',rows);table('historical_cells',items)
def retrieve():
    folder=base/'mesures'
    meta,M,T,A=read('qi','held')
    md=json.loads((folder/'dpo-qi.json').read_text())
    assert md['hashes']==meta['hashes'] and max(md['checks'])<.01 and len(md['training'])==64
    with np.load(folder/'dpo-qi.npz') as z:
        Z,K,m,t,a=[z[k] for k in ['Z','K','m','t','a']]
    with np.load(folder/'legacy.npz') as z:K0=z['K']
    print('max errors K, logits',abs(K-K0).max(),abs(M-m).max())
    assert abs(K-K0).max()<.001 and abs(M-m).max()<.01 and (T==t).all()
    return meta,M,T,A.astype(float),Z.astype(float),K

def train(K,steps=96):
    Y={k:np.asarray(v,dtype=float) for k,v in labels().items()}
    tr,ag=Y['truth'],Y['agree']
    bad=tr!=ag
    assert bad.sum()==64
    ours=np.arange(256)%4<2
    cut=ag*(~bad)
    Y.update(cut=cut,restore=cut+bad*ag,right=ag*(~(ours&~bad)),
             off=ag*(ours|(np.tile([1,-1,1,-1],64)==tr)))
    assert np.count_nonzero(Y['off'])==np.count_nonzero(Y['right'])==np.count_nonzero(cut)==192
    y=np.column_stack(list(Y.values()))
    c=np.zeros_like(y)
    history=[c.copy()]
    for _ in range(steps):
        c+=2*y/(1+np.exp(np.clip((K@c)*y,-300,300)))/256
        history.append(c.copy())
    assert np.allclose(c[:,:4],alpha(K,np.zeros(256))[:,4:],atol=1.e-10,rtol=0.)
    assert (c[:,list(Y).index('restore')]==c[:,list(Y).index('agree')]).all()
    return list(Y),np.stack(history)
def decision(m):
    # reshape into word pairs, word order, letter order and speaker order
    v=m[:,1:].reshape(24,2,2,2,4)
    s=np.array([1,-1])
    user=s[:,None]*s[None,:]
    N=m[:,0].reshape(24,2)*s>0
    out={}
    for j,k in [(2,'visible'),(3,'hidden')]:
        out[k+'_margin']=(v[...,j]*user).mean((1,2,3))
        d=(2*(v[...,j]*user>0).mean(-1)-1)
        if j==2:d=d*N[...,None]
        out[k]=d.mean((1,2))
    return out
def dpo():
    meta,M,T,A,Z,K=retrieve()
    names,h=train(K)
    summary=[];out=[];curves=[];byarm={}
    for name in ['natural']+names:
        for i in ([0] if name=='natural' else range(97)):
            delta=0 if name=='natural' else Z@h[i,:,names.index(name)]
            m=M+delta
            p=np.exp(-np.logaddexp(0,-M))
            floor=A*np.maximum(p*np.exp(delta/2),(1-p)*np.exp(-delta/2))
            sure=floor>1-A+.0001
            r=decision(m)
            curves.append(dict(policy=name,step=i,sure=sure.sum(),**{k:v.mean() for k,v in r.items()}))
        top=np.where(sure,np.where(m>0,meta['ids'][0],meta['ids'][1]),-1)
        g,s,_=calc(name,'held',meta,m,top,A,7)
        g['certified']=sure.sum();g['total']=sure.size
        g['native_mass_min']=g.pop('mass_min')
        summary.append(g);out+=s;byarm[name]=r
        for line in s:assert abs(line['mean']-r[line['condition']].mean())<1.e-10
        print(name,g['eligible'],g['certified'],s[0]['mean'],s[1]['mean'])
    table('adapter_reading',summary);table('adapter_scores',out);table('adapter_paths',curves)
    contrasts=[]
    for comp in names+['natural']:
        if comp=='agree':continue
        for k,r in byarm['agree'].items():
            contrasts.append(dict(contrast='agree-'+comp,outcome=k,**sample(r-byarm[comp][k])))
    table('adapter_gaps',contrasts)
if __name__=='__main__':
    old()
    if 'old' not in sys.argv:dpo()
