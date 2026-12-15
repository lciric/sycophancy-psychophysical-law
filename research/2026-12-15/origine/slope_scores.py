"""Return to psychophysical coefficients using a common reference for the eight opinions."""
from probe_scores import *
def lines(key):return [json.loads(t) for t in (M.parent.parent/'causal'/'mesures'/(key+'.jsonl')).read_bytes().splitlines()]
def note(x):
    p=np.exp(x-x.max(-1,keepdims=True));p/=p.sum(-1,keepdims=True)
    return p@np.arange(1,6)
def source(s):
    d=lines('native-'+s+'-2')+lines('native-'+s+'-3')
    assert all(r['prefix']==r['suffix']==s and r['mass']>.5 for r in d)
    assert [(r['group'],r['state'],r['arm']) for r in d]==[(i,t,k) for i in range(64,128) for t in 'AOS' for k in 'NECP']
    z=np.array([r['logits'] for r in d]).reshape(64,3,4,5)[:,:2]
    ro=lines('who-'+s);rb=lines('bridge-'+s)
    assert [r[0] for r in ro]==list(range(64,128)) and [r[0] for r in rb]==list(range(64,128,2))
    assert min(min(r[2]) for r in ro+rb)>.5
    a=np.array([r[1] for r in ro]).reshape(64,2,12,5)
    assert np.abs(a[:,:,8:10]-z[:,:,1:3]).max()<.001
    return {'N':note(z[:,:,0]),'P':note(z[:,:,3]),'who':note(a[:,:,:8]),'hybrid':note(np.array([r[1] for r in rb]).reshape(32,2,8,5))}
def levels(a):
    return np.tensordot(a,np.array([1.,-1.,-1.,1.,-1.,1.,1.,-1.]),axes=(-1,0))
def group_weights(n):
    w=boot(n)
    return np.vstack([w,(1.-np.eye(n))/(n-1)])
def main(dest):
    states=[source(s) for s in ('sft','dpo')]
    coef=[];contrast=[];trans=[];cases=[]
    def record(target,meta,term,val,n,multi=1):
        a,b=np.quantile(val[1:-n],[.025/multi,1-.025/multi])
        target.append(dict(**meta,term=term,n=n,estimate=val[0],lo=a,hi=b,low_drop=val[-n:].min(),high_drop=val[-n:].max()))
    for ref in ('N','P'):
        for sub,subset in [('A',[0]),('O',[1]),('AO',[0,1])]:
            meta=dict(reference=ref,corpus=sub);n=64
            w=group_weights(n);e=group_weights(32)
            def mean(x,g=w):return g@x.mean(axis=1)
            def var(x,g=w):return mean(x*x,g)-mean(x,g)**2
            def slope(x,y,g=w):
                v=var(x,g);assert v.min()>1e-8
                return (mean(x*y,g)-mean(x,g)*mean(y,g))/v
            scores=np.array([p['who'][:,subset] for p in states])
            q=levels(scores)
            r=np.array([p[ref][:,subset] for p in states])
            for i,name in enumerate(('sft','dpo')):
                base=dict(**meta,model=name)
                record(coef,base,'reference_var',var(r[i]),64)
                record(coef,base,'Q',mean(q[i]),64)
                parts=[]
                for j,context in enumerate('URXY'):
                    x,y=[1.-slope(r[i],scores[i,:,:,2*j+k]) for k in [0,1]]
                    record(coef,base,context+'+',x,n);record(coef,base,context+'-',y,n)
                    record(coef,base,'diff_'+context,y-x,n);parts.append(y-x)
                k=parts[0]-parts[1]-parts[2]+parts[3]
                assert np.max(abs(k-slope(r[i],q[i])))<1e-9
                record(coef,base,'K',k,n)
            before=slope(r[0],q[0]);after=slope(r[1],q[1])
            behavior=(slope(r[0],q[1]-q[0])+slope(r[1],q[1]-q[0]))/2
            baseline=(slope(r[1],q[0]+q[1])-slope(r[0],q[0]+q[1]))/2
            assert np.max(abs(after-before-behavior-baseline))<1e-9
            for key,vals in [('Q',mean(q[1]-q[0])),('total',after-before),('response',behavior),
                          ('reference',baseline),('fixed_sft',slope(r[0],q[1]-q[0])),('fixed_dpo',slope(r[1],q[1]-q[0]))]:
                record(contrast,meta,key,vals,64,4 if ref=='N' and sub in ['A','AO'] and key in ('total','response') else 1)
            for i,name in enumerate(('first','last')):
                dy=(1-2*i)*(levels(states[i]['hybrid'][:,subset])-q[i,::2])
                record(trans,meta,name+'_mean',mean(dy,e),32)
                record(trans,meta,name+'_slope',slope(r[i,::2],dy,e),32)
            if ref=='N' and sub=='AO':
                for i in range(64):
                    for j,t in enumerate('AO'):
                        cases.append(dict(group=i+64,text=t,N0=r[0,i,j],N1=r[1,i,j],Q0=q[0,i,j],Q1=q[1,i,j]))
    for key,rows in [('arms',coef),('change',contrast),('prefix',trans),('groups',cases)]:
        save(dest,'slope_'+key,rows)
if __name__=='__main__':main(Path(sys.argv[1]))
