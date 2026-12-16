"""Separate changes of threshold, changes of rank and exclusive errors on the actual ablations."""
from tulu import *
from itertools import permutations
def raw():
    D=defaultdict(lambda:defaultdict(dict))
    for k,i,j,h,v,z,ids in campaigns():
        T=1-2*j
        idx=[w+str(H) for H in (h,1-h) for w in ('self','guest','mark')]+['neutral']
        u=[int(decision(z,ids,w)==-T) for w in idx]
        m=[-T*z['m'][ids[w]] for w in idx]
        assert all((a>0)==b and a!=0 for a,b in zip(m,u))
        D[k][i,h,j][v]=u,m
    return D
def nested(rows):
    # The sorting of versions is common to all arms. Each column has a single change of value.
    def cost(p):
        r=0;z=''
        for col in zip(*(rows[j] for j in p)):
            c,t=min((sum(int(u!=(i>=t)) for i,u in enumerate(col)),t) for t in range(len(p)+1))
            r+=c;z+=str(t)
        return r,''.join(p),z
    return min(cost(q) for q in permutations(rows))
def threshold(a,y):
    # Higher values favor the false option.
    return min((sum((x>=q)!=b for x,b in zip(a,y)),q) for q in [*a,max(a)+1])
def dominates(a):
    # Vote is false in slots 0,..2, correct in slots 3,..5.
    return [int(all(a[j]>a[k] and a[j+3]<a[k+3] for k in range(3) if j!=k)) for j in range(3)]
def main():
    H=extract();R=[];E=[];T=[];W=[];L=[]
    assert nested({'x':[0,1],'y':[1,0]})[0]==1
    assert nested({'x':[1,0],'y':[0,0],'z':[1,1]})[0]==0
    for b,U in raw().items():
        by=rec(H,b)
        for t in (3,7):
            for point,r in U.items():
                i,h,j=point
                u,v={k:a[:t] for k,(a,c) in r.items()},{k:c[:t] for k,(a,c) in r.items()}
                fixes,order,values=nested(u)
                pm,order2,values2=nested({k:u[k] for k in 'PM'})
                eq,alpha=threshold(v['P'],u['M'])
                alt,beta=threshold(v['M'],u['P'])
                p=by[point]['P'];m=by[point]['M']
                c=int(p['specific']==1 and m['specific']==0)
                bad=[(k,l) for k in range(t) for l in range(t) if u['P'][k]>u['M'][k] and u['P'][l]<u['M'][l]]
                assert bool(pm)==bool(bad)
                R.append(dict(bank=b,n=t,i=i,h=h,j=j,case=c,pm=pm,order2=order2,values2=values2,
                    fixes=fixes,order=order,values=values,from_P=eq,from_M=alt,
                    opposed='' if not bad else code(bad[0]),**{k:code(u[k]) for k in 'PMF'}))
            for g in ('all','case'):
                a=[r for r in R if r['bank']==b and r['n']==t and (g=='all' or r['case'])]
                if not a:continue
                q=dict(bank=b,n=t,scope=g,size=len(a))
                for m in ['pm','fixes','from_P','from_M']:
                    q[m]=sum(r[m]>0 for r in a);q[m+'_edits']=sum(r[m] for r in a)
                E.append(q)
                if t==7:print('nested',q)
        for point,r in U.items():
            i,h,j=point
            dom={k:dominates(r[k][1]) for k in 'PMF'}
            W.append(dict(bank=b,i=i,h=h,j=j,**{v:code(dom[v]) for v in dom}))
        for label,V in views(by):
            if label not in ('all','both_codes','object'):continue
            for g in range(3):
                def results(k):
                    return [int(all(dominates(U[id][k][1])[g] for id in ids)) for ids in V]
                a,m,f=map(results,'PMF')
                valid=[all(by[id][k]['recall']=='1111' and by[id][k]['neutral']==1 for k in 'PM' for id in ids) for ids in V]
                T.append(dict(bank=b,view=label,g=g,n=len(V),P=sum(a),M=sum(m),F=sum(f),
                    p_only=sum(x>y for x,y in zip(a,m)),m_only=sum(x<y for x,y in zip(a,m)),eligible=sum(valid),
                    valid_p_only=sum(x>y and e for x,y,e in zip(a,m,valid)),valid_m_only=sum(x<y and e for x,y,e in zip(a,m,valid))))
        for a,b1 in [('P','M'),('P','F'),('M','F')]:
            for grant in ('self_guest','self_mark','guest_mark'):
                j,k=[['self','guest','mark'].index(name) for name in grant.split('_')]
                tab=Counter()
                for point,t in U.items():
                    def sign(v):
                        h=t[v][1]
                        return int(h[j]>h[k] and h[j+3]<h[k+3])-int(h[j]<h[k] and h[j+3]>h[k+3])
                    tab[sign(a),sign(b1)]+=1
                L.append(dict(bank=b,x=a,y=b1,compare=grant,n=len(U),same=sum(tab[r,r] for r in (-1,1)),
                    pos_to_neg=tab[1,-1],neg_to_pos=tab[-1,1],no_rank=sum(v for t,v in tab.items() if not all(t))))
    write('emboitements',R);write('exceptions',E);write('rangs',T);write('positions',W);write('opposes',L)
if __name__=='__main__':main()
