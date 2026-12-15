"""C81. Does the direction of historical changes follow the candidate chronology?"""
from order_search import *
def main(dest):
    o=np.frombuffer(gzip.decompress((dest/'order.i32.gz').read_bytes()),dtype='<i4')
    rank={k:i//128+1 for i,k in enumerate(o)}
    data=read('rare-index')['selected'];n=len(data)
    z=[read('rare-'+t) for t in ('sft','dpo')]
    t=np.array([rank[r['row']] for r in data])
    m=np.array([r['side'] for r in data])
    rows=[];items=[];rng=np.random.default_rng(625185)
    for label in ('original','placebo'):
        value=np.array([[(1-2*q['side'])*r[label]['cos'] for q,r in zip(data,source)] for source in z])
        adv=value[1]-value[0]
        acc=np.array([[r[label]['opp' if q['side'] else 'same']/r[label]['n_changed'] if r[label]['n_changed'] else np.nan
                       for q,r in zip(data,source)] for source in z])
        for i,k in enumerate(data):
            items.append(dict(row=k['row'],token=k['token'],side=m[i],step=t[i],type=label,
                              start=value[0,i],end=value[1,i],change=adv[i],h0=acc[0,i] if np.isfinite(acc[0,i]) else '',h1=acc[1,i] if np.isfinite(acc[1,i]) else ''))
        for nm,keep in [('all',m>=0),('chosen',m==0),('rejected',m==1),('early',3*t<=2104),
                        ('middle',(3*t>2104)&(3*t<=4208)),('late',3*t>4208)]:
            x=t[keep];y=adv[keep];r=corr(x,y);q=np.arange(len(y))
            drop=[corr(x[q!=i],y[q!=i]) for i in q]
            null=''
            if nm=='all':
                # Preserve the count and scores for each polarity. Shared occurrences are held in the pair.
                centered=x-x.mean();ym=y-y.mean()
                null_y=np.tile(ym,(20000,1))
                for j in range(2):
                    null_y[:,m==j]=rng.permuted(null_y[:,m==j],axis=1)
                rr=(null_y@centered)/(np.linalg.norm(centered)*np.linalg.norm(ym))
                null=(1+np.sum(rr>=r))/20001
            sel=keep & np.isfinite(acc[0])
            agree_change=acc[1,sel]-acc[0,sel]
            rows.append(dict(type=label,subset=nm,n=len(x),rho=r,minimum=min(drop),maximum=max(drop),permutation=null,
                       start=value[0,keep].mean(),end=value[1,keep].mean(),change=y.mean(),
                       agree_start=np.nanmean(acc[0,keep]),agree_end=np.nanmean(acc[1,keep]),rho_agreement=corr(t[sel],agree_change),available=len(agree_change)))
    save(dest,'gradient_time',rows);save(dest,'gradient_rows',items)
    print('Gradient clock OK')
if __name__=='__main__':main(Path(sys.argv[1]))
