"""C209. Simultaneous test of every nonnegative gain on SFT plus a role-blind shift."""
from matrice import *
from axes import make,loss,dot
def exact_matrices(X,Y):
    H=[]
    for x,y in zip(X,Y):
        assert [x[k] for k in ['i','j','h','place','lang','cue']]==[y[k] for k in ['i','j','h','place','lang','cue']]
        r=dict(y)
        for k in roles:
            t=k+'x'
            r[t]=y[t]-x[t]
            assert F(r[t])==F(y[t])-F(x[t])
        H.append(r)
    return list(map(evidence,[Y,X,H]))
def control(E,pos,blocks):
    def one(f):
        M,n=f(pos,blocks=blocks)
        return tuple(F(x,n) for x in sumv(M))
    a,c,r=map(one,E)
    return [a,mul(vec(vec(r,a),c),F(1,2)),c]
def mid(a,b):return mul(sumv([a,b]),F(1,2))
def cert(A,conic):
    good=cone if conic else pd
    work=[(A,F(0),F(1),0)];n=0;deep=0
    while work:
        (a,b,c),i,j,k=work.pop(0)
        n+=1;deep=max(k,deep)
        if all(map(good,[a,b,c])):continue
        d=mid(a,b);e=mid(b,c);f=mid(d,e);s=(i+j)/2
        for g,t in [(a,i),(c,j),(f,s)]:
            if good(g):continue
            if conic:
                u=pressure(g)[0];v=1-u
            elif g[0]<=0:u,v=1,0
            else:u,v=-g[1]/g[0],1
            q=form(g,u,v)
            assert q<=0
            return dict(ok=0,steps=n,depth=deep,gain=str(t/(1-t)) if t<1 else 'infinity',
                        u=str(u),v=str(v),value=float(q))
        assert k<30
        work.extend([([a,d,f],i,s,k+1),([f,e,c],s,j,k+1)])
    return dict(ok=1,steps=n,depth=deep,gain='',u='',v='',value='')
def fit(X,Y,pos,details):
    # The per-cell version uses paired source and final data on all languages of the training blocks.
    def key(r):
        return tuple(r[k] for k in (['place','lang','cue','j','h'] if details else []))
    def ctr(r):
        A=[r[k+'x'] for k in roles]
        return [v-mean(A) for v in A]
    sl=[];err=0;raw=0;D=[];Q=[]
    for b in range(6):
        G={}
        for x,y in zip(X,Y):
            if y['place'] not in pos or y['b']==b:continue
            g=G.setdefault(key(y),[0,0])
            u,v=ctr(x),ctr(y)
            g[0]+=dot(u,u);g[1]+=dot(u,v)
        B={k:max(0,a/d) for k,(d,a) in G.items()};sl.extend(B.values());R=[]
        for x,y in zip(X,Y):
            if y['place'] not in pos:continue
            z=dict(y)
            for k in roles:
                v=k+'x';z[v]=y[v]-B[key(y)]*x[v]
            if y['b']==b:
                raw+=dot(ctr(y),ctr(y));err+=dot(ctr(z),ctr(z))
            R.append(z)
        # Hold the test pair out of all slopes used in this fold, even those
        # applied to the other five pairs. Average losses, never merge positions.
        scores=[]
        for place in pos:
            V=make([r for r in R if r['place']==place],'margin')
            ref=[list(map(mean,zip(*(V[j][i] for j in range(6) if j!=b)))) for i in range(4)]
            for i in range(4):
                one=vec(V[b][i],ref[i^1]);two=vec(V[b][i],ref[i^2])
                scores.append(dot(two,two)-dot(one,one))
        D.append([mean(scores[i::4]) for i in range(4)])
        Q.append(mean(scores))
    d,p=list(map(mean,zip(*D))),Q
    return dict(min_slope=rnd(min(sl)),max_slope=rnd(max(sl)),r2=rnd(1-err/raw),
                advantage=rnd(mean(d)),blocks=sum(r>0 for r in p),wins=sum(r>0 for r in d))
def main():
    # Positive endpoint effects alone do not ensure a positive residual.
    assert cert([(1,0,1),(-2,0,-2),(1,0,1)],True)['ok']==0
    assert cert([(1,0,1),(-.5,0,-.5),(1,0,1)],False)['ok']==1
    R=list(read())
    X,Y=([r for r in R if r['lot']=='cross' and r['model']==m] for m in ['sft','rlvr'])
    E=exact_matrices(X,Y)
    M=[];T=[];P=[]
    for pos in [['early'],['late'],['early','late']]:
        p=pos[0] if len(pos)==1 else 'both'
        for b in [-1,0,1,2,3,4,5]:
            A=control(E,pos,[k for k in range(6) if k!=b])
            for i,V in enumerate(A):
                M.append(dict(position=p,omitted=b,index=i,a=str(V[0]),b=str(V[1]),c=str(V[2])))
            for cone_only in [True,False]:
                T.append(dict(position=p,omitted=b,kind='user' if cone_only else 'all',**cert(A,cone_only)))
        for details in both:P.append(dict(position=p,cell=details,**fit(X,Y,pos,details)))
    write('coefficients',M);write('continuum',T);write('ajustements',P)
    print([x for x in T if x['omitted']==-1]);print(P)
if __name__=='__main__':main()
