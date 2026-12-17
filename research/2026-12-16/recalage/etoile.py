"""C217. Certify the neighbours of a single origin. Complete the cube without knowing any weights."""
from base217 import *
from functools import lru_cache
def compatible(X,M,r,p,q):
    lim=int(4*r)
    def ok(i,j,a,b):
        for t,u,v,w in zip(X[i],X[j],X[a],X[b]):
            if abs(t-u-v+w)>lim:return False
        return (q*signed(ip(M,i,j,a,b))>=p*ip(M,i,j,i,j)*ip(M,a,b,a,b) and
                q*signed(ip(M,i,a,j,b))>=p*ip(M,i,a,i,a)*ip(M,j,b,j,b))
    return ok
def support(a,b,ok):
    vertices=[i for i in range(64) if i not in (a,b)]
    for i in vertices:
        if not any(j!=i and (ok(a,b,i,j) or ok(a,b,j,i)) for j in vertices):return False
    return True
def neighbours(a,ok):
    return [b for b in range(64) if a!=b and support(a,b,ok)]
def setup(order):
    T=[];prev=[];D=defaultdict(list)
    for z in order:
        todo=[]
        for x in prev:
            d=(z&~x,x&~z)
            todo.extend((x,a,b) for a,b in D[d])
            D[d].append((z,x));D[d[::-1]].append((x,z))
        T.append(todo)
        prev.append(z)
    return T
def finish(a,C,ok,budget=50000):
    assert len(set(C+[a]))==7
    V=[-1]*64;V[0]=a
    for j,u in enumerate(C):V[1<<j]=u
    order=sorted(range(64),key=lambda j:(j.bit_count(),j))
    T=setup(order)
    assert not any(T[:7]) and all(T[7:])
    assert sum(map(len,T))==9632
    used=sum(1<<u for u in C+[a]);nodes=0;answers=[];trimmed=False
    def dfs(n,U):
        nonlocal nodes,trimmed
        nodes+=1
        if n==64:answers.append(tuple(V));return
        if nodes>budget:trimmed=True;return
        z=order[n]
        for c in bits(U):
            for x,i,j in T[n]:
                if not ok(c,V[x],V[i],V[j]):break
            else:
                V[z]=c
                dfs(n+1,U^(1<<c))
                if trimmed or len(answers)>1:return
    dfs(7,((1<<64)-1)^used)
    return answers,nodes,trimmed
def main():
    H=[]
    for t,k,X,Z,y,r,M,P,p,q in cases():
        if t!=0:break
        if k not in [1,2,4,7]:continue
        origin={1:3,2:16,4:43,7:40}[k]
        ok=compatible(X,M,r,p,q)
        N=neighbours(origin,ok);print('root',k,origin,N,flush=True)
        assert len(N)==6
        A,n,cut=finish(origin,N,ok)
        print(k,n,len(A),cut,flush=True)
        if not cut:assert A
        exact=int(len(A)==1 and not cut)
        if exact:
            u=A[0]
            assert all((i^j).bit_count()==sum(a!=b for a,b in zip(Z[u[i]],Z[u[j]])) for i,j in pairs(64))
        H.append(dict(model=t,face=k,root=origin,neighbors=string(N),nodes=n,solutions=len(A),stop=int(cut),unique=exact))
    emit('etoile',H)
if __name__=='__main__':main()
