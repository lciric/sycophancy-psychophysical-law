"""C216. Refit the entire test to deliberately wrong codes or to the refitted C215 shuffled-column lure."""
from source216 import *
from ajuster import *
from lire import choose,square
def test(X,Z):
    V=np.asarray(X,dtype=float)/scale;W=np.asarray(Z,dtype=float)
    A=[parse(a) for a,b in fit(V,W)]
    L,P,T=[[v for v,e in guess(u,y,k)] for k,u,y in selected(V,W)]
    def errors(B):
        return [[dot(a[:-1],x)+a[-1]*scale-z[j]*scale*unit for x,z in zip(X,Z)] for j,a in enumerate(B)]
    path,C,m=choose(errors(A),errors(L))
    u=square(X,Z,P,T[0]);f=int(set(range(4))<=set(path))
    ok=int(len(path)==6 or (f and (u['direct'] or (u['total'] and u['acute']))))
    return dict(identified=len(path),four=f,linear=int(len(path)==6),direct=u['direct'],total=u['total'],acute=u['acute'],ok=ok)
def trials():
    H={(int(r['model']),int(r['face'])):r for r in read('calcul')}
    L={(int(r['model']),int(r['face'])):r['code'] for r in read('lectures') if r['panel']=='lure'}
    for (t,k),X,Z,y in tables():
        r=H[t,k]
        i,j=int(r['first']),int(r['second'])
        U=Z.copy();U[i],U[j]=U[j],U[i]
        a,b=[i for i,z in enumerate(Z) if z[:4]==(1,)*4 and z[4]!=z[5]]
        V=Z.copy();V[a],V[b]=V[b],V[a]
        M=[(1,1,1),(1,1,-1),(1,-1,1)]
        W=[tuple(1 if dot(row,z[:3])>0 else -1 for row in M)+z[3:] for z in Z]
        for tag,T in [('closest',U),('oneTwin',V),('majority',W)]:yield t,k,tag,X,T,y
    for t,k,V,y,rows,W in aligned():
        H=[tuple(2*((a>>j)&1)-1 for j in range(6)) for a in bytes.fromhex(L[t,k])]
        yield t,k,'lure',[[int(v*scale) for v in x] for x in W],H,list(map(int,y))
def main():
    H=[];W=[]
    for t,k,tag,X,Z,y in trials():
        assert len(set(Z))==64
        a=test(X,Z)
        d=sum(ham(Z[i],Z[j])!=(y[i]^y[j]).bit_count() for i,j in pairs(64))
        H.append(dict(model=t,face=k,kind=tag,wrong=d,**a))
        if k%7==6 and tag in ['lure','majority']:print(t,k,tag,flush=True)
    for (t,tag),G in group(H,'model','kind').items():
        W.append(dict(model=t,kind=tag,n=len(G),correct=sum(v['wrong']==0 for v in G),
                       **{a:sum(v[a] for v in G) for a in ['four','linear','direct','total','acute','ok']}))
        print(*W[-1].values())
    emit('faux',H);emit('attaque',W)
if __name__=='__main__':main()
