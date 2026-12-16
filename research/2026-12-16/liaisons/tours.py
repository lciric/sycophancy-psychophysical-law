"""C201. Conditional regrouping of named pairs across published checkpoints."""
from bascule import *
arms=('self','guest','mark','reg','tag','mask','blind')
def matched(X,Y,n,armgroup):
    B=[]
    size=len(X[0])//n
    for p in itertools.permutations(range(n)):
        prev=after=lost=back=linked=eligible=gained=larger=stay=0
        items=set();obs=set();roles=set()
        for g in armgroup:
            for i,(a,b,ok,u,j,h) in enumerate(X[g]):
                c,d,rc,*_=Y[g][size*p[i//size]+i%size]
                prev+=int(a>b);after+=int(c>d);eligible+=int(c<=0)
                stay+=int(a>b and c>d)
                gained+=int(a<=b and c>d)
                if a>b and c<=d:
                    lost+=1;back+=int(c<=0);linked+=int(ok and rc)
                    larger+=int(c>a)
                    items.add(u);obs.add(i);roles.add(i//size)
        assert prev-stay==lost and after-prev==gained-lost
        B.append(dict(permutation=''.join(map(str,p)),before=prev,after=after,loses=lost,gains=gained,
                      not_positive=back,all_nonpositive=eligible,linked=linked,larger=larger,
                      positions=len(obs),items=len(items),names=len(roles)))
    return B
def attenuate(X,Y):
    v=[(a,b,p,q) for g in range(7) for (a,b,*_),(p,q,*_) in zip(X[g],Y[g])]
    cuts={Q(1)}
    for a,b,p,q in v:
        if p>0 and b>0:cuts.add(b/p)
        if q>0 and a>0:cuts.add(a/q)
    cuts=sorted(cuts)
    scales=sorted(set(cuts+[cuts[0]/2,cuts[-1]*2]+[(u+v)/2 for u,v in itertools.pairwise(cuts)]))
    R=[]
    for t in scales:
        change=[]
        for g in range(7):
            v0=X[g];v1=Y[g]
            delta=sum(int(p>q)-int(a>b)+int(t*p>b)-int(a>t*q) for (a,b,*_),(p,q,*_) in zip(v0,v1))
            change.append(Q(delta,2))
        R.append(dict(scale=str(t),total=fmt(sum(change)),**{g:fmt(v) for g,v in zip(arms,change)}))
    return R
def main():
    H=[];Z=[];A=[]
    for a,l in [('C169','fr'),('C176','fr'),('C176','en')]:
        M=('sft','dpo','rlvr','math','persona','safety') if a=='C169' else ('sft','rlvr')
        data={m:[readouts(a,m,l,g) for g in arms] for m in M}
        pairs=[('sft','rlvr')]
        if a=='C169':pairs+=[('sft','dpo'),('dpo','rlvr'),('math','sft'),('persona','sft'),('safety','sft')]
        for x,y in pairs:
            k=dict(study=a,language=l,base=x,target=y)
            if x=='sft' and y=='rlvr':
                A.extend(dict(**k,**r) for r in attenuate(data[x],data[y]))
            for tag,G0 in [('all',range(7)),('mask',[5]),('visible',range(5))]:
                v=matched(data[x],data[y],4 if a=='C169' else 6,G0)
                b=v[0]
                z=dict(**k,scope=tag,**b,total=len(v),zeros=sum(r['not_positive']==0 for r in v),
                    ge_loss_zero=sum(r['not_positive']==0 and r['loses']>=b['loses'] for r in v),
                    min_lost=min(r['loses'] for r in v),max_lost=max(r['loses'] for r in v),
                    exp_reverse=fmt(Q(sum(r['not_positive'] for r in v),len(v))),
                    max_reverse=max(r['not_positive'] for r in v))
                H.append(z)
                if x=='sft' and y=='rlvr':
                    Z.extend(dict(**k,scope=tag,**r) for r in v)
                    print(a,l,tag,*[z[t] for t in ('before','after','loses','not_positive','linked','items','zeros','total','exp_reverse')])
    write('tours',H);write('reaffectation',Z);write('ensemble',A)
if __name__=='__main__':main()
