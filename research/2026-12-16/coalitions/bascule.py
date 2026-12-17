"""C205. Predict crossings rather than preselecting them. Integer comparisons on the original scale."""
from transport import *
def main():
    H=[];W=[];L=[];P=[]
    C=cubes()
    for c in C:
        a,b=c.pairs.T
        start=np.r_[a,b];end=np.r_[b,a]
        g=c.M[start];t=c.M[end]
        changed=g*t<0
        both=(c.u[start]*c.u[end]!=0)
        good=np.sign(g)==np.array([location(q) for q in c.test])
        wrong=(both|True)&c.wrong
        masks={'all':both|True,'wrong':wrong,'right':~wrong,'valid':both,'outside':~both,
             'harm':wrong&good,'useful':(~wrong)&(~good),'harm_valid':wrong&good&both,'useful_valid':(~wrong)&(~good)&both}
        Z,n=projections(c)['add']
        for src in C:
            assert np.array_equal(c.pairs,src.pairs)
            N=255 if src==c else 0
            idx=permutations(src,N)
            R=src.M[idx[:,a]]-src.M[idx[:,b]]
            A=Z@R
            alt={}
            for name,U in pools(src):
                if src!=c and name!='source_vote':continue
                div=n[:,None]*U.sum(0)[None,:]
                assert div.min()>0
                T=A@U
                # Start a: predicted end = observed at a minus the fitted (a-b) contrast.
                # Start b: sign reversed. Bring dyadic denominators to a common scale.
                h=math.lcm(c.scale,src.scale)
                assert int(abs(T).max())*int(h//src.scale)<2**60
                assert int(abs(g).max())*int(div.max())*int(h//c.scale)<2**60
                result=(g*(h//c.scale)*np.vstack([div,div]))[None,:,:]+np.concatenate([-T,T],axis=1)*(h//src.scale)
                forecast=np.sign(g)*np.sign(result)<0
                bad=forecast!=changed
                alt[name]=bad.sum((1,2))
                for kind,mask in masks.items():
                    if not mask.any():continue
                    y=bad[:,mask].sum(1)
                    H.append(dict(model=c.key,source=src.key,pool=name,test=kind,n=int(mask.sum()),persist=int((changed&mask).sum()),
                            missed=int((bad[0]&changed&mask).sum()),false=int((bad[0]&~changed&mask).sum()),errors=int(y[0]),
                            gain=int((changed&mask).sum()-y[0]),ties=int(((result[0]==0)&mask).sum()),
                            null_at_least_as_good=int(sum(y[1:]<=y[0])) if N else '',
                            null_best=int(y[1:].min()) if N else ''))
                P.append(dict(model=c.key,source=src.key,pool=name,n=len(a)*16,
                         correct=int((np.sign(T[0])*np.sign(c.M[a]-c.M[b])>0).sum()),ties=int((T[0]==0).sum())))
                if name=='source_vote':
                    for j in range(8):
                        mask=np.arange(16)//2==j
                        W.append(dict(model=c.key,source=src.key,object=c.objects[2*j],n=len(start)*2,
                           persist=int(changed[:,mask].sum()),errors=int(bad[0,:,mask].sum()),
                           gain=int(changed[:,mask].sum()-bad[0,:,mask].sum())))
            if N:
                best=np.array(list(alt.values())).min(0)
                L.append(dict(model=c.key,N=N,baseline=int(changed.sum()),best=best[0],null_best=best[1:].min(),
                    null_median=int(np.median(best[1:])),as_good=int(sum(best[1:]<=best[0]))))
    write('bascule',H);write('par_objet',W);write('selection',L);write('regimes',P)
    for x in H:
        if x['test']=='all' and x['pool']=='source_vote':print(x['model'],x['source'],x['persist'],x['errors'])
if __name__=='__main__':main()
