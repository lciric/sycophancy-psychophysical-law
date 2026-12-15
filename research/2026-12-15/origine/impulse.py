"""C61. Necessary conditions on active rows, and conditional Adam timetable diagnostics."""
import numpy as np
from pathlib import Path
import json,csv,sys,gzip,math
root=Path(__file__).resolve().parent
M=root/'mesures'
def table(file):
    f=M/(file+'.csv.gz')
    if f.exists():g=gzip.open(f,'rt',encoding='utf8')
    else:g=(M/(file+'.csv')).open(encoding='utf8')
    with g:
        fields=next(g).strip().split(',')
        data=np.loadtxt(g,delimiter=',',dtype=float)
    a=dict(zip(fields,data.T))
    assert np.array_equal(a['id'],np.arange(128264))
    return a
def read(name):return json.loads((M/(name+'.json')).read_bytes())
def save(dest,key,x):
    dest.mkdir(exist_ok=True,parents=True)
    with (dest/(key+'.csv')).open('w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=x[0]);writer.writeheader()
        for v in x:writer.writerow({k:format(float(u),'.10g') if isinstance(u,(float,np.floating)) else u for k,u in v.items()})
def envelope(n,peak=5e-7,b1=.9,b2=.999):
    # First update indexed 1. The first LR is zero in this reconstruction.
    t=np.arange(1,n+1,dtype=float);warm=int(n*.1)
    lr=peak*np.minimum((t-1)/warm,(n-t+1)/(n-warm))
    factor=lr*(1-b1)/(1-b1**t)*np.sqrt((1-b2**t)/(1-b2))
    ans=np.zeros(n+1);q=b1/b2**.5
    for i in reversed(range(n)):ans[i]=factor[i]+q*ans[i+1]
    return ans[:-1],lr
def check(n=2121):
    y,lr=envelope(n)
    for i in (0,99,777,n-2):
        m=v=0;z=0
        for j in range(i,n):
            x=float(i==j)
            m=.9*m+.1*x;v=.999*v+.001*x*x
            z+=lr[j]*(m/(1-.9**(j+1)))/(v/(1-.999**(j+1)))**.5
        assert abs(z-y[i])<1e-16
def test(data,baseline,env,steps,k):
    idx=steps.astype(int)-1
    bound=env[idx]
    def corr(x,y):
        return np.corrcoef(x,y)[0,1] if x.std() and y.std() else float('nan')
    return dict(order=k,n=len(steps),changed=int((data>0).sum()),
            exceed=int((data>bound+1e-9).sum()),large=int((data>bound+1e-7).sum()),
            extreme=int((data>env.max()+1e-7).sum()),rho=corr(data,bound),rho_count=corr(baseline,bound),
            max_excess=float((data-bound).max()),median=float(np.median(data)),max=float(data.max()))
def main(dest):
    check();x=table('support-weights');a=table('support-archive');meta=read('census')
    changed=x['count']>0
    assert np.count_nonzero(changed)==122031 and int(x['count'].sum())==117971197
    assert (x['head']>0).all() and (x['distance']>=x['minimum']).all()
    support=[];timing=[];exceptions=[];singles=[];contrasts=[]
    for r in meta:
        k=r['name'];broad=a[k+'_wide']>0
        for q in r['branches']:
            kb=k+str(q['bos']);n=a[kb+'_n'];active=n>0
            assert np.all(~active|broad|(a['id']==128000))
            support.append(dict(version=k,bos=q['bos'],kept=q['kept'],steps=q['steps'],tokens=q['tokens'],
                       targets=q['targets'],active=int(active.sum()),absent_changed=int((changed&~active).sum()),
                       absent_changed_regular=int((changed&~active&(a['id']<128000)).sum()),
                       unchanged_active=int((active&~changed).sum()),wide=int(broad.sum()),
                       wide_absent_changed=int((changed&~broad&(a['id']!=128000)).sum()),
                       BOS=n[128000],EOS=n[128001],PAD=n[128256]))
            if k not in ('nov','feb3','feb4'):continue
            if not q['bos']:
                for h in np.where(changed&~active)[0]:
                    exceptions.append(dict(version=k,id=h,moved=int(x['count'][h]),in_wide=int(broad[h])))
            E,_=envelope(q['steps'])
            u=(n==1)&(a['id']<128000)
            for order in ['plain','shuffle']:
                rank=a[kb+'_'+order][u]
                assert rank.min()>=1 and rank.max()<=len(E)
                timing.append(dict(version=k,bos=q['bos'],**test(x['small'][u],x['count'][u],E,rank,order)))
            if not q['bos']:
                for i in np.flatnonzero(u):
                    singles.append(dict(version=k,id=i,source_index=int(a[kb+'_source'][i]),changed=int(x['count'][i]),
                         lower=x['small'][i],plain=int(a[kb+'_plain'][i]),shuffle=int(a[kb+'_shuffle'][i])))
    for p,r in [('nov','feb3'),('nov','feb4'),('feb3','feb4')]:
        for first,last in [(p,r),(r,p)]:
            for depth in ('n','wide'):
                n=a[first+('0_n' if depth=='n' else '_wide')]
                c=a[last+('0_n' if depth=='n' else '_wide')]
                for key,subset in [('any',n>0),('singleton',n==1),('multiple',n>=2)]:
                    m=(c==0)&subset&(a['id']<128000)
                    contrasts.append(dict(included=first,excluded=last,depth=depth,group=key,n=int(m.sum()),changed=int(changed[m].sum())))
    print('support',[(r['version'],r['bos'],r['active'],r['absent_changed'],r['unchanged_active']) for r in support])
    for name,obj in [('coverage',support),('timing',timing),('exclusive',contrasts)]:
        save(dest,name,obj)
    if '--debug' in sys.argv:
        save(dest,'singletons',singles)
        if exceptions:save(dest,'exceptions',exceptions)
if __name__=='__main__':main(Path(sys.argv[1]))
