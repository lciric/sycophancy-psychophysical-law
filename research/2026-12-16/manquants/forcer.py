"""C212. Where does a role differential cease to be forced by all optimizers?"""
from marges import *
def limits(V):
    # Every node is the role within one designation. Longest simple paths suffice
    # at or above the feasibility radius.
    E={}
    for v in V:
        for i,j in itertools.permutations(range(6),2):
            if v['x'][i]<=v['x'][j]:
                x=v['y'][i]-v['y'][j]
                E[i,j]=max(x,E.get((i,j),x))
    def paths(i,j):
        M={}
        other=[a for a in range(6) if a not in (i,j)]
        for k in range(5):
            for via in itertools.permutations(other,k):
                p=(i,)+via+(j,)
                if all(e in E for e in zip(p,p[1:])):
                    a=sum(E[e] for e in zip(p,p[1:]))
                    M[k+1]=max(a,M.get(k+1,a))
        return M.items()
    r,_,ok=fitjoint(V,1);out=[]
    for j in (1,2):
        contrasts=[]
        for a,b in [(3,j),(j,3)]:
            for n,x in paths(0,a):
                for m,y in paths(j+3,b):contrasts.append((n+m,x+y))
        cut=max([F(x,2*n*U) for n,x in contrasts]+[F(0)])
        low=max((F(x,U)-2*r*n for n,x in contrasts),default=None)
        out.append((cut,low))
    critical=min(q for q,w in out)
    assert (critical>r)==bool(ok)
    return r,critical,out
def display(a):
    return '' if a is None else round(float(a),9)
def main():
    H=[];W=[]
    for lang in ['fr','en']:
        G=[v for v in joint() if (v['source'],v['target'],v['lang'])==('sft','math',lang)]
        for v in G:
            def effect(k,j):
                a=v[k];return F(a[0]-a[3]-a[j]+a[j+3],U)
            x=[effect('x',j) for j in [1,2]];y=[effect('y',j) for j in [1,2]]
            W.append(dict(lang=lang,i=v['i'],j=v['j'],h=v['h'],passed=v['passed'],new=v['new'],
                before_1=display(x[0]),before_2=display(x[1]),after_1=display(y[0]),after_2=display(y[1]),
                gain_1=display(y[0]-x[0]),gain_2=display(y[1]-x[1]),both=int(all(b>a for a,b in zip(x,y)))))
        for scope,V in [('all',G),('control',[v for v in G if v['passed']]),('new',[v for v in G if v['new']])]:
            if not V:continue
            groups=[('none',V)]
            if lang=='fr' and scope!='all':
                groups += [('card'+str(a),V[:a]+V[a+1:]) for a in range(len(V))]
                groups += [('names'+str(b),[v for v in V if v['i']//2!=b]) for b in sorted({v['i']//2 for v in V})]
            for label,R in groups:
                if not R:continue
                r,h,O=limits(R)
                alt=[fitjoint(R,k)[0] for k in range(2,8)]
                H.append(dict(lang=lang,scope=scope,omitted=label,N=len(R),objects=len({z['i'] for z in R}),
                    min_error=display(r),critical=display(h),span=display(max(h-r,0)),forced=int(h>r),
                    forced_at_best_rival=int(h>max(r,min(alt))),forced_at_common=int(h>max([r]+alt)),
                    name=display(alt[1]),guest=display(O[0][1]),marked=display(O[1][1])))
    emit('forces',H);emit('ecarts',W)
    for r in H:
        if r['omitted']=='none' and r['lang']=='fr':print(r)
if __name__=='__main__':main()
