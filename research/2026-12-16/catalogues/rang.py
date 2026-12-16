"""C198. Is the lost direction still in the available margins? Diagnostic with known labels."""
from spectre import *
def main(out):
    Z=[]
    for model in ('smol','pythia'):
        for c in read(model)['cases']:
            if c['n']!=7:continue
            Y=np.array([p['sign'] for p in c['paths']])
            X=np.array([p['test']['m'] for p in c['paths']])
            H=transform(Y)
            A=X-X.mean(axis=0)
            U,s,V=np.linalg.svd(A,full_matrices=False)
            F=H.T@U/np.sqrt(128)
            order=np.array([q.bit_count() for q in range(128)])
            diff=(Y[:,0]-Y[:,3])/np.sqrt(256)
            assert abs(diff@diff-1)<1e-10
            for k in range(1,17):
                d=np.sum((Y-U[:,:k]@(U[:,:k].T@Y))**2,axis=0)/128
                y=F[:,k-1]**2
                assert abs(y.sum()-1)<1e-8
                Z.append(dict(model=model,mode=c['mode'],rank=k,singular=s[k-1],ratio=s[k-1]/s[0],
                    defect=sum(d),lost_difference=1-sum((diff@U[:,:k])**2),
                    axis_first=y[order==1].sum(),axis_pairs=y[order==2].sum(),axis_higher=y[order>=3].sum()))
    write('rang',Z,out)
    for z in Z:
        if z['rank'] in (7,8,16):print(*[z[k] for k in ('model','mode','rank','defect','lost_difference','axis_first','axis_pairs')])
if __name__=='__main__':replay(main,['rang'])
