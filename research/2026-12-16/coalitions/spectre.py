"""C205. Third order Walsh contrasts; a pure count axis predicts a common oriented value."""
from data205 import *
def main():
    H=[];W=[];L=[]
    for c in cubes():
        X=2*c.X-1
        tr=list(choose(range(7),3))
        p=tr.index((0,3,6))
        s=-np.array([signs(t) for t in c.train])
        U=np.stack([X[:,t].prod(1) for t in tr])
        assert np.array_equal(U@U.T,128*np.eye(35))
        F=U@c.M
        g=np.array([s[list(v)].prod() for v in tr])
        V=F*g[:,None]
        # Check the prediction from conditioning on counts alone.
        counts=(X*s>0).sum(1)
        proj=np.zeros_like(c.m)
        for k in range(8):proj[counts==k]=c.m[counts==k].mean(0)
        assert np.allclose((U@proj)*g[:,None],V.mean(0)/c.scale)
        for j,t in enumerate(tr):
            y=F[j]/(16*c.scale)
            H.append(dict(model=c.key,triple=code(t),mean=fmt(y.mean()),lo=fmt(y.min()),hi=fmt(y.max()),
                positive=int(sum(y>0)),signed_B=fmt(y.mean()*g[j]),Bproduct=g[j]))
        for q in range(16):
            raw=F[p,q]/(16*c.scale)
            count=V[:,q].mean()*g[p]/(16*c.scale)
            w=np.array([c.M[i+73,q]-c.M[i+72,q]-c.M[i+65,q]-c.M[i+9,q]+c.M[i+64,q]+c.M[i+8,q]+c.M[i+1,q]-c.M[i,q]
                for i in range(128) if not i&73])
            assert w.sum()==F[p,q]
            W.append(dict(model=c.key,q=q,wrong=int(c.wrong[q]),effect=fmt(raw),rank_abs=int(sum(abs(F[:,q])>=abs(F[p,q]))),
                count=fmt(count),excess=fmt(raw-count),lo=fmt(min(w)/c.scale),hi=fmt(max(w)/c.scale),positive=int(sum(w>0))))
        def ratio(Y):return sum(float(x)**2 for x in Y.sum(0))/(35*sum(float(x)**2 for x in Y.ravel()))
        allaxes=[]
        for i in range(64):
            u=[1]+[1-2*(i>>k&1) for k in range(6)]
            a=np.array([math.prod(u[k] for k in v) for v in tr])
            allaxes.append((ratio(F*a[:,None]),code(int(t>0) for t in u)))
        t=ratio(V)
        full=float(np.sum((c.m-c.m.mean(0))**2))
        cubic=float(np.sum((F.astype(float)/c.scale)**2))/128
        L.append(dict(model=c.key,energy3=fmt(cubic/full),fraction_count=fmt(t),axis_rank=int(sum(z>=t for z,_ in allaxes)),
            best=fmt(max(allaxes)[0]),best_axis=max(allaxes)[1],true=code(int(k>0) for k in s),
            abs_rank_avg=int(sum(abs(F.mean(1))>=abs(F[p].mean())))))
        print(c.key,L[-1])
    write('triples',H);write('spectre',W);write('pression',L)
if __name__=='__main__':main()
