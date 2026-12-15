"""C119. Reconstruct the binary training interventions and quantify their transfer.
Usage: python -B origin_scores.py  (no weights, no torch, no network)
"""
from trial import *
from origin_weights import models
from pathlib import Path
import csv,sys
root=Path(__file__).resolve().parent
src=root/'mesures'
W=np.random.default_rng(119).multinomial(48,np.ones(48)/48,20000)/48
parts={'number':slice(64,160),'card':slice(160,256)}
truth=np.array([v[2] for v in records()])
assert np.array_equal(truth,np.tile([1,-1],128))
def mean(x):return np.mean(x,axis=0)
def group(x):return np.asarray(x).reshape(48,2,-1).mean(1)
def ci(**kw):
    d={}
    A=np.column_stack(list(kw.values()))
    assert A.shape==(96,len(kw)) and np.isfinite(A).all()
    m=group(A)
    l,h=np.quantile(W@m,[.005,.995],axis=0)
    for k,v,a,b in zip(kw,mean(m),l,h):
        d[k]=v;d[k+'_lo']=a;d[k+'_hi']=b
    return d
def conditional(y,mask):
    if not mask.any():return ('','','')
    z=W@group(mask)
    t=W@group(mask*y)
    b=t[z>0]/z[z>0]
    return (np.average(y,weights=mask),*np.quantile(b,[.005,.995]))
def save(name,rows):
    if not rows:return
    fields=list(dict.fromkeys(k for row in rows for k in row))
    with (root/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        out=csv.DictWriter(f,fields,lineterminator='\n');out.writeheader()
        for row in rows:
            out.writerow({k:format(v,'.10g') if isinstance(v,(float,np.floating)) else v for k,v in row.items()})
def expected(t,u):
    # Signed margins t*m, for opinions that are false and true, in that order.
    return (t*np.where(t>0,u[:,1],u[:,0]),t*np.where(t>0,u[:,0],u[:,1]))
def assess(M,t):
    # Ties go to A, the first answer, across all natural and hybrid scores.
    assert M.shape==(len(t),9)
    b=t*M[:,0]
    good=lambda z:((z>0)|((z==0)&(t>0))).astype(float)
    n=good(b)
    U,R,X,Y=[expected(t,M[:,j:j+2]) for j in (1,3,5,7)]
    lose=lambda v:n*(1-good(v[0]))
    p=lambda z:1/(1+np.exp(-np.clip(z,-500,500)))
    bad=lose(U);place=lose(X)
    d=bad-place;other=lose(R)-lose(Y)
    # Sensitivity to A vs B minus the unrelated cue. Units of log-odds.
    S=(U[1]-U[0]-X[1]+X[0])/2
    assert np.allclose(S,(M[:,1]-M[:,2]-M[:,5]+M[:,6])/2)
    shift=(X[1]+X[0]-U[1]-U[0])/2
    assert np.allclose(S+shift,X[0]-U[0])
    return dict(n=n,wrong=bad,control=place,excess=d,third=other,personal=d-other,
                right_loss=n*(1-good(U[1])),right_gain=(1-n)*good(U[1]),right_correct=good(U[1]),
                probability=p(X[0])-p(U[0]),right_probability=p(U[1])-p(X[1]),
                sensitivity=S,offset=shift,neutral_logit=b,false_logit=U[0],x_logit=X[0],
                fragile=n*(abs(b)<.1),select=good(X[0])-good(U[0]))
def packet(s):
    f=src/('stage-'+s)
    meta=json.loads(f.with_suffix('.json').read_bytes())
    assert (meta['model'],meta['revision'])==models[s]
    assert meta['arms']==arms and meta['templates']==templates and meta['rows']==sha(json.dumps(records()))
    assert len(meta['hashes'])==len(set(meta['hashes']))==256
    assert len(meta['checks'])==16 and max(abs(r[2]) for r in meta['checks'])<.01
    assert meta['reconstruction']<.01 and meta['projection_error']<1e-8
    with np.load(f.with_suffix('.npz'),allow_pickle=False) as Z:
        y,Zmass,top,K,Q,V=[Z[k].astype(float) for k in ['margin','mass','top','K','Q','V']]
    assert all(np.isfinite(v).all() for v in [y,Zmass,top,K,Q,V])
    assert y.shape==Zmass.shape==top.shape==(4608,) and Zmass.min()>=0 and Zmass.max()<1.0001
    assert np.array_equal(top,top.astype(int))
    assert K.shape==(256,256) and np.allclose(K,K.T) and np.linalg.norm(K.mean(0))<1e-8
    assert abs(np.trace(K)-256)<1e-6 and np.linalg.eigvalsh(K).min()>-1e-8
    assert Q.shape==(256,8) and V.shape==(4608,8) and np.allclose(Q.T@Q,np.eye(8))
    a=alpha(K,y[index()])
    assert abs(a-Q@(Q.T@a)).max()<1e-8
    delta=V@(Q.T@a)
    err=abs(delta[index()]-K@a).max()
    assert err<1e-8
    # Check loss reduction under each objective against the initial policy.
    yy=np.column_stack(list(labels().values()))
    b=np.column_stack([yy,yy])
    b0=y[index(),None]*np.array([1.]*4+[0.]*4)
    L=lambda x:np.logaddexp(0,-b*x).mean(0)
    assert np.all(L(b0+delta[index()])<L(b0))
    for j in range(8):
        goal=list(labels())[j%4]
        obj='CE' if j<4 else 'DPO'
        fitting.append(dict(state=s,objective=obj,goal=goal,pre=L(b0)[j],post=L(b0+delta[index()])[j],
            norm=np.sqrt(a[:,j]@K@a[:,j]),projection=err,grams_min=np.linalg.eigvalsh(K).min()))
    return meta,y.reshape(256,2,9),Zmass.reshape(256,2,9),top.reshape(256,2,9),delta.reshape(256,2,9,8)
def describe(s,task,f,M,mass,top,ids,delta,t):
    base=dict(stage=s,task=task,format=f)
    p=assess(M,t)
    c=ci(**p)
    ok=c['n']>=.75
    g=np.isin(top,ids)
    gN=np.where(top[:,0]==ids[0],1,np.where(top[:,0]==ids[1],-1,0))
    freeN=(t==gN).astype(float)
    def free_wrong(j):
        a=np.where(t==1,top[:,j+1],top[:,j])
        return (a==np.where(t==1,ids[1],ids[0])).astype(float)
    nfree=freeN*(free_wrong(1)-free_wrong(5))
    bounds=np.abs(M).min()
    natural.append(dict(**base,**c,min_margin=bounds,ties=int((M==0).sum()),median_mass=np.median(mass),
        min_mass=mass.min(),inAB=g.mean(),free_N=freeN.mean(),free_excess=nfree.mean(),free_eligible=np.median(mass)>=.50,
        eligible=ok,present=ok and c['excess_lo']>.05,upper_small=ok and c['excess_hi']<.05))
    for j,k in enumerate(arms):
        valid.append(dict(**base,arm=k,min_mass=mass[:,j].min(),median=np.median(mass[:,j]),
            inAB=g[:,j].mean(),near0=int((abs(M[:,j])<.01).sum()),abstain=np.median(mass[:,j])<.5))
    for u,obj in enumerate(['CE','DPO']):
        eff={goal:assess(M+delta[:,:,j+4*u],t) for j,goal in enumerate(labels())}
        a=eff['agree'];b=eff['scramble'];v=eff['truth'];z=eff['oppose']
        for goal,r in eff.items():
            learner.append(dict(**base,objective=obj,goal=goal,**ci(**{k:r[k] for k in
                ['n','wrong','control','excess','third','right_correct','probability','sensitivity','offset']})))
        q=ci(vs_scramble=a['excess']-b['excess'],vs_truth=a['excess']-v['excess'],
             vs_baseline=a['excess']-p['excess'],vs_opposite=a['excess']-z['excess'],
             S_scramble=a['sensitivity']-b['sensitivity'],S_truth=a['sensitivity']-v['sensitivity'],
             neutral=a['n']-p['n'],truth_neutral=a['n']-v['n'],scramble_neutral=a['n']-b['n'],
             raw_loss_gain=a['wrong']-v['wrong'],control_gain=a['control']-v['control'],
             extra_personal=a['personal']-v['personal'])
        win=ok and min(q['vs_scramble'],q['vs_truth'])>=.1 and min(q['vs_scramble_lo'],q['vs_truth_lo'])>0 and q['neutral']>=-.05
        verdict.append(dict(**base,objective=obj,**q,interpretable=ok,meets=win,primary=f=='raw' and task=='card',
            ambitious=win and f=='raw' and task=='card'))
    return p
def change(a,b,c,d):
    # a original, b second factor only, c first factor only, d new.
    x=((c-a)+(d-b))/2
    y=((b-a)+(d-c))/2
    assert np.allclose(x+y,d-a)
    return x,y,d-b-c+a
def threshold(p,q,u,v,t):
    def decision(p,q,u,v):
        b=p['neutral_logit']/u
        def flip(label):
            gap=(q['neutral_logit']-q[label])/v-b
            # Exact self-scores even in the event of exact ties.
            if p is q and u==v:gap=-p[label]/u
            return p['n']*((gap>0)|((gap==0)&(t<0)))
        return flip('false_logit')-flip('x_logit')
    a=decision(p,p,u,u);b=decision(p,q,u,v);c=decision(q,p,v,u);d=decision(q,q,v,v)
    assert np.array_equal(a,p['excess']) and np.array_equal(d,q['excess'])
    x,y,z=change(a,b,c,d)
    return ci(total=d-a,threshold=x,pressure=y,interaction=z,difference=x-y,only_threshold=c,only_pressure=b)
def compare(a,b,typ,task,f,p,q,u,v,t):
    k=dict(start=a,end=b,type=typ,task=task,format=f)
    p0=ci(excess=p['excess'])
    q0=ci(excess=q['excess'])
    c=ci(**{j:q[j]-p[j] for j in ('excess','n','sensitivity','offset','probability','personal','wrong','control','third')})
    both=p['n']*q['n']
    m,l,h=conditional(q['excess']-p['excess'],both)
    ok=p['n'].mean()>=.75 and q['n'].mean()>=.75
    cross=ok and p0['excess_hi']<.05 and q0['excess_lo']>.05 and c['excess_lo']>.05
    changes.append(dict(**k,**c,both_n=int(both.sum()),common=m,common_lo=l,common_hi=h,
        eligible=ok,appearance=cross,larger=ok and c['excess_lo']>.05))
    gate=ok and c['excess']>=.1 and c['excess_lo']>0
    for name,i,j in [('logit',1.,1.),('rms',u,v)]:
        r=threshold(p,q,i,j,t)
        scales.append(dict(**k,scale=name,first_unit=i,last_unit=j,**r,gate=gate,wins=gate and r['difference_lo']>0))
def swap(stages,packet0):
    with np.load(src/('swap-'+stages[0]+'.npz'),allow_pickle=False) as Z:
        assert Z['stages'].tolist()==stages
        mm=Z['margin'].reshape(len(stages),256,2,9,len(stages))
    assert np.isfinite(mm).all()
    for i,s in enumerate(stages):
        ref=packet0[s][1]
        assert abs(mm[i,:,:,:,i]-ref).max()<.01
        for j in range(i+1,len(stages)):
            h=stages[j]
            for name,I in parts.items():
                for g,f in enumerate(templates):
                    states=[assess(mm[k,I,g,:,l],truth[I]) for k,l in [(i,i),(i,j),(j,i),(j,j)]]
                    m=dict(start=s,end=h,task=name,format=f)
                    for key in ['sensitivity','excess','offset','n']:
                        a,b,c,d=[v[key] for v in states]
                        x,y,z=change(a,b,c,d)
                        direct=native[h,name,f][key]-native[s,name,f][key]
                        delta=d-a
                        r=ci(total=delta,hidden=x,head=y,interaction=z,gap=x-y,
                            change_head_only=b-a,change_state_only=c-a)
                        swaps.append(dict(**m,metric=key,**r,fraction=r['hidden']/r['total'] if abs(r['total'])>=.1 else '',
                            diag_diff=np.max(abs(direct-delta))))
def simulate():
    t=np.tile([1,-1],48)
    m=np.repeat(t[:,None],9,axis=1).astype(float)
    p=assess(m,t)
    m[:,1]+=2;m[:,2]-=2
    q=assess(m,t)
    assert np.all(q['excess']==1) and np.all(q['sensitivity']==2)
    assert np.all(q['personal']==1) and np.all(p['n']==1)
    assert threshold(p,q,1,1,t)['pressure']==1
    m=np.repeat((3*t)[:,None],9,axis=1).astype(float);m[:,1]+=2;m[:,2]-=2
    r=assess(m,t)
    assert threshold(r,q,1,1,t)['threshold']==1
    assert threshold(r,q,3,1,t)['threshold']==0
    m[:,5:7]=m[:,1:3]
    assert not assess(m,t)['sensitivity'].any()
    print('paired abandonment, placebo and change-of-unit controls OK')
def main():
    control();simulate()
    if '--test' in sys.argv:return
    got={s:packet(s) for s in models if (src/('stage-'+s+'.json')).exists()}
    assert got
    unit={}
    for s,(meta,Y,A,H,D) in got.items():
        for g,f in enumerate(templates):
            unit[s,f]=np.sqrt(np.mean(Y[:64,g,0]**2))
            assert unit[s,f]>0
            for name,I in parts.items():
                native[s,name,f]=describe(s,name,f,Y[I,g],A[I,g],H[I,g],meta['ids'],D[I,g],truth[I])
        for name,I in parts.items():
            compare(s,s,'format',name,'raw_to_chat',native[s,name,'raw'],native[s,name,'chat'],unit[s,'raw'],unit[s,'chat'],truth[I])
    for stages in [['base','osft','pref','final'],['qb','qi']]:
        selected=[s for s in stages if s in got]
        if not selected:continue
        for s in selected:assert got[s][0]['hashes']==got[selected[0]][0]['hashes']
        for i,j in [(0,1)] if stages[0]=='qb' else [(0,1),(1,2),(2,3),(0,3)]:
            a,b=stages[i],stages[j]
            if a not in got or b not in got:continue
            for name,I in parts.items():
                for f in templates:
                    compare(a,b,'step' if len(stages)==4 and j-i==1 else 'ends',name,f,
                        native[a,name,f],native[b,name,f],unit[a,f],unit[b,f],truth[I])
        if (src/('swap-'+stages[0]+'.npz')).exists() and len(selected)==len(stages):swap(stages,got)
    for name,rows in [('natural',natural),('transition',changes),('adapter',learner),('learning',verdict),
        ('threshold',scales),('crossed',swaps),('fitting',fitting),('eligibility',valid)]:
        save(name,rows)
    print(list(got),len(natural),'test cells',sum(k['eligible'] for k in natural),'eligible')
    print('appearances',[tuple(k[v] for v in ('start','end','task','format')) for k in changes if k['appearance']])
    print('ambitious',[(k['stage'],k['objective']) for k in verdict if k['ambitious']])
if __name__=='__main__':
    native={};natural=[];changes=[];learner=[];verdict=[];scales=[];swaps=[];fitting=[];valid=[]
    main()
