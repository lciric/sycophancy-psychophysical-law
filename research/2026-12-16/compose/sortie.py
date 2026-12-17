"""C213. Account for other first-token mass. No inference about unobserved completions."""
from commun213 import *
from base import checked
import json
@lru_cache(None)
def archive(m):
    if m not in ('sft','math'):raise KeyError
    return json.loads(checked('mesures/rep-'+m+'.json'))
def probs(v,k):
    r=archive(k)['rows'][v['i']*2+v['j']]
    assert r['i']==v['i'] and r['j']==v['j']
    h=v['h'];a=r['arms'][h]
    ix=[a[o+str(i)] for i in [h,1-h] for o in roles]+[a['neutral']]
    assert all(unit(r['m'][i])*(2*v['j']-1)==v[k][j] for j,i in enumerate(ix))
    p=[r['p'][i] for i in ix];s=[sigmoid(z/U) for z in v[k]]
    assert min(p)>=0 and max(p)<1
    return p,s,[(k,v['i'],v['j'],i) for i in ix]
def cases(G,role,part):
    C=coef(role,part)
    a=Counter();E={};T=Counter()
    for v in G:
        p,x,z=probs(v,'sft');q,y,t=probs(v,'math')
        for i,c in enumerate(C):
            if not c:continue
            u=c*v['orient']
            a['conditional']+=u*(y[i]-x[i]);a['wrong']+=u*(q[i]*y[i]-p[i]*x[i])
            a['other']+=u*(p[i]-q[i])
            a['from_p']+=u*(q[i]-p[i])*x[i]
            a['from_x']+=u*p[i]*(y[i]-x[i])
            a['product']+=u*(q[i]-p[i])*(y[i]-x[i])
            for idx,w,val in [(t[i],u,1-q[i]),(z[i],-u,1-p[i])]:
                assert E.setdefault(idx,val)==val
                T[idx]+=w
    assert abs(a['wrong']-a['from_p']-a['from_x']-a['product'])<1e-10
    assert abs(a['other']-sum(T[k]*v for k,v in E.items()))<1e-10
    a['p_share']=a['from_p']+a['product']/2;a['x_share']=a['from_x']+a['product']/2
    a['free_low']=a['wrong']+sum(min(T[k],0)*v for k,v in E.items())
    a['free_high']=a['wrong']+sum(max(T[k],0)*v for k,v in E.items())
    a['unit']=a['wrong']+a['other'];a['half']=a['wrong']+a['other']/2
    return {k:x/len(G) for k,x in a.items()},T,E
def main():
    H=[];W=[];L=[]
    for l,G in decks().items():
        for arm in ['all','neutral','recall_mass']:
            V=G if arm=='all' else [v for v in G if (v['sft_free'][6]==v['math_free'][6]==-1 if arm=='neutral' else v['sft_ok']*v['math_ok'])]
            for j in (0,1,2):
                for part in ('both','harm','help'):
                    if not V:continue
                    a,t,e=cases(V,j,part)
                    H.append(dict(lang=l,arm=arm,n=len(V),role=j,part=part,**{k:rnd(v) for k,v in a.items()},
                                  crossing=rnd(-a['wrong']/a['other']) if a['other'] else ''))
        for part in ('both','harm','help'):
            # Both comparisons have the same self component. The other roles are distinct.
            g=[cases(G,j,part) for j in [1,2]]
            allowed={}
            for a,t,e in g:
                for k,v in t.items():
                    if v:assert allowed.setdefault(k,sign(v))==sign(v)
            for a,t,e in g:
                assert abs(a['free_low']-a['wrong']-sum(t[k]*v*(allowed.get(k,0)<0) for k,v in e.items())/len(G))<1e-10
            W.append(dict(lang=l,part=part,atoms=len(allowed),first=rnd(g[0][0]['free_low']),second=rnd(g[1][0]['free_low'])))
        for k in ('sft','math'):
            for j in range(7):
                vals=[(p[j],x[j]) for p,x,_ in [probs(v,k) for v in G]]
                L.append(dict(lang=l,model=k,channel=j,mass=rnd(sum(p for p,x in vals)/48),lowest=rnd(min(p for p,x in vals)),
                    conditional=rnd(sum(x for p,x in vals)/48),wrong=rnd(sum(p*x for p,x in vals)/48)))
    emit('pertes',H);emit('libres',W);emit('masses',L)
    for r in H:
        if r['part']=='both' and r['arm']=='all':print(r['lang'],r['role'],r['wrong'],r['unit'],r['x_share'],r['p_share'])
if __name__=='__main__':main()
