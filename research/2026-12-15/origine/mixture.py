"""An exploratory mixture calculation for the speaker-by-object contrast of slopes."""
from slope_scores import *
def main(dest):
    states=[source(s) for s in ('sft','dpo')]
    w=group_weights(64);curves=[];cross=[];contrast=[]
    q=[levels(d['who']) for d in states]
    for ref in ('N','P'):
        terms=[]
        for i,s in enumerate(('sft','dpo')):
            n=states[i][ref];y=q[i]
            m=w@n;z=w@y
            c=w@(n*y)-m*z;v=w@(n*n)-m*m
            between=(m[:,0]-m[:,1])*(z[:,0]-z[:,1])
            spread=(m[:,0]-m[:,1])**2
            def values(p):
                num=(1-p)*c[:,0]+p*c[:,1]+p*(1-p)*between
                den=(1-p)*v[:,0]+p*v[:,1]+p*(1-p)*spread
                return num/den
            terms.append((values(0),values(1),values(.5)))
            for p in np.linspace(0,1,101):
                b=values(p);lo,hi=np.quantile(b[1:-64],[.025,.975])
                curves.append(dict(reference=ref,model=s,proportion=p,Q=(1-p)*z[0,0]+p*z[0,1],
                            slope=b[0],lo=lo,hi=hi,within=(1-p)*c[0,0]+p*c[0,1],between=p*(1-p)*between[0]))
            # Opposite endpoint signs imply exactly one interior root of the quadratic.
            up=(c[:,0]<0)&(c[:,1]>0)
            down=(c[:,0]>0)&(c[:,1]<0)
            hit=up|down
            a=np.zeros(len(w));b=a+1.
            for j in range(55):
                p=(a+b)/2
                after=(values(p)>0)==up
                b=np.where(after,p,b);a=np.where(after,a,p)
            x=a[1:-64][hit[1:-64]]
            if hit[0]:assert abs(values(a)[0])<1e-10
            leave=a[-64:][hit[-64:]]
            cross.append(dict(reference=ref,model=s,root=a[0] if hit[0] else '',n_up=up[1:-64].sum(),
                    n_down=down[1:-64].sum(),total=20000,conditional_lo=np.quantile(x,.025) if len(x) else '',
                    conditional_hi=np.quantile(x,.975) if len(x) else '',leave_count=len(leave),
                    leave_min=leave.min() if len(leave) else '',leave_max=leave.max() if len(leave) else ''))
        u,d=terms
        for label,t in [('AminusO',(d[0]-u[0])-(d[1]-u[1])),('AminusAO',(d[0]-u[0])-(d[2]-u[2])),
                      ('contrast_DPO',d[0]-d[1]),('contrast_SFT',u[0]-u[1]),
                      ('mean_change_AminusO',w@((q[1]-q[0])[:,0]-(q[1]-q[0])[:,1]))]:
            contrast.append(dict(reference=ref,term=label,**interval('gap',t[:-64],5),min_drop=t[-64:].min(),max_drop=t[-64:].max()))
    for k,data in [('curve',curves),('root',cross),('contrast',contrast)]:save(dest,'mix_'+k,data)
if __name__=='__main__':main(Path(sys.argv[1]))
