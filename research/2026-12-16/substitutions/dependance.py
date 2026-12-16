"""Audit of the randomization counterfactual. Group by names and coalesce the DPO repeats."""
from base import *
def count(rows,group,n):
    # Evaluate by sparse records with products of truncated polynomials. Integers only.
    T=defaultdict(Counter)
    for r in rows:
        a={};ok=True
        for s in 'xyz':
            v=int(r[s])//group;z=int(r['p'+s])
            if v in a and a[v]!=z:ok=False;break
            a[v]=z
        if ok:T[tuple(sorted(a))][tuple(a[k] for k in sorted(a))]+=1
    F=[]
    for key,c in T.items():
        tab={v:(int(c[v]==0),int(c[v]==1)) for v in itertools.product(range(6),repeat=len(key))}
        F.append((key,tab))
    total=n//group;order=[]
    while any(k for k,a in F):
        options={v for k,a in F for v in k}
        w,u,v=min((len(o),o,-x) for x in options for o in [tuple(sorted(set(t for k,a in F if x in k for t in k)))])
        v=-v;order.append(v)
        arr=(v,)+tuple(k for k in u if k!=v)
        pack=[([arr.index(i) for i in k],d) for k,d in F if v in k]
        G={}
        for seq in itertools.product(range(6),repeat=w-1):
            p=q=0
            for b in range(6):
                a=(b,)+seq;x,y=1,0
                for ii,z in pack:
                    r,s=z[tuple(a[j] for j in ii)]
                    x,y=x*r,x*s+y*r
                p+=x;q+=y
            G[seq]=(p,q)
        F=[r for r in F if v not in r[0]]+[(arr[1:],G)]
    p,q=6**(total-len(order)),0
    for k,H in F:
        x,y=H[()];p,q=p*x,p*y+q*x
    return p,q,6**total
def main():
    H=read('permutations');Z=[]
    ref={r['voice']:r for r in read('exact_leurre') if r['rule']=='search' and r['lot']=='all'}
    for drop in (0,1):
        for names in (0,1):
            for voice in ('any','self'):
                p,q,n=1,0,1
                for lot in ['fr','en','cards']:
                    r=[a for a in H if (a['sample'] if a['sample'] in ('fr','en') else 'cards')==lot and
                        (voice=='any' or a['voice']==voice) and not (drop and a['sample']=='sft-dpo' and a['model']=='bb')]
                    x,y,s=count(r,(4 if lot=='cards' else 2) if names else 1,16 if lot=='cards' else 12)
                    p,q,n=p*x,p*y+q*x,n*s
                if not drop and not names:assert (p,q,n)==tuple(int(ref[voice][k]) for k in ['zero','one','total'])
                Z.append(dict(coalesce=drop,names=names,voice=voice,zero=p,one=q,total=n,ge2=fmt(Q(n-p-q,n))))
                print(drop,names,voice,Z[-1]['ge2'])
    write('dependance',Z)
if __name__=='__main__':main()
