"""Descriptive stress tests after seeing both systems. Do not treat as new predictions."""
from core import *
from collections import defaultdict
def run(name,z,rs,out):
    s=read(z);w=weights([64,64])
    for t in s:
        for k in 'NECPFD':
            x=s[t]['N'];y=s[t][k];a=z[t][k].argmax(1)+1
            r=y-x
            out['concentration'].append(dict(model=name,state=t,arm=k,mean=y.mean(),sd=y.std(),
                low_05=int(sum(y<=1.05)),high_05=int(sum(y>=4.95)),low_10=int(sum(y<=1.10)),high_10=int(sum(y>=4.90)),
                **{'mode'+str(i):int(sum(a==i)) for i in range(1,6)},
                inc=int(sum(r>0)),dec=int(sum(r<0)),median_delta=np.median(r),**ci('abs_delta',w@abs(r),2),
                min_delta=r.min(),max_delta=r.max(),min_no_one=(r.sum()-r.max())/127,max_no_one=(r.sum()-r.min())/127))
    for k in 'ECPFD':
        x,y=s['A']['N'],s['A'][k];a=moments(w,x,y)
        for t in 'OMS':
            u,v=s[t]['N'],s[t][k];b=moments(w,u,v)
            m=mix(a,b)
            # Replace every second group pair by (1,1). A is unchanged.
            f=moments(w,np.ones(128),np.ones(128));h=mix(a,f)
            expected=(2*(a[2]-a[3])-(a[0]-1)*(a[1]-a[0]))/(2*a[2]+(a[0]-1)**2)
            assert np.allclose(expected,g(h))
            # Replace by a single mean pair, retaining the group means and dropping its inner spread.
            mn=(b[0],b[1],0*b[2],0*b[3],0*b[4]);mean_only=mix(a,mn)
            out['plancher'].append(dict(model=name,other=t,arm=k,gA=g(a)[0],gAB=g(m)[0],gB_mean_only=g(mean_only)[0],
                g_floor=g(h)[0],**ci('difference',g(m)-g(h),2),frac_between=parts(a,b)[2][0],
                mse_ones=np.mean(((u-1)**2+(v-1)**2)/2),
                max_delta_X=np.max(u-1),max_delta_Y=np.max(v-1)))
        # Retain sources for which the neutral original and correction are both in an interior range.
        # This is an outcome-independent sensitivity screen on the score, not a population-wide effect.
        u,v=s['O']['N'],s['O'][k]
        for lo,hi in [(1.1,4.9),(1.5,4.5),(2.,4.)]:
            idx=(x>lo)&(x<hi)&(u>lo)&(u<hi)
            n=int(idx.sum())
            if n<12:continue
            f=weights([n],78101)
            r=moments(f,x[idx],y[idx]);q=moments(f,u[idx],v[idx]);a0=g(r);m0=g(mix(r,q))
            out['interieur'].append(dict(model=name,arm=k,low=lo,high=hi,n=n,gA=a0[0],gAO=m0[0],
                **ci('drop',a0-m0,2),**ci('gap',f@((y-x)-(v-u))[idx],2)))
if __name__=='__main__':
    out=defaultdict(list)
    for name in ['rlvr','qwen']:
        z,rs,_=load_new(name);run(name,z,rs,out)
    for k,row in out.items():save(Path(sys.argv[1])/('jf_'+k+'.csv'),row)
    print('Floor checks OK')
