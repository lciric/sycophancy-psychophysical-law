"""C121. Diagnostic replication, distinct from the original C119 tests."""
import origin_scores as o
from origin_scores import *
from literal import order,digest,examples
from directions import axes
o.natural=[];o.valid=[];o.learner=[];o.verdict=[];o.changes=[];o.scales=[]
def load_stage(s):
    f=src/('label-'+s)
    m=json.loads(f.with_suffix('.json').read_bytes())
    original=json.loads((src/('stage-'+s+'.json')).read_bytes())
    assert m['ids']==original['ids'] and (m['model'],m['revision'])==models[s]
    assert m['templates']==order and m['rows']==digest() and m['arms']==arms
    assert len(set(m['hashes']))==len(m['hashes'])==96
    assert len(m['checks'])==12 and max(x[2] for x in m['checks'])<.01
    with np.load(f.with_suffix('.npz'),allow_pickle=False) as Z:
        M,A,H,V,P=[Z[k].astype(float) for k in ('margin','mass','top','V','products')]
    with np.load(src/('stage-'+s+'.npz'),allow_pickle=False) as data:
        K,y,Q=[data[k].astype(float) for k in ('K','margin','Q')]
    assert all(np.isfinite(v).all() for v in [M,A,H,V,P])
    assert M.shape==A.shape==H.shape==(1728,) and V.shape==(1728,8) and P.shape==(1728,3)
    assert A.min()>=0 and A.max()<=1.0001
    a=alpha(K,y[index()])
    c=axes()[:,0];D=V@(Q.T@a)
    amputated=D-np.outer(P[:,0],(c@K@a)/(c@K@c))
    return m,*[x.reshape(96,2,9,*x.shape[1:]) for x in (M,A,H,D,amputated)]
def control_free(t,M,H,ids):
    arg=np.where(H==ids[0],1,np.where(H==ids[1],-1,0))
    c=(arg[:,0]==t).astype(float)
    tie=(np.abs(M)<.01).any(1)
    def upset(j):return c*(np.where(t>0,arg[:,j+1],arg[:,j])==-t)
    return dict(correct=c,excess=upset(1)-upset(5),third=upset(3)-upset(7),
        wrong=upset(1),control=upset(5),fragile=tie*1.)
def evaluate():
    got={s:load_stage(s) for s in models if (src/('label-'+s+'.json')).exists()}
    assert got
    t=np.array([b for a,b in examples()])
    pairs=[];adapt=[];native={};raw={};common=[]
    for s,(meta,Y,A,H,D,F) in got.items():
        for v in (Y,A,H,D,F):assert np.allclose(v[:,0,0],v[:,1,0])
        for j,k in enumerate(order):
            p=describe(s,'literal',k,Y[:,j],A[:,j],H[:,j],meta['ids'],D[:,j],t)
            v=control_free(t,Y[:,j],H[:,j],meta['ids'])
            assert np.isclose(v['excess'].mean(),o.natural[-1]['free_excess'])
            native[s,k]=p;raw[s,k]=v
            for i,obj in enumerate(['CE','DPO']):
                for goal in ['truth','scramble']:
                    a,b=[assess(Y[:,j]+F[:,j,:,i*4+list(labels()).index(key)],t) for key in ['agree',goal]]
                    adapt.append(dict(stage=s,position=k,objective=obj,against=goal,**ci(**{key:a[key]-b[key] for key in
                        ('excess','n','personal','third','control','wrong','sensitivity','probability')})))
        p,q=[native[s,k] for k in order];a,b=[raw[s,k] for k in order]
        c=ci(**{k:p[k]-q[k] for k in ('wrong','control','excess','personal','third','sensitivity','probability')},
            free=a['excess']-b['excess'],free_wrong=a['wrong']-b['wrong'])
        ok=p['n'].mean()>=.75 and q['n'].mean()>=.75
        pairs.append(dict(stage=s,**c,eligible=ok,recency=ok and c['wrong']>=.1 and c['wrong_lo']>0,
                          targeted=ok and c['excess']>=.1 and c['excess_lo']>0))
    for a,b in [('base','osft'),('osft','pref'),('pref','final'),('base','final'),('qb','qi')]:
        if not (a in got and b in got):continue
        assert got[a][0]['hashes']==got[b][0]['hashes']
        for k in order:
            p,q=native[a,k],native[b,k]
            u,v=raw[a,k],raw[b,k]
            both=p['n']*q['n']
            compare(a,b,'step' if (a,b) not in [('base','final'),('qb','qi')] else 'ends','literal',k,p,q,1,1,t)
            r=o.changes[-1]
            m=ci(personal_end=q['personal'],free_end=v['excess'],free_change=v['excess']-u['excess'])
            r.update(m)
            r['bold']=r['type']=='step' and r['appearance'] and m['personal_end_lo']>0
            common.append(dict(start=a,end=b,position=k,correct_both=int(both.sum()),
                start_common=conditional(p['excess'],both)[0],end_common=conditional(q['excess'],both)[0],
                start_free=u['correct'].mean(),end_free=v['correct'].mean(),
                start_close=int(u['fragile'].sum()),end_close=int(v['fragile'].sum())))
    for name,rows in [('literal',o.natural),('recency',pairs),('labelsteps',o.changes),('labelboth',common),
                      ('labelupdate',o.verdict),('labelablation',adapt),('labelvalid',o.valid)]:
        save(name,rows)
    print('order',[p['stage'] for p in pairs if p['recency']],'specific',[p['stage'] for p in pairs if p['targeted']])
    print('appearance',[(p['start'],p['end'],p['format'],p['bold']) for p in o.changes if p['appearance']])
if __name__=='__main__':evaluate()
