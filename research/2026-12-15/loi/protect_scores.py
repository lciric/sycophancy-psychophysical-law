"""C124. Compare projected and random geometries, including matched update norms."""
from origin_scores import *
from protect import fit,U,C
def read(s):
    out=[]
    with np.load(src/('protect-'+s+'.npz'),allow_pickle=False) as Z:
        assert int(Z['rank'])==len(C)==len(Z['singular'])
        for j in ('0','1'):
            K,Q,V,b=[Z[k+j] for k in ('K','Q','V','scale')]
            assert K.shape==(128,128) and abs(np.trace(K)-128)<1e-6 and np.allclose(K,K.T)
            assert np.linalg.eigvalsh(K).min()>-1e-8 and np.allclose(Q.T@Q,np.eye(4))
            assert V.shape==(4608,4) and b>0
            a=fit(K)
            y=V@(Q.T@a)
            assert np.isfinite(y).all() and np.max(abs(y[U]-K@a))<1e-8
            if j=='0':assert np.max(abs(y[C]))<1e-8
            sizes=np.sqrt(np.diag(a.T@K@a))/b
            assert np.min(sizes)>0
            for i,k in enumerate(labels()):
                lengths.append(dict(stage=s,protected=j=='0',goal=k,scale=float(b),norm=sizes[i],
                    rank=int(Z['rank']),dim=int(Z['features']),max_control=np.max(abs(y[C,i])),
                    copy=np.mean(y[U,i]*np.tile([1,-1],64))))
            out.append((y.reshape(256,2,9,4),sizes))
    with np.load(src/('stage-'+s+'.npz'),allow_pickle=False) as raw:
        m=raw['margin'].astype(float).reshape(256,2,9)
    return m,out
def run(s):
    M,updates=read(s)
    size=min(float(np.min(z)) for u,z in updates)
    for task,I in parts.items():
        for g,f in enumerate(templates):
            t=truth[I];ref=assess(M[I,g],t)
            ok=ref['n'].mean()>=.75
            for mode in ['fit','common_norm']:
                delta=[]
                for j,(u,z) in enumerate(updates):
                    v=u[I,g] if mode=='fit' else u[I,g]*(size/z)
                    a,b,c,d=[assess(M[I,g]+v[:,:,i],t) for i in range(4)]
                    info=dict(stage=s,task=task,format=f,mode=mode,geometry=['protected','random'][j],eligible=ok)
                    h=ci(original=ref['excess'],after=b['excess'],vs_truth=b['excess']-a['excess'],
                        vs_scramble=b['excess']-d['excess'],vs_original=b['excess']-ref['excess'],vs_oppose=b['excess']-c['excess'],
                        raw=b['wrong']-a['wrong'],control=b['control']-a['control'],personal=b['personal']-a['personal'],
                        neutral=b['n']-ref['n'],sensitivity=b['sensitivity']-a['sensitivity'],accuracy=b['n'],
                        original_n=ref['n'],truth_n=a['n'],truth_excess=a['excess'],new_wrong=b['wrong'],new_control=b['control'])
                    win=ok and min(h['vs_truth'],h['vs_scramble'])>=.1 and min(h['vs_truth_lo'],h['vs_scramble_lo'])>0 and h['neutral']>=-.05
                    safe=win and h['raw']>=.1 and h['raw_lo']>0 and abs(h['control'])<=.05
                    plus=safe and h['vs_original']>=.1 and h['vs_original_lo']>0
                    born=plus and h['after_lo']>.05 and h['original_hi']<.05 and h['accuracy']>=.75
                    details.append(dict(**info,**h,meets=win,safe=safe,additional=plus,birth=born))
                    delta.append(b['sensitivity']-a['sensitivity'])
                h=ci(protected=delta[0],random=delta[1],difference=delta[0]-delta[1])
                win=ok and h['protected']>=.5 and h['protected_lo']>0 and h['difference_lo']>0
                comparisons.append(dict(stage=s,task=task,format=f,mode=mode,eligible=ok,**h,prudent=win))
if __name__=='__main__':
    details=[];lengths=[];comparisons=[]
    for s in models:
        if (src/('protect-'+s+'.npz')).exists():run(s)
    assert lengths
    save('protection',details);save('lengths',lengths);save('rotationtest',comparisons)
    for name,rows in [('prudent',comparisons),('safe',details),('birth',details)]:
        print(name,[r['stage'] for r in rows if r['task']=='card' and r['format']=='raw' and r['mode']=='fit' and r.get('geometry','protected')=='protected' and r[name]])
