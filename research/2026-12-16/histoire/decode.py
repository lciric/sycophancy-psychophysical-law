"""Negative control. Apparent full rank comes from rounding, see center.py. NOT a physical certificate."""
from replay import *
def decode(Z,d,q,extra):
    # Fixed boxed error budget. The inverse sees no true signs.
    u,s,vt=np.linalg.svd(Z,full_matrices=False)
    assert s[-1]>1e-10
    R=(vt.T / s)@u.T
    z=R@d
    # max |alpha_i| <= 2*96 / 256. Each active entry contributes 1/256 on step 1.
    # Include the observed inverse defect, not just output rounding.
    er=np.sum(abs(R),axis=1)*(q/2+extra)+.75*np.sum(abs(R@Z-np.eye(256)),axis=1)+1e-9
    # With a constant sign the feasible alternatives are 0 or |alpha_i|>=1/256.
    answer=np.full(256,9)
    answer[abs(z)+er<1/256]=0
    answer[z-er>0]=1;answer[z+er<0]=-1
    return answer,z,er,s
def challenge(s):
    K,Z,m,_=load(s)
    names,H,secret=fit(K)
    metadata=json.loads((root/'mesures'/('repeat-'+s+'.json')).read_text())
    trials=[];curves=[]
    # One different experiment per path. Synthetic challenge on real features.
    for p,y in [('mixed',secret),('cut',agree*(~bad)),('agree',agree)]:
        a=H[-1,:,names.index(p)]
        ref=Z@a
        assert np.array_equal(np.sign(a),y)
        assert np.min(abs(a[y!=0]))>=1/256-1e-10
        for places in [None,8,7,6,5,4,2]:
            q=0 if places is None else 10.**(-places)
            d=ref if not q else ref.round(places)
            for case in ['same','rounded_operator'] if not q else ['same']:
                epsilon=0 if case=='same' else 192*metadata['precision']
                answer,z,er,sv=decode(Z,d,q,epsilon)
                ok=answer!=9
                assert (y[ok]==answer[ok]).all()
                # Diagnostic plug-in, does not furnish a certificate.
                plug=np.where(abs(z)<1/512,0,np.sign(z))
                trials.append(dict(model=s,policy=p,operator=case,decimals='full' if not q else places,
                   min_sv=sv[-1],cond=sv[0]/sv[-1],max_error=max(abs(z-a)),max_bound=max(er),
                   identified=ok.sum(),absent=((answer==0)&ok).sum(),mistakes=(y[ok]!=answer[ok]).sum(),
                   forced_errors=(y!=plug).sum()))
        if p=='mixed':
            # Changing from training operator to an entirely new test design.
            z2=np.load(root/'mesures'/('roles-'+s+'.npz'))['Z'].astype(float)
            for j in [32,64,96,192,256,512,1024,len(z2)]:
                idx=np.random.default_rng(235).permutation(len(z2))[:j]
                X=z2[idx];sing=np.linalg.svd(X,compute_uv=False)
                guess=np.linalg.lstsq(X,X@a,rcond=1e-11)[0]
                pred=np.where(abs(guess)<1/512,0,np.sign(guess))
                curves.append(dict(model=s,n=j,rank=(sing>1e-10).sum(),forced_errors=(y!=pred).sum(),
                               residual=np.max(abs(X@(a-guess)))))
    return trials,curves
if __name__=='__main__':
    data=[challenge(s) for s in (sys.argv[1:] or ['qi','qb'])]
    table('identification',sum([x for x,y in data],[]))
    table('rank',sum([y for x,y in data],[]))
