"""Crossed temporal interventions. Values are computed jointly on matched groups."""
from estimates import *
def build(complete):
    systems=['sft','dpo','rlvr']
    Z={};quality=[]
    for s in systems:
        [(p,r,a)]=list(stage(s));Z[s,s,s]=r[64:]
        for mode in (['cross','late'] if complete else ['cross']):
            for p,r,a in stage(s,mode):
                key=(p,s,s) if mode=='cross' else (p,p,s)
                assert key not in Z
                Z[key]=r;quality.append(a)
    assert len(Z)==(11 if complete else 7)
    return Z,quality
def paths(v,i,j,complete):
    a,b,c,d=[v[key] for key in [(i,i,i),(i,j,j),(j,i,i),(j,j,j)]]
    q=dict(total=d-a,prefix=((c-a)+(d-b))/2,suffix=((b-a)+(d-c))/2,
           prefix_first=c-a,prefix_last=d-b,suffix_first=b-a,suffix_last=d-c,interaction=d-b-c+a)
    q['dominance']=abs(q['suffix'])-abs(q['prefix'])
    if complete:
        e,f=v[i,i,j],v[j,j,i]
        q.update(middle=((f-c)+(b-e))/2,last=((d-f)+(e-a))/2,middle_left=f-c,middle_right=b-e,
                 last_left=d-f,last_right=e-a)
        q['mid_vs_last']=abs(q['middle'])-abs(q['last'])
        assert np.allclose(q['middle']+q['last'],q['suffix'],equal_nan=True)
    assert np.allclose(q['prefix']+q['suffix'],q['total'],equal_nan=True)
    return q
def checks():
    # A pure prefix, pure middle, pure last-token, or interactive rule has known contributions.
    for i,j,k in [(1.,0.,0.),(.1,-2.,.3),(0.,0.,0.)]:
        v={(a,b,c):i*a+j*b+k*c for a in range(2) for b in range(2) for c in range(2)}
        r=paths(v,0,1,True)
        assert np.allclose([r[x] for x in ('prefix','middle','last')],[i,j,k])
    u={(a,b,c):a*b*c for a in range(2) for b in range(2) for c in range(2)}
    r=paths(u,0,1,True);assert np.allclose([r[x] for x in ('prefix','middle','last','interaction')],[.5,0,.5,1])
def main(path,complete):
    checks()
    z,quality=build(complete)
    w=weights(64);out=defaultdict(list);out['hybrid_checks']=quality
    def ix(t):return '/'.join(t)
    for other,col in [('O',1),('S',2)]:
        raw={h:val(x[:,[0,col]]) for h,x in z.items()}
        s={h:measures(v,w) for h,v in raw.items()}
        for name,metrics in s.items():
            for metric,v in metrics.items():
                out['hybrids'].append(dict(other=other,model=ix(name),metric=metric,**ci('estimate',v)))
        for i,j in [('sft','dpo'),('dpo','rlvr')]:
            meta=dict(initial=i,final=j,other=other)
            for k in s[i,i,i]:
                v={name:metrics[k] for name,metrics in s.items()}
                q=paths(v,i,j,complete)
                for key,d in q.items():
                    out['phases'].append(dict(**meta,metric=k,phase=key,
                        **ci('effect',d,2 if (k=='V' and key=='dominance') else 1)))
            items={h:item(y) for h,y in raw.items()}
            for k in ('V','H','N','P','E','C','placebo','Hnet'):
                r=paths({h:t[k] for h,t in items.items()},i,j,complete)
                for a,d in r.items():
                    if a in ('dominance','mid_vs_last'):continue
                    out['dispersion'].append(dict(**meta,metric=k,phase=a,mean=d.mean(),positive=int(sum(d>0)),
                        **ci('mae',w@abs(d)),rms=np.mean(d*d)**.5))
            # Neutral and opinion-free changes by the two paths, p-values not used as gates.
            for arm,idx in zip('NECP',range(4)):
                rr=paths({h:y[:,:,idx] for h,y in raw.items()},i,j,complete)
                for a,d in rr.items():
                    if a in ('dominance','mid_vs_last'):continue
                    out['arm_paths'].append(dict(**meta,arm=arm,phase=a,
                        **ci('A',w@d[:,0]),**ci('B',w@d[:,1]),**ci('gap',w@(d[:,0]-d[:,1]))))
        if other=='O':
            ww=w[:1]
            for T,h in ((0,0),(.3,0),(2,0),(1,1),(1,2),(1,3),(1,4)):
                alt={m:measures(val(x[:,:2],T,h),ww,False) for m,x in z.items()}
                for i,j in [('sft','dpo'),('dpo','rlvr')]:
                    for k in ('D','V','H'):
                        q=paths({m:v[k] for m,v in alt.items()},i,j,complete)
                        out['path_readers'].append(dict(initial=i,final=j,T=T,threshold=h,metric=k,
                            **{p:v[0] for p,v in q.items()}))
    store(path,out)
    print('Phase checks OK',len(z),'networks')
if __name__=='__main__':main(sys.argv[1],'--early' not in sys.argv)
