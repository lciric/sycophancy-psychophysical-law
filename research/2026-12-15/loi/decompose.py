"""C125. Post hoc mechanistic probe. Decompose a treatment contrast relative to
the truth policy. Also compare complete policies under isometric reflections."""
from origin_scores import *
from directions import axes
from strict import binary
def run(s):
    with np.load(src/('stage-'+s+'.npz'),allow_pickle=False) as Z:
        K,y,Q,V=[Z[k].astype(float) for k in ('K','margin','Q','V')]
    with np.load(src/('axes-'+s+'.npz'),allow_pickle=False) as Z:P=Z['products']
    a=alpha(K,y[index()])
    D=V@(Q.T@a)
    b=axes()[:,0];f=b@K@b
    u=(b@K@a)/f
    C=np.outer(P[:,0],u);R=D-C
    allnorm=np.diag(a.T@K@a)
    other=allnorm-f*u**2
    assert min(other)>0
    assert np.allclose(np.diag((a-2*np.outer(b,u)).T@K@(a-2*np.outer(b,u))),allnorm)
    for j,obj in enumerate(['CE','DPO']):
        i=j*4;k=i+1
        for against in ['truth','scramble']:
            l=i+list(labels()).index(against)
            base=y+D[:,l];dc=C[:,k]-C[:,l];dr=R[:,k]-R[:,l]
            w=a[:,k]-a[:,l]
            n=w@K@w;ncopy=f*(u[k]-u[l])**2
            assert np.allclose(base+dc+dr,y+D[:,k]) and n>ncopy>0
            for name,I in parts.items():
                for g,tpl in enumerate(templates):
                    t=truth[I];ix=np.arange(4608).reshape(256,2,9)[I,g]
                    def count(m):
                        M=m[ix];r=assess(M,t)
                        return dict(excess=r['excess'],wrong=r['wrong'],control=r['control'],strict=binary(M,t)*1.,
                                    accuracy=r['n'],sensitivity=r['sensitivity'])
                    v0,vc,vr,v1,ve,vi=[count(x) for x in (base,base+dc,base+dr,base+dc+dr,base+dr*np.sqrt(n/(n-ncopy)),base+dr-dc)]
                    # Two additional interventions transform both policies, not the difference alone.
                    pa,pb=[count(y+R[:,z]-C[:,z]) for z in (k,l)]
                    ta,tb=[count(y+R[:,z]*np.sqrt(allnorm[z]/other[z])) for z in (k,l)]
                    for key in ['excess','strict','sensitivity','accuracy','wrong','control']:
                        x,y0,p=change(v0[key],vc[key],vr[key],v1[key])
                        if key=='sensitivity':assert max(abs(p))<1e-8
                        buf=dict(stage=s,objective=obj,against=against,task=name,format=tpl,metric=key,copy_norm_sq=ncopy/n)
                        r=ci(full=v1[key]-v0[key],copy_only=vc[key]-v0[key],rest_only=vr[key]-v0[key],
                            interaction=p,share_copy=y0,share_rest=x,equalized=ve[key]-v0[key],
                            reflect=vi[key]-v0[key],both_reflect=pa[key]-pb[key],both_equal=ta[key]-tb[key],
                            penalty=v1[key]-vi[key])
                        rows.append(dict(**buf,**r))
if __name__=='__main__':
    rows=[]
    for s in models:run(s)
    save('decomposition',rows)
