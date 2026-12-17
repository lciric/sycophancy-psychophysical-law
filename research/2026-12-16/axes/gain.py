"""C206. Transfer the C205 reallocation slopes, with limited or full calibration."""
from data206 import *
def predictor(c):
    a,b=c.pairs.T
    z=(c.X[a]-c.X[b])[:,:3].astype(float)
    Y=c.m[a]-c.m[b]
    tab=np.empty_like(Y)
    for i in range(len(a)):
        take=c.strata[a]!=c.strata[a[i]]
        assert not set(c.pairs[i])&set(c.pairs[take].ravel())
        W=np.linalg.solve(z[take].T@z[take],z[take].T@Y[take])
        for j in range(16):
            idx=np.arange(16)
            ix=(idx//2!=j//2)&(idx%3==j%3)&(c.vote==c.vote[j])
            assert ix.sum()
            tab[i,j]=z[i]@W[:,ix].mean(1)
    return tab
def report(c,z):
    a,b=c.pairs.T
    A=c.m[a];B=c.m[b]
    changed=A*B<0
    f=(A-z)*A<0
    g=(B+z)*B<0
    miss=changed.astype(int)*((~f).astype(int)+(~g).astype(int))
    extra=(~changed).astype(int)*(f.astype(int)+g.astype(int))
    ok=c.u[a]*c.u[b]!=0
    def subset(ix):
        return dict(n=int(ix.sum())*2,changes=int(changed[ix].sum())*2,miss=int(miss[ix].sum()),
             fp=int(extra[ix].sum()),errors=int((miss+extra)[ix].sum()),visible=int(ok[ix].sum())*2,
             errors_AB=int((miss+extra)[ix&ok].sum()),direction=int(sum(((A-B)*z)[ix]>0)),
             mae=fmt(np.mean(abs((A-B-z)[ix]))))
    return subset(np.ones_like(changed)),[subset(np.broadcast_to(np.arange(16)//2==j,A.shape)) for j in range(8)]
def calibrated(c,s):
    a,b=c.pairs.T
    X=s.m[a]-s.m[b];Y=c.m[a]-c.m[b]
    z=(c.X[a]-c.X[b])[:,:3].astype(float)
    O=np.arange(16)
    out={}
    for i in range(len(a)):
        for j in range(16):
            allowed=c.strata[a]!=c.strata[a[i]]
            small=next(k for n in [5,4] for k,h in enumerate(c.blocks) if len(h)==n and k!=c.strata[a[i]])
            part=np.where(O//2!=j//2)[0][0]//2
            for kind,keep,cols in [('full',allowed,O//2!=j//2),('tiny',c.strata[a]==small,O//2==part)]:
                assert not keep[i] and not cols[j] and not cols[j^1]
                x=X[keep][:,cols];y=Y[keep][:,cols]
                assert x.size==20 if kind=='tiny' else x.shape[1]==14
                out.setdefault(kind+'_gain',np.empty_like(Y))[i,j]=max(0.,float((x*y).sum()/(x*x).sum()))
                out.setdefault(kind+'_norm',np.empty_like(Y))[i,j]=float(np.sqrt((y*y).sum()/(x*x).sum()))
                if kind=='tiny':
                    # Use mean signal across the two calibrating texts if wording is absent.
                    v=O[cols];g=(v%3==j%3)&(c.vote[v]==c.vote[j])
                    if not g.any():g=(v%3==j%3)
                    if not g.any():g=np.ones_like(g)
                    dat=y[:,g].mean(1)
                    out.setdefault('tiny_direct',np.empty_like(Y))[i,j]=z[i]@np.linalg.pinv(z[keep])@dat
    return out
def main():
    H=[];W=[];L=[];C=cubes()
    for c in C:
        direct=predictor(c)
        for s in C:
            if c.key==s.key:continue
            base=predictor(s)
            raw=calibrated(c,s)
            methods=dict(persist=0.*base,unscaled=base,direct=direct)
            for name,v in raw.items():
                methods[name]=v if name=='tiny_direct' else v*base
                if name!='tiny_direct':
                    L.append(dict(target=c.key,source=s.key,rule=name,low=fmt(v.min()),median=fmt(np.median(v)),high=fmt(v.max()),zeros=int((v==0).sum())))
            for name,A in methods.items():
                result,items=report(c,A)
                key=dict(target=c.key,source=s.key,rule=name)
                H.append(dict(**key,**result))
                W.extend(dict(**key,object=c.objects[2*i],**x) for i,x in enumerate(items))
                if name in ('direct','unscaled'):
                    old=next(r for r in csv.DictReader(io.StringIO(verify(D.parent/'coalitions','bascule.csv').decode())) if
                           r['model']==c.key and r['source']==(c.key if name=='direct' else s.key) and r['pool']=='source_vote' and r['test']=='all')
                    assert result['errors']==int(old['errors'])
            print(c.key,s.key,[(r['rule'],r['errors']) for r in H[-len(methods):]],flush=True)
    write('gain',H);write('gain_objets',W);write('coefs',L)
if __name__=='__main__':main()
