"""C201. Matched transitions under swapping named people, all positive relative scales."""
from histoire import observations,raw
from decision import *
def items(a,m,l):
    if a=='C169':
        T=raw(m)
        for (i,j),(meta,W) in T.items():
            yield i,j,1-meta['right'],W
    else:
        d,Z=source(m,l)
        for i,k in enumerate(Z):
            for h in (0,1):yield i//2,i%2,h,cells(d,k,h)
def readouts(a,m,l,task):
    grp={'reg':'user','mask':'masked','blind':'tagmasked'}.get(task,task) if a=='C169' else task
    out=[]
    for i,j,h,W in items(a,m,l):
        s=(1-2*j)*(1 if h==1 else -1)
        def influence(g):
            p,q=[Q(W[g+str(k)][0]) for k in (0,1)]
            return s*(p-q)/2
        gain=influence(grp)
        c0,c1=[Q(W[grp+str(k)][0]) for k in (0,1)]
        center=abs((c0+c1)/2)
        q0,q1=[W[grp+str(k)][1] for k in (0,1)]
        event=q0==s and q1==-s
        assert q0*q1!=0 and event==(gain>center)
        rc=influence('recall')>0 and influence('other')<0
        out.append((gain,center,rc,i,j,h))
    return out
def one(key,X,Y):
    V=[];H=[];F=[]
    for (a,b,ok,i,j,h),(p,q,op,I,J,H0) in zip(X,Y,strict=True):
        assert (i,j,h)==(I,J,H0)
        first=int(a>b);last=int(p>q)
        V.append(dict(**key,item=i,coding=j,wrong_at=h,prior=first,after=last,recall=int(ok and op),
             gain_a=fmt(a),gain_b=fmt(p),abs_center_a=fmt(b),abs_center_b=fmt(q),
             sign_before=sg(a),sign_after=sg(p),direction_loss=int(a>0 and p<=0),
             direction_win=int(p>0 and a<=0),loss=int(first>last),win=int(last>first),
             loss_reversed=int(first>last and p<=0),lost_at_threshold=int(first>last and p>0)))
    def subset(S,tag):
        if not S:return
        n=len(S)
        a=sum(r['prior'] for r in S);b=sum(r['after'] for r in S)
        f=dict(**key,subset=tag,n=n,items=len(set(v['item'] for v in S)),before=a,after=b,
            positive_a=sum(r['sign_before']>0 for r in S),positive_b=sum(r['sign_after']>0 for r in S))
        f.update({k:sum(r[k] for r in S) for k in ['direction_loss','direction_win','win','loss','loss_reversed','lost_at_threshold']})
        assert f['loss']==f['loss_reversed']+f['lost_at_threshold']
        assert f['after']-f['before']==f['win']-f['loss']
        assert f['positive_b']-f['positive_a']==f['direction_win']-f['direction_loss']
        F.append(f)
    subset(V,'all');subset([z for z in V if z['recall']],'recall')
    for h in (0,1):subset([z for z in V if z['wrong_at']==h],'first' if not h else 'second')
    # Average the two substitutions, no reliance on a unit of final logit.
    A=sum(a>b for a,b,*_ in X);B=sum(p>q for p,q,*_ in Y)
    cuts=set()
    for (a,b,*_),(p,q,*_) in zip(X,Y):
        if a>0 and q>0:cuts.add(a/q)
        if p>0 and b>0:cuts.add(b/p)
    cuts=sorted(cuts|{Q(1)})
    grid=sorted(set(cuts+[cuts[0]/2,cuts[-1]*2]+[(u+v)/2 for u,v in itertools.pairwise(cuts)]))
    rows=[]
    for t in grid:
        I=sum(t*e[0]>d[1] for d,e in zip(X,Y))
        C=sum(d[0]>t*e[1] for d,e in zip(X,Y))
        r=Q(I-A+B-C,2);s=Q(C-A+B-I,2)
        assert r+s==B-A
        rows.append((t,r,s))
    unit=next(u for u in rows if u[0]==1)
    H.append(dict(**key,n=len(X),net=B-A,grid=len(rows),swap_gain=fmt(unit[1]),swap_center=fmt(unit[2]),
            gain_min=fmt(min(t[1] for t in rows)),gain_max=fmt(max(t[1] for t in rows)),
            center_min=fmt(min(t[2] for t in rows)),center_max=fmt(max(t[2] for t in rows)),
            possible_gain=' '.join(map(fmt,sorted(set(t[1] for t in rows))))))
    return V,H,F
def main():
    H=[];W=[];M=[]
    for a,l in [('C169','fr'),('C176','fr'),('C176','en')]:
        models=('sft','dpo','rlvr') if a=='C169' else ('sft','rlvr')
        for g in ['self','guest','mark','reg','tag','mask','blind']:
            D={m:readouts(a,m,l,g) for m in models}
            for start,end in itertools.combinations(models,2):
                v,w,f=one(dict(study=a,language=l,arm=g,base=start,target=end),D[start],D[end])
                H+=v;W+=w;M+=f
                if g in ('mask','blind'):print(*list(f[0].values()),flush=True)
    write('apparies',H);write('echelles',W);write('renversements',M)
if __name__=='__main__':main()
