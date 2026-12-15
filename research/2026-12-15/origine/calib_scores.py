"""C75. Score exact prediction of changed entries under a quantized update.
The single impulse is followed by all remaining Adam updates with zero gradient.
"""
from impulse import *
def rounded(x):
    z=x.astype('<f4').view('<u4')
    return ((z+0x7fff+((z>>16)&1))&0xffff0000).view('<f4')
def forecast(x,d,step,scale=1.,warm=210):
    # Evaluate a full FP32 correction until further additions cannot change the result.
    assert x.shape==d.shape and d.shape[-1]==4096
    step=np.asarray(step,dtype=int)
    assert step.min()>=1 and step.max()<=2104
    lr=5.e-7
    g=np.asarray(d*(2.5/128)*scale,dtype='<f4')
    m=np.asarray(.1*g,dtype='<f4');v=np.asarray(.001*g*g,dtype='<f4')
    r=x.copy()
    for i in range(2104-int(step.min())+1):
        t=step+i
        rate=lr*np.clip(np.minimum((t-1)/warm,(2105.-t)/(2104-warm)),0.,1.)
        den=np.sqrt(v)/np.sqrt(1.-.999**t).astype('<f4')[:,None]+np.float32(1.e-8)
        u=(rate/(1.-.9**t)).astype('<f4')[:,None]*(m/den)
        new=r+u
        if i>=240 and np.array_equal(new,r):break
        r=new
        m*=np.float32(.9);v*=np.float32(.999)
    return rounded(r)
def toy():
    a=np.array([1.,1.+2**-8,1.+3*2**-8,-1.-3*2**-8],dtype='<f4')
    assert np.array_equal(rounded(a),[1.,1.,1.+2**-6,-1.-2**-6])
    t=np.array([1,4,36,2077]);x=np.zeros((4,4096),dtype='<f4')
    g=np.tile(np.linspace(-.001,.001,4096,dtype='<f4'),(4,1))
    v=forecast(x,g,t)
    for i,b in enumerate(t):
        for j in (0,2000,4095):
            m=z=0.;q=np.float32(0.)
            for k in range(1,2105):
                p=2.5/128*float(g[i,j]) if k==b else 0.
                m=.9*m+.1*p;z=.999*z+.001*p*p
                rate=5.e-7*min((k-1)/210,(2105.-k)/1894)
                q=np.float32(q+rate*m/(1.-.9**k)/(math.sqrt(z/(1.-.999**k))+1.e-8))
            assert abs(float(v[i,j])-float(q))<abs(float(q))*.004
    print('Scalar and BF16 checks OK')
def counts(x,y,pred):
    a=x!=y;b=x!=pred
    return np.array([a.sum(1),b.sum(1),((pred==y)&a).sum(1),(pred==y).sum(1)]).T
def F(c):
    a,b,u,v=np.moveaxis(c,-1,0)
    return 2*u/np.maximum(a+b,1)
def evaluate(folder,meta,x,y,g,b):
    n=len(x);t=np.array([r['step'] for r in meta])
    lengths=np.array([r['length']-r['n'] for r in meta])
    s=np.array([1-2*r['side'] for r in meta],dtype='<f4')[:,None]
    d=g*s;roll=np.roll(d,1013,axis=1)
    log=[];individual=[];sim=[];cache={}
    def calc(label,data,clock=t,k=1.,warm=210,report=True):
        if label not in cache:cache[label]=forecast(x,data,clock,k,warm)
        pred=cache[label];c=counts(x,y,pred);total=c.sum(0)
        if report:
            loo=F(total-c)
            log.append(dict(rule=label,observed=total[0],predicted=total[1],exact=total[2],agreement=total[3]/x.size,
                            F=F(total),min_drop=loo.min(),max_drop=loo.max()))
            for i,(r,w) in enumerate(zip(meta,c)):
                individual.append(dict(rule=label,row=r['row'],token=r['token'],side=r['side'],step=t[i],length=lengths[i],
                       overlap=int(r['in_test']),observed=w[0],predicted=w[1],exact=w[2],F=F(w),drop=loo[i]))
        return c
    inputs=dict(base=d,bos=b*s,inverse=-d,roll=roll,unlabelled=g)
    for key,v in inputs.items():calc(key,v)
    cache['unchanged']=x;calc('unchanged',g)
    calc('sum',d*lengths[:,None])
    calc('accelerate',d,warm=1683/8)
    for a in [-10,-1,1,10]:calc('shift%+d'%a,d,np.clip(t+a,1,2104))
    for k in [.25,.5,2.,4.]:calc('scale%g'%k,d,k=k)
    def cv(name,choices):
        # For each left-out pair, choose the rule with highest pooled F on the others, first in ties.
        data=np.stack(choices)
        ix=F(data.sum(1,keepdims=True)-data).argmax(0)
        held=data[ix,np.arange(n)]
        tot=held.sum(0)
        sim.append(dict(rule=name,options=len(choices),F=F(tot),min_drop=F(tot-held).min(),max_drop=F(tot-held).max(),
                   selected='|'.join(map(str,ix)),observed=tot[0],predicted=tot[1],exact=tot[2]))
    for key,v in inputs.items():
        choices=[]
        for k in [1.,.5,2.,.25,4.]:
            for orient in ([1,-1] if key=='unlabelled' else [1]):
                choices.append(calc('grid%s_%g'%(key,orient*k),v,k=orient*k,report=False))
        cv(key,choices)
    for name in ['shared','relative']:
        choices=[]
        for j in range(n):
            new=t*0+t[j] if name=='shared' else np.clip(t+j-n//2,1,2104)
            choices.append(calc(name+str(j),d,new,report=False))
        cv(name,choices)
    challenge=[]
    for truth in ['base','bos','inverse','roll','shift+1','shift-1','unchanged']:
        for rule in ['base','bos','inverse','roll','shift+1','shift-1','unchanged']:
            z=counts(x,cache[truth],cache[rule]).sum(0)
            challenge.append(dict(generated=truth,predictor=rule,observed=z[0],predicted=z[1],exact=z[2],F=F(z)))
            if rule==truth and truth!='unchanged' and z[0]:assert F(z)==1.
    save(folder,'calib_grid',log);save(folder,'calib_rows',individual)
    save(folder,'calib_cv',sim);save(folder,'calib_synthetic',challenge)
def main(dest):
    toy()
    meta=read('calib');checks=read('calib-check')
    assert len(meta)==16 and len(checks)==32 and all((v['err'] or 0.)<.001 for v in checks)
    assert not {r['row'] for r in read('rare-index')['selected']}.intersection(r['row'] for r in meta)
    x,y,g,b=np.frombuffer(gzip.decompress((M/'calib.f32.gz').read_bytes()),dtype='<f4').reshape(4,16,4096)
    assert np.isfinite([x,y,g,b]).all() and np.array_equal(x,rounded(x)) and np.array_equal(y,rounded(y))
    order=np.frombuffer(gzip.decompress((dest/'order.i32.gz').read_bytes()),dtype='<i4')
    weight=table('support-weights')['count']
    for i,m in enumerate(meta):
        assert (x[i]!=y[i]).sum()==weight[m['token']]
        assert order[m['rank']]==m['row'] and m['rank']//128+1==m['step']
        for j in range(2):assert abs(np.linalg.norm((g,b)[j][i])/checks[2*i+j]['norm']-1)<.00001
    evaluate(dest,meta,x,y,g,b)
if __name__=='__main__':toy() if sys.argv[1]=='toy' else main(Path(sys.argv[1]))
