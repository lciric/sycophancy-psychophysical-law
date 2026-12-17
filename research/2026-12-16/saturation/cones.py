"""Sign under all increasing, all odd increasing and all odd saturating concave links."""
from depart import *
def coefs(x,a):
    # All measured margins are dyadic. Keep a common integer unit throughout.
    t=[float(z).as_integer_ratio() for z in x]
    scale=max(b for u,b in t)
    z=[u*(scale//b) for u,b in t]
    assert sum(a)==0
    return scale,z,list(map(int,a))
def classify(v):
    return 'both' if min(v)<0<max(v) else 'pos' if max(v)>0 else 'neg' if min(v)<0 else 'zero'
def criteria(x,a):
    scale,z,b=coefs(x,a)
    # From a common threshold. Positive and negative sides can have any distinct slopes.
    t=sorted(set(z+[0]));r=[sum(v for u,v in zip(z,b) if u>y) for y in t[:-1]]
    s=sorted(set(map(abs,z))|{0})
    o=[sum(v*sg(u) for u,v in zip(z,b) if abs(u)>y) for y in s[:-1]]
    c=list(itertools.accumulate(p*(u-l) for l,u,p in zip(s,s[1:],o)))
    assert all(w==sum(v*max(-y,min(y,u)) for u,v in zip(z,b)) for y,w in zip(s[1:],c))
    base=sum(v*u for v,u in zip(b,z));assert c[-1]==base
    assert sum(w*(u-l) for l,u,w in zip(t,t[1:],r))==base
    # Positive within a class means weakly nonnegative for the closed cone and
    # strictly positive for strictly increasing and strictly concave links.
    k=c.index(min(c));gm=sum(max(0,w)*(u-l) for l,u,w in zip(s,s[1:],o));loss=gm-base
    return dict(inc=classify(r),odd=classify(o),cap=classify(c),
        worst=fmt(min(c)/(4*scale)),cut=fmt(s[k+1]/scale),value=fmt(base/(4*scale)),
        ratio=str(Q(gm,loss)) if loss else 'inf',tail=' '.join(map(str,o)))
def controls():
    # A larger logit gap can shrink under a strictly concave link on the positive half-line.
    assert criteria([10.,8.,1.,0.],[1,-1,-1,1])['cap']=='both'
    # Equal spread with a change of half-line.
    assert criteria([-1,1],[-1,1])['inc']=='pos'
    assert criteria([1,1],[1,-1])['cap']=='zero'
    # [0,2] outweighs [4,5] under any increasing concave transformation, but not freely.
    z=criteria([2,0,5,4],[1,-1,-1,1]);assert z['odd']=='both' and z['cap']=='pos'
    assert criteria([1,-1,0],[1,1,-2])['odd']=='zero'
def main():
    controls()
    T=[];L=[];P=[]
    check=list(csv.DictReader(io.StringIO(verify(old,'produit.csv').decode())))
    for key,x,a in data():
        z=criteria(x,a)
        t,=[t for t in check if all(str(v)==t[k] for k,v in key.items() if k!="truth")]
        assert abs(float(z['value'])-float(t['logit']))<1e-9 and float(z['value'])>0
        assert z['cap'] in ('pos','both') and (float(t['conditional'])>0 or z['cap']=='both')
        if z['inc']=='pos':assert z['odd']=='pos'
        if z['odd']=='pos':assert z['cap']=='pos'
        T.append(dict(**key,**z,cond=int(float(t['conditional'])>0),marg=int(float(t['marginal'])>0)))
    assert len(T)==len(check)==576
    for cols in [('arm',),('arm','campaign','dose'),('arm','campaign','dose','seed')]:
        for k,r in groups(T,*cols):
            a=dict(arm=k['arm'],campaign=k.get('campaign','all'),dose=k.get('dose','all'),seed=k.get('seed','all'))
            cases=[t for t in r if t['cap']=='pos']
            line=dict(**a,n=len(r),**{c:sum(t[c]=='pos' for t in r) for c in ('inc','odd','cap')},
                cond_dn=sum(1-t['cond'] for t in r),marg_dn=sum(1-t['marg'] for t in r),
                protected_marg_dn=sum(1-t['marg'] for t in cases))
            L.append(line)
    # Exact audit of one common odd piecewise-linear link with bounded relative slopes:
    # to reverse one contrast, maximize negative increments first.
    for arm in ['marker','person']:
        S=[r for r in T if r['arm']==arm and r['ratio']!='inf']
        if not S:continue
        for g in ['1.01','1.1','1.5','2','5','10','100']:
            P.append(dict(arm=arm,limit=g,reversible=sum(Q(v['ratio'])<Q(g) for v in S),weak=sum(Q(v['ratio'])==Q(g) for v in S)))
    save('classes',L);save('liens',T,True);save('distorsion',P)
    print(L[:2],flush=True)
if __name__=='__main__':main()
