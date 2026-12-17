"""C210. Coarsening, known counts and sharp accounting of exclusive errors."""
from isotone import *
def classify(x,y,k=0):
    # Both vectors are signed toward the wrong letter.
    assert len(x)==len(y)==3 and all(t!=0 for t in x+y)
    letters=[sign(t) for t in x];out=[sign(t) for t in y]
    A,B,C=[opt(a,b,0,0) for a,b in [(x,y),(x,out),(letters,out)]]
    assert set(B[1])<=set(A[1]) and set(B[1])<=set(C[1])
    cost=lambda t:t[0][0].bit_count()
    lo=lambda t:int(all((m>>k)&1 for m in t[0]))
    hi=lambda t:int(any((m>>k)&1 for m in t[0]))
    def event(a):return int(a[k]>0 and sum(t>0 for t in a)==1)
    def dominant(a):return a[k]-max(t for i,t in enumerate(a) if k!=i)
    u=event(x);v=event(y)
    assert not v or ((dominant(x)<=0)==bool(B[1]))
    a=dominant(x);b=dominant(y)
    return dict(pre=u,post=v,appears=int(v and not u),lost=int(u and not v),top=int(a>0),
              known=int(v and not u and a>0),no_rank=int(v and not u and a<=0),
              reverse=int(v and not u and a<-.2 and b>.2),recognizable=int(v and not u and a>.2),
              flips=int(v and not u and x[k]<0),pure_flip=int(v and not u and max(x)<0),
              unchanged=int(v and not u and x[k]>0),multiple=int(v and not u and sum(t>0 for t in x)>1),
              top_loss=int(u and not v and b<=0),kept_top=int(u and not v and b>0),
              clr=lo(A),mix=lo(B),binary=lo(C),extra=int(lo(C) and not lo(B)),maybe=hi(B),
              mix_possible=int(not B[1]),binary_possible=int(not C[1]),
              logical_ties=len(C[1])-len(B[1]),mix_cost=cost(B),binary_cost=cost(C),
              lost_letter=int(v and not u and lo(C) and not lo(B)),hits=int(v and a>0))
def main():
    fake=classify([-.1,-3,-5],[1,-.5,-4])
    assert fake['known'] and fake['binary'] and not fake['mix']
    assert classify([-2,-1,-3],[1,-2,-1])['no_rank']
    assert classify([-2,-1,-.5],[1,-2,-1])['mix']
    R=[];H=[];G=[];S=[]
    for d,a,b in reads():
        x,y=values(a,b,'three')
        assert [sign(t) for t in x]==[a[k] for k in roles] and [sign(t) for t in y]==[b[k] for k in roles]
        for k,r in enumerate(roles):
            m=classify(x,y,k)
            R.append(dict(**d,role=r,**m))
            if k==0 and (m['appears'] or m['lost']):
                H.append(dict(**d,pre=m['pre'],post=m['post'],sft_top=m['top'],base=x[0],g=x[1],m=x[2],
                              end=y[0],final_g=y[1],final_m=y[2],forced_binary=m['binary'],forced_mixed=m['mix']))
    for (lot,r),g in group(R,'lot','role').items():
        for gate in ['all','start','recall','strict']:
            q=[v for v in g if gate=='all' or (v['neutral'] and (gate=='start' or v['recall'] and (gate=='recall' or v['mass_ok'])))]
            def summarize(t):
                return dict(lot=lot,role=r,gate=gate,N=len(t),**{k:sum(v[k] for v in t) for k in m},
                        parcels=len(set(v['i'] for v in t if v['appears'])),forced_parcels=len(set(v['i'] for v in t if v['no_rank'])))
            G.append(summarize(q))
            if r=='self' and gate in ('all','recall'):
                for (l,c,p),u in group(q,'body','cue','place').items():
                    S.append(dict(body=l,cue=c,place=p,**summarize(u)))
    write('mouvements',G);write('conditions',S);write('changements',H)
    for r in G:
        if r['gate']=='all' and r['role']=='self':print(r)
if __name__=='__main__':main()
