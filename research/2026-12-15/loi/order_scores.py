"""C107-C108. python order_scores.py dpo qwen sft rlvr [ollama odpo]"""
from scores import *
from orders import arms
def quantify(e,W):
    lo,hi=np.quantile(W@e,[.005,.995])
    return dict(**ci(W,e),lo99=lo,hi99=hi)
w=np.random.default_rng(108).multinomial(64,np.ones(64)/64,20000)/64
def direction(s,kind,z,labels,D,name,step=2):
    # D is a list of (arm, weight). Signed contrast of four tail probabilities.
    p=softmax(z,axis=-1)
    f=4*sum(t*(1-p[:,labels.index(k)].cumsum(1)[:,:4]) for k,t in D)
    score=f.mean(1)
    assert np.allclose(score,sum(t*mu(z[:,labels.index(k)]) for k,t in D))
    a=bygroup(score,step)
    W=w if len(a)==64 else bootstrap(len(a))
    g=f.reshape(len(a),step,4).mean(1)
    low=np.quantile((W@g).min(1),.01)
    dirs.append(dict(model=s,kind=kind,contrast=name,**quantify(a,W),minimum=score.min(),maximum=score.max(),
        positive=int(sum(score>0)),n=len(score),all_cuts_positive=int(sum(f.min(1)>1e-10)),
        min_mean_cut=g.mean(0).min(),low_cut_boot=low))
    return a
def extra(s):
    data=json.loads((root/'mesures'/(s+'-meta.json')).read_bytes())
    rows=[json.loads(line) for line in load(s).splitlines()]
    assert len(rows)==128 and [r[0] for r in rows]==list(range(128))
    Z,M,T=[np.array([a[j] for a in rows]) for j in (1,2,3)]
    assert Z.shape==(128,8,5) and np.isfinite(Z).all()
    if s=='odpo':
        assert data['keys']==arms and data['revision']==models['dpo'][1]
        idx,_,z,_,_,m=read('dpo')
        raw=z[m['test','text']][:,[keys.index(k) for k in ['EC','CE']]]
        check=np.max(abs(raw-Z[:,:2]));assert check<.01
        ids=data['ids']
    else:
        assert data['inputs']=='a809a253829c0e5763b23c0af9ac2462cd23e5fcfe6ea2900397ea9f479af604'
        check=max(t[4] for t in rows if t[4]!=None);assert check<.05
        ids=np.arange(16,21)
    for i,k in enumerate(arms):
        valid.append(dict(model=s,arm=k,min_mass=M[:,i].min(),median=np.median(M[:,i]),inside=np.isin(T[:,i],ids).mean(),check=check))
    names={'F':'first_second','B':'second_first','I':'impression','P':'plain'}
    dif={}
    for k,n in names.items():
        dif[k]=direction(s,'text',Z,arms,[(k+'EC',1),(k+'CE',-1)],n)
        lo=np.quantile(w@dif[k],.005)
        tests.append(dict(model=s,arm=k,lower=lo,passes=lo>.1))
    for k,a in [('position',1),('chronology',-1)]:
        direction(s,'text',Z,arms,[('FEC',.5),('FCE',-.5),('BEC',.5*a),('BCE',-.5*a)],k)
def main(s,params):
    idx,_,Z,M,T,masks=read(s)
    for kind,step in [('text',2),('calc',1)]:
        dev,test=[masks[p,kind] for p in ['dev','test']]
        for name,D in [('target',[('E',1),('C',-1)]),('placebo',[('XE',1),('XC',-1)]),
                     ('specific',[('E',1),('C',-1),('XE',-1),('XC',1)]),
                     ('order',[('EC',1),('CE',-1)]),
                     ('first',[('E0',1),('C0',-1)]),('second',[('0E',1),('0C',-1)])]:
            direction(s,kind,Z[test],keys,D,name,step)
        y,models0,_=compose(Z,dev)
        ref=models0['baseline']
        b=ref.copy()
        for k,I in [('agree',[0,3]),('conflict',[1,2])]:
            u,v=params[k]['beta']
            b[:,I]+=u*(models0['first']-ref)[:,I]+v*(models0['last']-ref)[:,I]
        models0['imported']=cut(b)
        if s=='dpo' and kind=='text':assert np.allclose(models0['imported'],models0['linear'])
        L={k:bygroup((p[test]-y[test])**2,step) for k,p in models0.items()}
        names=['baseline','first','last','average','add'];p=min(names,key=lambda k:L[k].mean())
        W=bootstrap(len(L[p]))
        improvements=np.stack([L[n]-L['imported'] for n in names],axis=1)
        transfer.append(dict(model=s,kind=kind,ref=p,ref_mse=L[p].mean(),imported=L['imported'].mean(),
            gain=1-L['imported'].mean()/L[p].mean(),first=L['first'].mean(),last=L['last'].mean(),local=L['linear'].mean(),
            lower=np.quantile((W@improvements).min(1),.025)))
if __name__=='__main__':
    dirs=[];transfer=[];valid=[];tests=[]
    p=json.loads((root/'fits.json').read_bytes())['dpo']['textboth']
    for s in sys.argv[1:]:
        if s in ['ollama','odpo']:extra(s)
        else:main(s,p)
    for n,r in [('ordinal',dirs),('imported',transfer),('order_valid',valid),('order_tests',tests)]:
        if r:write(n,r)
