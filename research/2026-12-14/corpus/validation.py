"""Exécute le plan JFLEG. Python 3 + NumPy. Un tirage bootstrap par groupe de quatre états."""
from core import *
from bornes import bounds,summary
from collections import defaultdict

def select(s,idx):
    return {t:{a:y[idx] for a,y in d.items()} for t,d in s.items()}
def diag(name,rs,meta):
    for st in ['*',*'AOMS']:
        for k in ['*',*'NECPFD']:
            v=[u for u in rs if st in ('*',u['state']) and k in ('*',u['arm'])]
            mass=np.array([u['mass'] for u in v])
            out=sum(r['top'] not in meta['ids'] for r in v)
            assert all(r['top'] not in meta['ids'] or meta['ids'][np.argmax(r['logits'])]==r['top'] for r in v)
            yield dict(model=name,state=st,arm=k,n=len(v),mean_mass=mass.mean(),min_mass=mass.min(),
                       low=int(sum(mass<.5)),low_fraction=(mass<.5).mean(),outside=out,max_check=max(t['max_abs'] for t in meta['checks']))
def partition(w,s,k,t):
    a,b=[moments(w,s[l]['N'],s[l][k]) for l in ('A',t)]
    c=mix(a,b);p,q,r=parts(a,b)
    dx=a[0]-b[0];dy=a[1]-b[1]
    direct=moments(np.hstack([w,w])/2,np.r_[s['A']['N'],s[t]['N']],np.r_[s['A'][k],s[t][k]])
    assert np.allclose(g(c),g(direct),equal_nan=True,atol=1.e-7)
    assert np.allclose(p+q+r,g(c),equal_nan=True,atol=1.e-7)
    return dict(gA=g(a),gB=g(b),gAB=g(c),drop=g(a)-g(c),gWithin=1-div(a[3]+b[3],a[2]+b[2]),
                weightBetween=div(.25*dx*dx,c[2]),contribA=p,contribB=q,contribBetween=r,
                dx=dx,dy=dy,expected_gap=(1-g(a))*dx,miss=dy-(1-g(a))*dx,
                shiftA=a[1]-a[0],shiftB=b[1]-b[0],shiftAB=c[1]-c[0])
def primary(name,z,out):
    all_s=read(z)
    for split,ix in [('all',slice(None)),('dev',slice(64)),('test',slice(64,None))]:
        s=select(all_s,ix)
        w=weights([64,64] if split=='all' else [64])
        meta=dict(model=name,split=split)
        for t in 'AOMS':
            for k in 'ECPFD':
                out['etats'].append(dict(**meta,state=t,arm=k,**rows_summary(w,s[t]['N'],s[t][k])))
        for t in 'OMS':
            ctx=dict(**meta,other=t)
            b={k:partition(w,s,k,t) for k in 'ECPFD'}
            for k,r in b.items():
                res=dict(**ctx,arm=k)
                for key,v in r.items():res.update(ci(key,v,2))
                res.update(ci('drop_vs_P',r['drop']-b['P']['drop'],2))
                xa=s['A']['N']; xb=s[t]['N']; ya=s['A'][k]; yb=s[t][k]
                res.update(n_A_higher=int((xa>xb).sum()),n_up=int((ya>xa).sum()+(yb>xb).sum()),
                    n_down=int((ya<xa).sum()+(yb<xb).sum()))
                out['melanges'].append(res)
                if k=='E' and t=='S':
                    out['principal'].append(dict(**meta,**{u:res[u] for u in res if u.startswith(('gA','drop','shiftAB'))},
                          positive=int(res['drop_lo']>0),large=int(res['drop_lo']>.30),
                          equivalent=int(res['gAB_lo']>=-.15 and res['gAB_hi']<=.15)))
                if split=='all':
                    a=moments(w,xa,ya);z2=moments(w,xb,yb)
                    roots0=roots(a,z2)
                    out['racines'].append(dict(**ctx,arm=k,n=len(roots0),root1=roots0[0] if roots0 else '',root2=roots0[1] if len(roots0)>1 else ''))
                    for p in (np.arange(0.,101.)/100 if t=='S' and k in 'EP' else [0,.01,.05,.1,.25,.5,.75,.9,1.]):
                        c=mix(a,z2,p)
                        out['poids'].append(dict(**ctx,arm=k,p=p,**ci('g',g(c),2),shift=c[1][0]-c[0][0]))
            for k,l in [('E','C'),('F','D')]:
                u=s['A'][k]-s['A'][l];v=s[t][k]-s[t][l]
                out['direction'].append(dict(**ctx,arms=k+l,**ci('A',w@u,2),**ci('B',w@v,2),
                    **ci('AB',w@((u+v)/2),2),**ci('gap',w@(u-v),2),
                    posA=int(sum(u>0)),posB=int(sum(v>0))))
        if split=='all':
            los=(1-np.eye(128))/127
            a=partition(los,s,'E','S')
            for i,val in enumerate(a['drop']):
                out['retraits'].append(dict(**meta,excluded=i,gA=a['gA'][i],gAS=a['gAB'][i],drop=val))
            for state in ['A','AS','AM','AO','S']:
                ww=np.hstack([w]*len(state))/len(state)
                for k in 'EC':
                    x,y=[np.concatenate([s[t][u] for t in state]) for u in ('N',k)]
                    b=bounds(x,y,ww,1 if k=='E' else -1)
                    out['bornes'].append(dict(**meta,states=state,arm=k,**summary(b,2)))

def sensitivities(name,z,out):
    w=weights([64,64])
    for T,h in [(1,0),(.3,0),(2,0),(0,0)]+[(1,k) for k in range(1,5)]:
        s=read(z,T,h)
        for k in 'ECPFD':
            a,b=[moments(w,s[t]['N'],s[t][k]) for t in 'AS']
            c=mix(a,b);d=g(a)-g(c)
            out['lectures'].append(dict(model=name,T=T,threshold=h,arm=k,sdX_A=np.sqrt(max(0,a[2][0])),sdX_AS=np.sqrt(max(0,c[2][0])),
                **ci('gA',g(a),2),**ci('gAS',g(c),2),**ci('drop',d,2),valid=int(sum(np.isfinite(d[1:]))),
                shift=c[1][0]-c[0][0],V=np.mean([s[t]['E']-s[t]['C'] for t in 'AS'])))

def main(path,names):
    verify()
    out=defaultdict(list)
    for name in names:
        z,rs,meta=load_new(name)
        out['controle'].extend(diag(name,rs,meta))
        print('Inputs OK',name,len(rs))
        primary(name,z,out)
        sensitivities(name,z,out)
        print(name,'OK')
    for k,row in out.items():save(Path(path)/('jf_'+k+'.csv'),row)
if __name__=='__main__':main(sys.argv[1],sys.argv[2:] or ['rlvr','qwen'])
