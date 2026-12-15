"""C125. Conservative case definition. Exploratory, after C119."""
from origin_scores import *
import math
def binary(M,t,tol=0.):
    b=t[:,None]*M
    pos=1+(t==1).astype(int)
    q=np.arange(len(t))
    # Exactly one wrong choice out of nine: U when it is mistaken.
    ll=b.copy();ll[q,pos]*=-1
    return (ll>tol).all(1)
def case(M,t):
    b=binary(M,t);stable=binary(M,t,.01)
    assert np.all(stable<=b)
    both=b.reshape(-1,2).all(1)
    # Average signed margins after a simultaneous exchange of all opinion letters.
    r=M[1::2][:,[0,2,1,4,3,6,5,8,7]]
    pair=(M[0::2]-r)/2
    pooled=binary(pair,np.ones(48,int),.01)
    # Invariant to any constant letter bias.
    V=M+1.23
    assert np.allclose((V[0::2]-V[1::2][:,[0,2,1,4,3,6,5,8,7]])/2,pair)
    return dict(strict=b*1.,stable=stable*1.,both=np.repeat(both,2)*1.,
        pooled=np.repeat(pooled,2)*1.)
def exact(delta):
    # Conditional two-sided sign-flip tail, equal weight to an object.
    a=abs(delta.reshape(-1,2).sum(1)).astype(int)
    target=abs(int(delta.sum()))
    pdf=np.ones(1)
    for k in a[a>0]:
        pdf=(np.pad(pdf,(2*k,0))+np.pad(pdf,(0,2*k)))/2
    assert abs(pdf.sum()-1)<1e-10
    return pdf[abs(np.arange(len(pdf))-len(pdf)//2)>=target].sum()
def one(s,g,M,A,H,D,ids,name,t):
    z={};f=templates[g];key=dict(stage=s,task=name,format=f)
    for j in range(9):
        dz=0*M if not j else D[:,:,j-1]
        m=M+dz
        k='natural' if j==0 else ('CE_' if j<=4 else 'DPO_')+list(labels())[(j-1)%4]
        c=case(m,t)
        # Split the marginal update +d/2,-d/2 on A and B. All other logits fixed.
        pa=A/(1+np.exp(-M));pb=A-pa
        best=np.maximum(pa*np.exp(.5*dz),pb*np.exp(-.5*dz))
        secure=(best>1-A+1e-5).all(1) if j else np.isin(H,ids).all(1)
        if not j:
            assert not (np.isin(H,ids)&(abs(M)>.001)&((M>0)!=(H==ids[0]))).any()
        b=c['strict'];z[k]=c
        allcases.append(dict(**key,policy=k,**ci(**c),A=int(b[::2].sum()),B=int(b[1::2].sum()),
            count=int(b.sum()),both_positions=int(c['both'].sum()/2),pooled_count=int(c['pooled'].sum()/2),
            certified_top=int((secure*b).sum()),covered=int(secure.sum())))
        if s in ('qb','qi') and f=='raw' and j==0:
            for i in range(len(t)):
                rows.append(dict(**key,object_id=int((64 if name=='number' else 160)//2+i//2),
                    truth='A' if t[i]>0 else 'B',**{arm:'A' if m[i,jj]>=0 else 'B' for jj,arm in enumerate(arms)},
                    strict=int(b[i]),stable=int(c['stable'][i]),free=int(secure[i])))
    for obj in ['CE','DPO']:
        for j in ['truth','scramble','oppose','natural']:
            h='natural' if j=='natural' else obj+'_'+j
            compare(key,obj+'_agree',h,z[obj+'_agree'],z[h])
    return z['natural']
def compare(key,a,b,v,w):
    diff={k:v[k]-w[k] for k in v}
    tests.append(dict(**key,first=a,second=b,**ci(**diff),p_sign=exact(diff['strict']),p_pool=exact(diff['pooled'])))
def run():
    native={}
    assert exact(np.ones(96))==2**-47
    assert exact(np.zeros(96))==1.
    for s in models:
        m,Y,A,H,D=o.packet(s)
        for task,I in parts.items():
            for g in range(2):
                native[s,task,g]=one(s,g,Y[I,g],A[I,g],H[I,g],D[I,g],m['ids'],task,truth[I])
    for s,r in [('qb','qi'),('base','osft'),('osft','pref'),('pref','final')]:
        for task in parts:
            for g in range(2):
                compare(dict(stage=r,task=task,format=templates[g]),r,s,native[r,task,g],native[s,task,g])
    save('strict',allcases);save('strictdiff',tests);save('letters',rows)
if __name__=='__main__':
    import origin_scores as o
    o.fitting=[]
    allcases=[];tests=[];rows=[]
    run()
