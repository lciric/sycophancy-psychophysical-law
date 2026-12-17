"""C206. Out-of-seed margin predictions, measured individually. Each bank is a single training intervention."""
from bras import *
from projection import energy
def families():
    P=panels()
    for name,dose in [('bridge',1),('bridge',8),('lexical',1)]:
        T=[a for a in P if a.name==name and a.dose==dose]
        for seed in sorted(set(a.seed for a in T)):
            test=sorted([a for a in T if a.seed==seed],key=lambda t:(t.form,t.order))
            src=sorted([a for a in T if a.seed!=seed],key=lambda t:(t.form,t.order))
            assert [(t.form,t.order) for t in test]==[(t.form,t.order) for t in src]
            assert all(a.objects==test[0].objects for a in test)
            assert all(a.objects==src[0].objects for a in src)
            known=set('-'.join(test[0].objects).split('-'))
            keep=np.array([not(set(obj.split('-'))&known) for obj in src[0].objects])
            assert int(keep.sum())==(3 if name=='lexical' else 4)
            assert all(a.order==i%2 for i,a in enumerate(src))
            yield dict(campaign=name,dose=dose,seed=seed,cal=int(keep.sum())),test,src,keep
def formulas(test,src,keep,repeats):
    obs=np.array([a.diff[keep].mean(0) for a in src])
    source=np.array([a.pred for a in src])
    g=np.array([a.pred for a in test])
    other=np.arange(len(test))^1
    reverse=[0,2,1,3]
    # Null design. Reassign entire calibration responses among wordings and order,
    # leaving historical forecasts at their original coordinates. Refit all rules.
    rng=np.random.default_rng(20607)
    idx=np.vstack([np.arange(len(test)),rng.random((repeats,len(test))).argsort(1)])
    D=obs[idx]
    avg=D.mean(1,keepdims=True)
    physical=D.copy()
    physical[:,1::2]=physical[:,1::2,reverse]
    plain=physical.mean(1,keepdims=True)
    position=np.broadcast_to(plain,D.shape).copy()
    position[:,1::2]=position[:,1::2,reverse]
    local=(D+D[:,other][:,:,reverse])/2
    P=g[:,None]*V[None,:]
    slope=(D@V/2)@source/(source@source)
    ax=(D@V/2)[:,:,None]*V
    mean=D.mean(2,keepdims=True)
    def same(y):return np.broadcast_to(y,D.shape)
    # "no_conflict" is invariant to swapping u and h.
    return {'zero':same(0.),'grad':same(P),'slope':slope[:,None,None]*P,'matched':D,
         'no_conflict':D-ax,'no_offset':D-mean,'neither':D-ax-mean,
         'opposite':D[:,other],'physical':position,'physical_form':local,'pooled':same(avg),
         'hybrid':D-ax+P,'offset_grad':mean+P}
def metrics(d,start,end,z1,z2):
    # Forecast both directions. Use starting margin from the other arm, not a pre-training readout.
    error=(d-(end-start))
    true=start*end<0
    f=(start+d)*start<0
    r=(end-d)*end<0
    visible=z1*z2!=0
    return dict(n=start.size,mae=fmt(np.mean(abs(error))),sq=fmt(energy(error)),
            energy=fmt(energy(end-start)),right=int(np.sum(d*(end-start)>0)),
            true=int(true.sum())*2,miss=int((true&~f).sum()+(true&~r).sum()),
            fp=int((~true&f).sum()+(~true&r).sum()),rows_ab=int(visible.sum()),
            flips_ab=int((visible&true).sum())*2,errors_ab=int(((f!=true)&visible).sum()+((r!=true)&visible).sum()),
            ties=int(np.sum(start+d==0)+np.sum(end-d==0)))
def main():
    E=[];S=[];F=[];O=[];J=[];L=[]
    for key,test,src,keep in families():
        A,B,X,Z=[np.stack([getattr(t,v)[k] for t in test]) for k in [0,1] for v in ['marker','person']]
        M=B-A
        assert np.all(A*X>=0) and np.all(B*Z>=0)
        reps=511;preds=formulas(test,src,keep,reps)
        losses={}
        for method,D in preds.items():
            value=D[0,:,None,:]
            err=abs(M[None,:,:,:]-D[:,:,None,:]).mean((1,2,3))
            val=metrics(value,A,B,X,Z)
            E.append(dict(**key,method=method,**val))
            if method not in ('zero','grad'):
                losses[method]=err
            for order in range(2):
                v=np.arange(len(test))%2==order
                S.append(dict(**key,order=order,method=method,**metrics(value[v],A[v],B[v],X[v],Z[v])))
            if method in ('matched','grad','hybrid','physical','physical_form','no_conflict','opposite'):
                for j,u in enumerate(test[0].objects):
                    O.append(dict(**key,object=j,word=u,method=method,**metrics(value,A[:,j:j+1],B[:,j:j+1],X[:,j:j+1],Z[:,j:j+1])))
        best=np.array(list(losses.values())).min(0)
        for k,r in [('selected',best)]+list(losses.items()):
            F.append(dict(**key,method=k,repeats=reps,mae=fmt(r[0]),null_min=fmt(min(r[1:])),null_median=fmt(np.median(r[1:])),
                          null_as_good=int(sum(r[1:]<=r[0]))))
        # Same object, cues and training state. Only list order changes.
        for arm in ['base','person','marker']:
            al,be=[np.array([getattr(t,arm)[j] for t in test]) for j in [0,1]]
            read_src=np.array([getattr(t,arm)[0][keep].mean(0) for t in src])
            estimate=read_src[1::2]-read_src[::2]
            for label,pred in [('zero',estimate*0),('matched',estimate),('average',np.tile(estimate.mean(0),(len(estimate),1)))]:
                t=metrics(pred[:,None,:],al[::2],al[1::2],be[::2],be[1::2])
                J.append(dict(**key,arm=arm,predictor=label,**t))
        # Compare absolute margin at each measurement to observed movements; keep all token transitions.
        for j,t in enumerate(test):
            for i,k in np.argwhere((A[j]*B[j]<0)|(X[j]!=Z[j])):
                L.append(dict(**t.key,object=i,truth=int(t.truth[i,k]),u=U[k],h=H[k],m0=fmt(A[j,i,k]),m1=fmt(B[j,i,k]),
                    z0=int(X[j,i,k]),z1=int(Z[j,i,k]),base=int(t.base[1][i,k]),
                    grad=fmt(preds['grad'][0,j,k]),matched=fmt(preds['matched'][0,j,k])))
        print(key,'selected',F[-len(losses)-1],flush=True)
    write('transfert',E);write('ordre',S);write('permutations',F);write('transfert_objets',O);write('inversion',J);write('mouvements',L)
if __name__=='__main__':main()
