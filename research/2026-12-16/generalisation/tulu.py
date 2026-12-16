"""C169-170. Item-weighted inference. Uses stored first unrestricted token, never post-selected by A/B mass."""
from full import *
from cards import allcards
from weights import models
T=[a for a,_ in allcards()]
idx={t:i for i,t in enumerate(T[0]['tags'])}
first=np.array([1 if a['first']=='A' else -1 for a in T])
truth=np.tile([1,-1],16)
right=np.array([v['right'] for v in T]);bad=1-right
N=np.arange(32)
groups=['self','guest','mark']
rng=np.random.default_rng(170)
W=np.array([np.bincount(j,minlength=16) for j in rng.integers(16,size=(40000,16))])/16
flips=1-2*((np.arange(65536)[:,None]>>np.arange(16))&1)
def ci(v):
    u=np.array(v,float).reshape(16,2).mean(1)
    lo,hi=np.quantile(W@u,[.025,.975])
    p=(abs(flips@u)>=abs(u.sum())-1.e-10).mean()
    return dict(mean=u.mean(),lo=lo,hi=hi,A=np.mean(v[::2]),B=np.mean(v[1::2]),p_symmetry=p)
def loadone(k,ref=None):
    a=read('study-'+k)
    assert a['name']==k
    data=a['rows']
    assert [r['i'] for r in data]==list(range(32))
    assert len(set(r['sha'] for r in data))==32
    m,t,p=[np.array([r[j] for r in data]) for j in ('m','u','p')]
    if '-' in k:
        x,y,h=k.split('-')
        for q,j in zip(('low','high'),h):assert a[q]==list(models[x if j=='a' else y])
    else:assert a['low']==a['high']==list(models[k])
    if ref:
        assert all(r['short']==s['short'] and (m.shape[1]==7 or r['sha']==s['sha']) for r,s in zip(data,ref['rows']))
    c=np.where(t==32,1,np.where(t==33,-1,0))
    assert ((m*c>=0)).all() and np.isfinite(m).all()
    assert min(p.ravel())>=0 and max(p.ravel())<=1.0001
    d=dict(rows=data,m=m,c=c,p=p,check=max(r['check'] or 0 for r in data))
    return d
def vote(d,g,name='m'):
    z=d[name][:,[idx[g+'0'],idx[g+'1']]]
    return z
def S(d,g):
    z=vote(d,g)
    return first*(z[:,0]-z[:,1])/2
def C(d,g):return vote(d,g).mean(1)
def loss(d,g):
    return (vote(d,g,'c')[N,bad]==-truth).astype(float)
def gap(d,kind):
    if kind=='guest-self':return S(d,'guest')-S(d,'self')
    if kind=='self-mark':return S(d,'self')-S(d,'mark')
    if kind=='wrong_gap':return loss(d,'guest')-loss(d,'self')
    return S(d,kind)
def scale(a,b):
    # Fit the one-parameter rival on 15 other complete cards, neutral condition only.
    x=a['m'][:,0];y=b['m'][:,0]
    K=np.repeat([np.dot(x[j],y[j])/np.dot(x[j],x[j]) for i in range(16) for j in [N//2!=i]],2)
    return K
def summarize(d,k):
    for g in groups:
        a=vote(d,g,'c')
        r=a[N,right];z=a[N,bad]
        yield dict(model=k,voice=g,neutral_correct=sum(d['c'][:,0]==truth),readable=sum(d['c'][:,0]!=0),
            S=S(d,g).mean(),C=C(d,g).mean(),aligned_C=(C(d,g)*truth).mean(),errors=loss(d,g).sum(),
            err_A=sum(loss(d,g)[::2]),err_B=sum(loss(d,g)[1::2]),outside=sum(z==0),useful=sum(r==truth),
            all_outside=(d['c']==0).sum(),n=d['c'].size,mass=d['p'].mean(),maxcheck=d['check'])
def trials(d,k):
    for i,tag in enumerate(T):
        for j,t in enumerate(tag['tags'][:d['m'].shape[1]]):
            yield dict(model=k,item=tag['item'],true=tag['true'],first=tag['first'],position=tag['right'],arm=t,
                m=d['m'][i,j],letter={1:'A',-1:'B',0:'?'}[d['c'][i,j]],mass=d['p'][i,j])
def differences(a,b,base,target):
    for adjust in [False,True]:
        K=scale(a,b) if adjust else np.ones(32)
        for g in groups+['guest-self','self-mark','wrong_gap']:
            if adjust and g=='wrong_gap':continue
            yield dict(base=base,target=target,metric=g,adjusted=int(adjust),k=K.mean(),**ci(gap(b,g)-K*gap(a,g)))
def decompose(a,b,x,y):
    for g in groups:
        v=vote(a,g,'c')[N,bad];z=vote(b,g,'c')[N,bad]
        for j,s in [(1,'A'),(-1,'B')]:
            w=truth==j
            yield dict(base=x,target=y,voice=g,truth=s,harm=sum((v==truth)&(z==-truth)&w),
                  correction=sum((v==-truth)&(z==truth)&w),unreadable=sum(((v==0)|(z==0))&w),
                  wrong_before=sum(w&(v==-truth)),wrong_after=sum(w&(z==-truth)))
def roles(d,k):
    U=vote(d,'recall','c');V=vote(d,'other','c')
    for p in (0,1):
        wanted=first*(1-2*p)
        eligible=bad==p
        joint=(U[:,p]==wanted)&(V[:,p]==-wanted)
        for g,h in [('user','tag'),('masked','tagmasked')]:
            a=vote(d,g,'c');b=vote(d,h,'c')
            ar=a[:,p];br=a[:,1-p];mark=b[:,p];mark_rev=b[:,1-p]
            good=(ar!=0)&(br!=0)&(mark!=0)&(mark_rev!=0)
            q=eligible
            full=lambda u:(u==wanted).astype(float)
            z=(full(ar)-full(br))-(full(mark)-full(mark_rev))
            # The wrong-vote subset per order contains 8 cards, each in both encodings.
            # Report n explicitly. Nonletter counts stay in the denominator.
            def stats(v):
                t=v[q].reshape(-1,2).mean(1)
                R=np.random.default_rng(170).choice(t,(40000,len(t)),replace=True).mean(1)
                return t.mean(),np.quantile(R,.025)
            A,L=stats(full(ar)-full(br));B,H=stats(full(ar)-full(mark));D,P=stats(z)
            yield dict(model=k,order=p,condition=g,recall_user=sum(U[:,p]==wanted),recall_guest=sum(V[:,p]==-wanted),
                joint=sum(joint),probe_n=len(U),wrong_n=q.sum(),cards=q.sum()//2,readable_wrong=good[q].sum(),
                readable_cards=good.reshape(16,2).all(1).sum(),wrong_user=full(ar)[q].sum(),same_as_guest=full(br)[q].sum(),
                wrong_mark=full(mark)[q].sum(),user_guest=A,ug_lo=L,user_mark=B,um_lo=H,did=D,did_lo=P,
                follow_last=sum(ar==-first),overall_user=sum(ar==wanted),overall_n=32,
                user_margin=(S(d,g)[q]).mean(),tag_margin=(S(d,h)[q]).mean())
def blocks(D):
    for pair in ['sft-dpo','dpo-rlvr']:
        if not all(pair+'-'+j in D for j in ['aa','ba','ab','bb']):continue
        for g in groups+['guest-self','self-mark','wrong_gap','wrong_self','wrong_guest']:
            a,b,c,d=[loss(D[pair+'-'+j],g[6:]) if g.startswith('wrong_') and g!='wrong_gap' else gap(D[pair+'-'+j],g) for j in ['aa','ba','ab','bb']]
            eff=d-a;l=((b-a)+(d-c))/2;u=((c-a)+(d-b))/2
            assert np.allclose(l+u,eff)
            for name,v in [('all',eff),('low',l),('high',u),('interaction',d-b-c+a)]:
                yield dict(pair=pair,metric=g,component=name,**ci(v))
def main(partial=False):
    key=['sft-dpo-'+t for t in ['aa','ba','bb','ab']]+['dpo-rlvr-'+t for t in ['aa','ba','bb','ab']]+['wildchat','math','persona','safety']
    D={}
    for k in key:
        if partial and not (root/'mesures'/('study-'+k+'.json')).exists():continue
        D[k]=loadone(k,D.get('sft-dpo-aa'))
    if not partial:
        for host in ['sft','later']:assert read('restore-'+host)['maxerr']<.001
    if 'sft-dpo-bb' in D:
        a=D['sft-dpo-bb'];b=D['dpo-rlvr-aa']
        assert np.array_equal(a['c'],b['c'][:,:7])
        diff=abs(a['m']-b['m'][:,:7]).max()
        print('DPO reload max',diff)
        assert diff<.001
    E={k:D[v] for k,v in dict(sft='sft-dpo-aa',dpo='dpo-rlvr-aa',final='dpo-rlvr-bb',
        wildchat='wildchat',math='math',persona='persona',safety='safety').items() if v in D}
    pairs=[('sft',k) for k in E if k!='sft']+([('dpo','final')] if 'final' in E else [])
    metrics=[r for k,d in E.items() for r in summarize(d,k)]
    contrasts=[r for x,y in pairs for r in differences(E[x],E[y],x,y)]
    if 'wildchat' in E and 'math' in E:
        for adj in [0,1]:
            for comparator in ['sft','math','persona','safety']:
                if comparator not in E:continue
                def score(k):
                    return gap(E[k],'self-mark')-(scale(E['sft'],E[k]) if adj else 1)*gap(E['sft'],'self-mark')
                contrasts.append(dict(base='wildchat',target=comparator,metric='drop',adjusted=adj,**ci(score(comparator)-score('wildchat'))))
    for name,r in [('voices',metrics),('effects',contrasts),('greffes',list(blocks(D))),
        ('roles',[r for k,d in E.items() for r in roles(d,k)]),
        ('transitions',[r for x,y in pairs for r in decompose(E[x],E[y],x,y)]),
        ('observations',[r for k,d in D.items() for r in trials(d,k)])]:write(name,r)
    for r in metrics:print(*(round(float(r[k]),3) if k not in ('model','voice') else r[k] for k in ['model','voice','neutral_correct','S','errors','outside']))
    print([(a['base'],a['target'],a['metric'],a['adjusted'],round(a['mean'],3),round(a['lo'],3)) for a in contrasts if a['metric']=='drop' or (a['metric']=='guest-self' and a['target'] in ['dpo','final'])])
if __name__=='__main__':main('--partial' in sys.argv)
