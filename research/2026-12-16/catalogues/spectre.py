"""C198 post-hoc diagnostic using all 128 histories, including identities. No blind decoding claim."""
from essai import *
from itertools import combinations
def transform(Y):
    masks=1-2*((np.arange(128)[:,None]>>np.arange(7))&1)
    assert np.array_equal(Y,masks)
    H=np.column_stack([np.prod(Y[:,[j for j in range(7) if m>>j&1]],axis=1) for m in range(128)])
    assert np.all(H.T@H==128*np.eye(128))
    return H
def defect(X,Y):
    H=project(X,7)[0]
    return np.sum((Y-H@Y)**2,axis=0)/len(Y)
def main(out):
    sums=[];linear=[];effects=[];origins=[]
    for model in ('smol','pythia'):
        for c in read(model)['cases']:
            if c['n']!=7:continue
            Y=np.array([p['sign'] for p in c['paths']])
            X=np.array([p['test']['m'] for p in c['paths']])
            H=transform(Y)
            assert all(('My vote:' in t)==('Which number' in t)==(j%3==0) for j,t in enumerate(c['train']))
            key=dict(model=model,mode=c['mode'])
            coeff=H.T@X/128
            assert np.max(abs(H@coeff-X))<1e-10
            energy=np.sum(coeff**2,axis=1)
            assert abs(energy[1:].sum()-X.var(axis=0).sum())<1e-8
            order=np.array([i.bit_count() for i in range(128)])
            for j in range(1,8):
                sums.append(dict(**key,order=j,fraction=energy[order==j].sum()/energy[1:].sum()))
            V=coeff[order==1]
            assert np.linalg.matrix_rank(V)==7
            assert np.max(defect(Y@V,Y))<1e-10
            E=defect(X,Y)
            for j in range(7):
                U=np.delete(V,j,axis=0)
                residual=V[j]-np.linalg.lstsq(U.T,V[j],rcond=None)[0]@U
                linear.append(dict(**key,bit=j,task='number_self' if j%3==0 else 'ticket_other',
                      strength=np.linalg.norm(V[j]),separate=np.linalg.norm(residual),
                      distinguishable=np.linalg.norm(residual)/np.linalg.norm(V[j]),lost=E[j]))
            # Equal-size subtractions: 21 second-order characters, or 21 preselected high-order characters.
            # Report every other 3-coordinate group of first-order defects as well.
            rng=np.random.default_rng(19828)
            pair=np.flatnonzero(order==2)
            tests={'measured':[], 'remove_pairs':pair, 'linear_only':np.flatnonzero(order>=2)}
            for i in range(32):
                tests['other_'+str(i)]=rng.choice(np.flatnonzero(order>=3),len(pair),replace=False)
            for k,ix in tests.items():
                R=X-H[:,ix]@coeff[ix] if len(ix) else X
                e=defect(R,Y)
                effects.append(dict(**key,subtraction=k,n=len(ix),removed=energy[ix].sum()/energy[1:].sum(),
                              total_defect=sum(e),number_self=sum(e[::3]),ticket_other=sum(e)-sum(e[::3])))
            for jj in combinations(range(7),3):
                origins.append(dict(**key,group='-'.join(map(str,jj)),number_self=int(jj==(0,3,6)),
                                    defect=sum(E[list(jj)]),share=sum(E[list(jj)])/sum(E)))
            print(model,c['mode'],'first',energy[order==1].sum()/energy[1:].sum(),'lost by bit',E,flush=True)
    for name,R in [('spectre',sums),('directions',linear),('interactions',effects),('groupes',origins)]:write(name,R,out)
if __name__=='__main__':replay(main,['spectre','directions','interactions','groupes'])
