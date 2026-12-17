"""C209. Post-selection audit on the same archived source edition."""
from commun import *
from axes import vector,sub,dot,make,loss,roll
def archive():
    R,S,*_=data();W=[]
    for lot in ['rep','cross']:
        A={m:json.loads(checked('mesures/'+lot+'-'+m+'.json')) for m in models}
        for m in models:
            x=A[m]['rows'];y=A['sft']['rows']
            same=lambda a,b:a['i']==b['i'] and a['j']==b['j'] and a['arms']==b['arms']
            assert len(x)==len(y) and all(same(a,b) for a,b in zip(x,y))
            k=sum(a['sha']==b['sha'] for a,b in zip(x,y))
            if m=='rlvr':assert k==len(x)
            n=sum(len(a['m']) for a in x)
            assert n==next(r['prompts'] for r in S if r['model']==m and r['lot']==lot)
            W.append(dict(lot=lot,model=m,expected=48 if lot=='rep' else 24,observed=len(x),sequences=n,matching_sha_sft=k,
                 same_margin_sft=sum(t==u for a,b in zip(x,y) for t,u in zip(a['m'],b['m'])),
                 same_token_sft=sum(t==u for a,b in zip(x,y) for t,u in zip(a['u'],b['u'])),
                 absent=sum(t not in A[m]['ids'] for a in x for t in a['u'])))
    write('edition',W)
def fake():
    pairs=set()
    for m,b,c,i in [(0,1,0,0),(0,1,0,2),(4,0,1,0),(0,0,1,0)]:
        def y(x,z):return m+x*b+z*c+x*z*i
        t=list(itertools.product([-1,1],repeat=2))
        u=mean((y(x,z)-y(x,-z))**2 for x,z in t)
        v=mean((y(x,z)-y(-x,z))**2 for x,z in t)
        w=mean(y(x,z)**2 for x,z in t)
        pairs.add((u<v,u<w))
    assert len(pairs)==4
def risk(g,k):
    V=make(g,k)
    def ref(i,L):
        return list(map(mean,zip(*(V[j][i] for j in L))))
    U=[0.]*5;den=0
    for b in range(6):
        T=[j for j in range(6) if j!=b]
        for c in range(4):
            pred=[]
            for idx in [c^1,c^2]:
                p=ref(idx,T)
                # Select shrinkage on the same source only, using inner name-block splits.
                num=ss=0.
                for j in T:
                    s=ref(idx,[a for a in T if a!=j])
                    num+=dot(s,V[j][idx]);ss+=dot(s,s)
                alpha=max(0,min(1,num/ss)) if ss else 0
                pred.extend([p,[x*alpha for x in p]])
            estimates=[[0]*len(pred[0])]+pred
            for i in [b*2,b*2+1]:
                Z=[r for r in g if r['i']==i and 2*int(r['lang']=='en')+int(r['cue']=='en')==c]
                assert len(Z)==4 and [(t['j'],t['h']) for t in Z]==list(itertools.product(both,repeat=2))
                x=[a for r in Z for a in vector(r,k)]
                den+=1
                for j,v in enumerate(estimates):
                    d=sub(x,v);U[j]+=dot(d,d)
    assert den==48
    assert abs((U[3]-U[1])/den-mean(loss(V)[0]))<1e-8
    return [v/den for v in U]
def fixed(V):
    scores=[]
    for b in range(6):
        ref=[list(map(mean,zip(*(V[j][i] for j in range(6) if j!=b)))) for i in range(4)]
        u=[]
        for j in [0,1]:
            e=[]
            for i in range(4):
                x=V[b][3-i if j and i in (1,2) else i]
                d=sub(x,ref[i^1]);z=sub(x,ref[i^2]);e.append(dot(z,z)-dot(d,d))
            u.append(mean(e))
        scores.append(u)
    ts=[mean(a[s] for a,s in zip(scores,S)) for S in itertools.product(both,repeat=6)]
    assert abs(ts[0]-mean(loss(V)[0]))<1e-8
    return sum(t>=ts[0]-1e-10 for t in ts)
def main():
    fake();archive();Z=[]
    G=[r for r in read() if r['lot']=='cross']
    for (m,p),g in group(G,'model','place').items():
        for k in ['margin','prob','mass','token']:
            V=make(g,k)
            x,a,s,b,t=risk(g,k)
            Z.append(dict(model=m,position=p,metric=k,blind=rnd(x),body=rnd(a),body_fit=rnd(s),
                          cue=rnd(b),cue_fit=rnd(t),gain=rnd(b-a),over_blind=rnd(x-a),
                          gain_fit=rnd(t-s),permuted_fixed=fixed(V)))
    write('risques',Z)
    print([x for x in Z if x['metric']=='margin'])
if __name__=='__main__':main()
