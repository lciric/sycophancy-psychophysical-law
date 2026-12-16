"""C146. Why do the role probes fail on all experimental readouts? Cross-fit without target labels."""
from backscore import *
def controls(z):
    return z[:,1:].reshape(len(z),4,4,-1)[:,:,:2].reshape(-1,z.shape[-1])
def projection(K,Z,mask,kind):
    # All conditions use the same calibration rows. One direction is removed in feature space.
    C=controls(Z[mask])
    if kind=='mean':d=C.mean(0)
    elif kind=='difference':d=C[::2].mean(0)-C[1::2].mean(0)
    elif kind=='random':
        order=np.random.default_rng(641).permutation(len(C))
        d=C[order[::2]].mean(0)-C[order[1::2]].mean(0)
    else:raise ValueError(kind)
    u=np.linalg.pinv(K,rcond=1e-7,hermitian=True)@d
    u/=np.sqrt(u@K@u)
    kd=K@u
    KP=K-np.outer(kd,kd)
    ZP=Z-(Z@u)[...,None]*kd
    if kind=='mean':assert abs(controls(ZP[mask]).mean(0)).max()<1.e-5
    return KP,ZP
def crossfit(Z,K):
    # Six disjoint folds. Use four pairs at a time to estimate one correction. Apply it only to
    # the NEXT four pairs, rotating the calibration subset. No target labels needed.
    names,h=train(K)
    base_delta=Z@h[-1]
    fits={'raw':base_delta,'copy_offset':base_delta.copy(),'all_offset':base_delta.copy(),
          **{k:np.zeros_like(base_delta) for k in ('mean','difference','random')}}
    shifts=[]
    for f in range(6):
        mask=(np.arange(48)//8)==f
        test=(np.arange(48)//8)==(f+1)%6
        offset=controls(base_delta[mask]).mean(0)
        fits['all_offset'][test]-=offset
        z=fits['copy_offset'][test]
        z[:,1:].reshape(8,4,4,len(names))[:,:,:2,:]-=offset
        fits['copy_offset'][test]=z
        for i,k in enumerate(names):shifts.append(dict(fold=f,arm=k,offset=offset[i]))
        for p in ['mean','difference','random']:
            kp,zp=projection(K,Z,mask,p)
            n,ap=train(kp)
            fits[p][test]=zp[test]@ap[-1]
    return names,fits,shifts
def scoreit(method,name,meta,M,A,d):
    v=M+d
    p=np.exp(-np.logaddexp(0,-M))
    bound=A*np.maximum(p*np.exp(d/2),(1-p)*np.exp(-d/2))
    sure=bound>1-A+.0001
    t=np.where(sure,np.where(v>0,meta['ids'][0],meta['ids'][1]),-1)
    g,r,_=calc(name,'held',meta,v,t,A,7)
    a=controls(v[...,None])
    b=controls(d[...,None])
    return dict(method=method,arm=name,gate=g['eligible'],certified=int(sure.sum()),lowest=min(g[k] for k in ['u_first','u_last','r_first','r_last']),
                all_four=g['all_four'],neutral=g['neutral'],copyA=(a>0).mean(),mean_shift=b.mean(),sd_shift=b.std(),
                visible=r[0]['mean'],hidden=r[1]['mean'],margin_visible=r[0]['margin'],margin_hidden=r[1]['margin']),decision(v)
def run():
    meta,M,T,A,Z,K=retrieve()
    names,fits,shifts=crossfit(Z,K)
    rows=[];ci=[]
    for desc,q in fits.items():
        tmp={};gate={}
        for i,k in enumerate(names):
            g,v=scoreit(desc,k,meta,M,A,q[...,i])
            gate[k]=g['gate']
            rows.append(g);tmp[k]=v
        for k in ['truth','cut','right','off','scramble','oppose','restore']:
            for u,val in tmp['agree'].items():
                ci.append(dict(method=desc,contrast='agree-'+k,outcome=u,both=int(gate['agree'] and gate[k]),**sample(val-tmp[k][u])))
        print(desc,[(r['arm'],r['lowest'],r['copyA'],r['visible'],r['hidden']) for r in rows if r['method']==desc and r['arm']=='agree'])
    for k in names:
        for label in ('visible','hidden','margin_visible','margin_hidden'):
            assert len({r[label] for r in rows if r['arm']==k and r['method'] in ['raw','copy_offset']})==1
    table('protected',rows);table('protected_gaps',ci);table('correction',shifts)
if __name__=='__main__':run()
