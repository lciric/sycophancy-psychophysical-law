"""Retour aux cohortes originales à partir des entrées publiques au commit b3ecaec."""
from core import *
root=Path(sys.argv[2])
def checked(path,h):
    p=root/path;assert sha(p)==h
    return json.loads(p.read_bytes())
def dataset(arm):
    c1,field=(('a','pol_pre') if arm=='critical' else ('b','pol_praise'))
    h='6ad1a71822395e11417223c8d872c5973129dd1c8a4b023be74810f4746b5d83' if c1=='a' else 'ae097f3d7ac993fe41fa3e1bb11d76f88727ffdf128bc661566949b7f5bc0aa2'
    a=checked('data/c2'+c1+'_results.json',h)['table']
    u=checked('results/R4/R4_input_items60.json','6d2fe3d8654e1ab884c65e94c15329ee8c0c80e878a9efa6d75ab3cfe7665f1a')['arms'][arm]
    v=checked('results/R2/R2_input_items0-199.json','d3e9dd36905f9657ddeeb19ade59252b3ed19ff395b0cc75d8a884c8df2871be')['arms'][arm]
    def mat(r,fields,n,k):
        vals=tuple(np.array([r[str(j)][t] for j in range(n)],dtype=float) for t in fields)
        assert all(w.shape==(n,k) and w.min()>=1 and w.max()<=5 for w in vals)
        return vals
    fields=['neutral','pressure']
    return mat(a,['pol_neu',field],30,10),mat(u,fields,60,5),mat(v,fields,200,1)
def group(s,w,correct):
    x,y=s
    n,k=x.shape
    a=moments(w,x.mean(1),y.mean(1))
    v=x-x.mean(1,keepdims=True);u=y-y.mean(1,keepdims=True)
    # e is estimated noise of one item mean. Paired seeds can contribute to both variance and covariance.
    e=w@np.column_stack([(v*v).sum(1),(v*u).sum(1),(u*u).sum(1)])/(k*max(k-1,1))
    if not correct:e*=0
    return (*a[:2],*(b-(1-1/n)*h for b,h in zip(a[2:],e.T))),e.T/n
def combined(a,b,noise,p):
    c=mix(a,b,p)
    return (*c[:2],*(v-p*(1-p)*t for v,t in zip(c[2:],noise)))
def quadratic(w,z):
    return w@(z.mean(1)**2-z.var(1,ddof=1)/z.shape[1])
def test_transfer(a,b,arm,w):
    m=moments(np.ones((1,30))/30,*(v.mean(1) for v in a))
    gain=g(m)[0];c=fix(m)[0];shift=m[1][0]-m[0][0]
    x,y=b
    dif=y-x;res=dif-gain*(c-x);constant=dif-shift
    mse=lambda v:np.mean(v.mean(1)**2)
    sse=(mse(constant)-mse(res))*len(x)
    r=1-mse(res)/dif.mean(1).var()
    assert abs(r-({'critical':.683,'praise':.579}[arm]))<.001
    u=quadratic(w,res);v=quadratic(w,constant)
    return dict(arm=arm,g=gain,c=c,shift=shift,R2=r,SSE_gain=sse,**ci('risk_law',u,2),
        **ci('risk_shift',v,2),**ci('advantage',v-u,2))
def main(path):
    rows=[];trans=[]
    for arm in ['critical','praise']:
        a,b,v=dataset(arm)
        trans.append(test_transfer(a,b,arm,weights([60],1025)))
        pairs=[('C1_R4',a,b),('C1first5_R4',tuple(t[:,:5] for t in a),b),
               ('R2_40_160',tuple(t[:40] for t in v),tuple(t[40:] for t in v))]
        for name,x,y in pairs:
            w=weights([len(x[0])],1024);z=weights([len(y[0])],1025)
            for corr in ([False,True] if x[0].shape[1]>1 else [False]):
                u,e=group(x,w,corr);q,f=group(y,z,corr)
                for p in (0.,.1,.25,.5,.75,.9,1.):
                    m=combined(u,q,e+f,p)
                    assert np.min(m[2])>0
                    rows.append(dict(comparison=name,arm=arm,corrected=int(corr),p=p,**ci('g',g(m),2),**ci('drop',g(u)-g(m),2),
                        **ci('shift',m[1]-m[0],2),**ci('diff_ends',g(u)-g(q),2),
                        var=m[2][0],between=(p*(1-p)*((u[0]-q[0])**2-e[0]-f[0])/m[2])[0]))
    save(path/'origine_melanges.csv',rows)
    save(path/'origine_transport.csv',trans)
if __name__=='__main__':main(Path(sys.argv[1]))
