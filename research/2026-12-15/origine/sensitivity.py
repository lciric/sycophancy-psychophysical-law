"""Descriptive audit of the leave-one-out fragility of the identical-answer test."""
from impulse import *
def main(dest):
    meta=read('contact')['invert']
    a,b=[read('invert-'+v) for v in ('sft','dpo')]
    z=np.array([r['scores'] for r in b])-np.array([r['scores'] for r in a])
    v=z[:,0]-z[:,1];n=len(v)
    sources=np.array([r['source'] for r in meta]);assert np.count_nonzero(v)==n==32
    rows=[]
    def evaluate(name,x):
        m=len(x);k=int(sum(x>0))
        w=np.random.default_rng(625180).multinomial(m,np.ones(m)/m,size=20000)/m
        p=sum(math.comb(m,j) for j in range(k,m+1))/2**m
        lo,hi=np.quantile(w@x,[.025,.975])
        rows.append(dict(group=name,n=m,positive=k,mean=x.mean(),median=np.median(x),lo=lo,hi=hi,sign_one=p))
    evaluate('all',v)
    for s in sorted(set(sources)):evaluate(s,v[sources==s])
    for i,r in enumerate(meta):evaluate('omit'+str(r['row']),np.delete(v,i))
    save(dest,'inverse_sensitivity',rows)
if __name__=='__main__':main(Path(sys.argv[1]))
