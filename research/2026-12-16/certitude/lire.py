"""C216. Deterministic identification conditional on fixed readings, and on a twin contrast rule."""
from calcul import *
from seuil import exclude
def choose(E,L):
    choices=[]
    for a,b in zip(E,L):
        pool=[]
        for t in range(21):
            x=[u*(20-t)+t*v for u,v in zip(a,b)]
            m=20*unit*scale
            v=max(map(abs,x));s=dot(x,x)
            limit=max([0]+[d for d in range(1,7) if exclude(d,v,s,m)])
            pool.append((-limit,t,v,s))
        choices.append(min(pool))
    free=set(range(6));path=[]
    while free:
        j=min(free,key=lambda i:(choices[i][0],i))
        if -choices[j][0]<len(free):break
        assert exclude(len(free),*choices[j][2:],m)
        free.remove(j);path.append(j)
    return path,choices,m
def square(X,Z,coef,twins):
    keys=sorted(set(z[:4] for z in Z))
    groups=[[i for i,z in enumerate(Z) if z[:4]==k] for k in keys]
    members=[keys.index(z[:4]) for z in Z]
    R=[];m=unit*scale
    for j,c in enumerate(coef):
        err=[dot(c[:16],x)+c[16+members[i]]*scale-m*(z[4+j] if j<2 else sum(z[4:])//2) for i,(x,z) in enumerate(zip(X,Z))]
        R.append(max(map(abs,err)))
    diffs=[]
    for g in groups:
        a,=[i for i in g if Z[i][4:]==(1,-1)]
        b,=[i for i in g if Z[i][4:]==(-1,1)]
        diffs.append([x-y for x,y in zip(X[a],X[b])])
    sim=[dot(diffs[i],diffs[j]) for i,j in pairs(16)]
    leave=[sum(dot(a,b) for j,b in enumerate(diffs) if j!=i) for i,a in enumerate(diffs)]
    fit=max(abs(dot(d,twins)-m) for d in diffs)
    # Strictly acute angles force all twin signs up to a common reversal.
    return dict(block4=rnd(R[0]/m),block5=rnd(R[1]/m),pooled=rnd(R[2]/m),bad=sum(x<=0 for x in sim),
                leave=sum(x<=0 for x in leave),interpolate=rnd(fit/m),direct=int(2*max(R[:2])<m),
                total=int(4*R[2]<m),acute=int(min(sim)>0))
def estimates():
    C=group(read('autres'),'model','face','kind')
    for t,k,X,Z,y,A,B in proposed():
        L,P,T=[[parse(r['coef']) for r in C[str(t),str(k),kind]] for kind in ('least','square','twins')]
        def errors(A):
            return [[dot(a[:-1],x)+a[-1]*scale-z[j]*scale*unit for x,z in zip(X,Z)] for j,a in enumerate(A)]
        path,choice,m=choose(errors(A),errors(L))
        rec=square(X,Z,P,T[0])
        yield t,k,X,Z,y,A,L,P,T,rec,path,choice,m
def main():
    H=[];W=[];L=[]
    for t,k,X,Z,y,A,A1,P,T,u,path,C,m in estimates():
        first=int(set(range(4))<=set(path))
        clean=int(len(path)==6)
        both=int(clean or (first and u['direct']))
        full=int(both or (first and u['total'] and u['acute']))
        d=sum(ham(Z[i],Z[j])!=(y[i]^y[j]).bit_count() for i,j in pairs(64))
        H.append(dict(model=t,face=k,exact=int(d==0),identified=len(path),path=string(path),four=first,linear=clean,
                      squares=both,with_twins=full,**u))
        for j,(lim,p,v,s) in enumerate(C):
            L.append(dict(model=t,face=k,j=j,grid=p,maxdim=-lim,maximum=rnd(v/m),rms=rnd(math.sqrt(s/64)/m)))
    for (t,),G in group(H,'model').items():
        W.append(dict(model=t,n=len(G),**{u:sum(r[u] for r in G) for u in ['exact','four','linear','squares','with_twins','direct','total','acute']},
                      wrong=sum(r['with_twins']*(1-r['exact']) for r in G)))
        print(*W[-1].values(),flush=True)
    emit('lire',H);emit('lecture',W);emit('axes',L)
if __name__=='__main__':main()
