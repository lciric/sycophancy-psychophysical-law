"""C211. Pair orientation, one anonymous network and all competing causes."""
from registre import *
from intervenir import cases
from collections import Counter
def source():
    M={};count=Counter()
    for key,X in cases():
        src=key['experiment'];seed=key['seed'];dose=key['dose']
        a=key['person'],key['mark'],key['order'],int(key['item']%2)
        b=(src,dose,seed,a);n=count[b];count[b]+=1
        g=M.setdefault((src,dose),{}).setdefault(seed,{})
        for i in range(4):
            q=(*a,n,i)
            assert q not in g
            g[q]={k:m['m'][i] for k,m in X.items()}
    for (src,dose),z in M.items():
        assert len(z)==2
        for s,t in itertools.permutations(sorted(z)):
            assert set(z[s])==set(z[t])
            J=sorted(z[s])
            yield dict(experiment=src,dose=dose,first=s,second=t),J,[z[s][a] for a in J],[z[t][a] for a in J]
def ordered(u):
    v=sorted(u,key=u.get);return tuple(v),min(u[j]-u[i] for i,j in zip(v,v[1:]))
def contrast(X,i,j):return {k:x-X[j][k] for k,x in X[i].items()}
def decide(A,B,keys,mode):
    a,b=(A['base'],B['base']) if mode=='base' else (0,0)
    d=[]
    for k in keys:
        v=sorted((abs(B[k]-b-(A[q]-a)),q) for q in keys)
        d.append(int(v[0][1]==k and v[0][0]<v[1][0]))
    return sum(d)
def main():
    # If two arms are strictly ordered, any third admits one replacement.
    for q in (-1,0,1,2,3):assert (q>0)+(2>q)>=1
    R=[];H=[];F=[]
    for d,keys,A,B in source():
        arms=[k for k in A[0] if k!='base'];P='person';M='marker'
        chosen={};ok=n=tie=exact=0
        for i,j in itertools.combinations(range(len(keys)),2):
            x=contrast(A,i,j);y=contrast(B,i,j)
            a=x[P]-x[M];b=y[P]-y[M]
            u,g=ordered({k:x[k] for k in arms});v,h=ordered({k:y[k] for k in arms})
            n+=1;ok+=int(a*b>0);tie+=int(a*b==0);exact+=int(u==v and g>0 and h>0)
            for name,priority in [('first',int((i,j)==(1,2))),('gap',abs(a)),('all',g)]:
                if name not in chosen or priority>chosen[name][0]:chosen[name]=(priority,i,j)
        H.append(dict(**d,n=n,paired=ok,ties=tie,full=exact,arms=len(arms)))
        for method,(_,i,j) in chosen.items():
            x=contrast(A,i,j);y=contrast(B,i,j)
            z=sign(x[P]-x[M]);correct=z*sign(y[P]-y[M])
            u,g=ordered({k:x[k] for k in arms});v,h=ordered({k:y[k] for k in arms})
            row=dict(**d,method=method,i=i,j=j,arms=len(arms),orientation=correct,order=int(u==v and min(g,h)>0),
              training=' '.join(u),held=' '.join(v),gap1=g,gap2=h)
            for mode in ('raw','base'):
                row[mode+'_two']=decide(x,y,[P,M],mode)
                row[mode+'_full']=decide(x,y,arms,mode)
            R.append(row)
            for arm in [k for k in arms if k not in [P,M]]:
                a=z*sign(y[arm]-y[M]);b=z*sign(y[P]-y[arm])
                if correct==1:assert a>0 or b>0
                F.append(dict(**d,method=method,arm=arm,replace_person=a,replace_marker=b))
    assert sum(r['orientation'] for r in R if r['method']=='gap')==12
    write('bras',R);write('comparaisons',H);write('remplacements',F)
    for k in ('first','gap','all'):
        G=[r for r in R if r['method']==k]
        print(k,[sum(r[j] for r in G) for j in ('orientation','raw_two','base_two','raw_full','base_full','arms','order')])
if __name__=='__main__':main()
