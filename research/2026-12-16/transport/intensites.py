"""C211. Uniform robust assignment on a 64-dimensional box. Standard library."""
from pur import *
def partner(i):
    return i^9 if i&9 in (1,8) else i
def box(A,B,r,extent=1,enclose=1):
    # enclose=1 protects every source coefficient within half a lattice unit.
    m=len(A[0]);n=len(A);D=[];f=r.denominator;e=r.numerator
    for i,(a,b) in enumerate(zip(A,B)):
        p=partner(i)
        mid=[u+v for u,v in zip(b,B[p])]
        far=[u+extent*(v-w) for u,v,w in zip(mid,b,B[p])]
        qs=[(q,sum(map(abs,q))) for q in [mid,far]]
        row=[]
        for j,c in enumerate(A):
            d=[u-v for u,v in zip(a,c)]
            g=min(sum(z*v for z,v in zip(d,q))-length*enclose for q,length in qs)
            loss=(sum(map(abs,d))+m*enclose)*2*e
            row.append(g*f-loss)
        D.append(row)
    # Every simple cycle other than a partner swap is a concatenation of these
    # paths. A partner step must be followed by a non-partner step.
    T=[]
    for i in range(n):
        p=partner(i)
        T.append([(k,min(D[i][k],D[i][p]+D[p][k]) if i!=p else D[i][k]) for k in range(n) if k not in [i,p]])
    u=[0]*n
    for turn in range(n):
        change=False
        for i,E in enumerate(T):
            z=u[i]
            for k,v in E:
                if u[k]>z+v-1:u[k]=z+v-1;change=True
        if not change:break
    margin=min(v+u[i]-u[k] for i,W in enumerate(T) for k,v in W)
    return margin,u
def main():
    H=[];W=[];Z=[]
    for z in read('reels'):
        if z['task']!='external':continue
        s=int(z['s']);t=int(z['t']);panel=z['panel']
        key=dict(s=s,t=t,panel=panel)
        feats=list(range(16))
        if panel=='first_win':feats=list(map(int,next(v for v in read('choix') if v['selection']==panel and int(v['side'])==s)['questions'].split()))
        B=scaled([[r[k] for k in feats] for r in banks()[t]['A']])
        A=[list(map(int,d['values'].split())) for d in read('tables') if d['task']=='external' and int(d['s'])==s and d['panel']==panel]
        a=next(d for d in read('rayons') if d['task']=='external' and int(d['s'])==s and d['panel']==panel)
        p,q=map(int,a['cycle'].split());assert partner(p)==q
        r=F(a['integer_radius']);h=F(z['high'])*U
        for i in range(128):
            j=partner(i)
            if i>=j:continue
            u=[x-y for x,y in zip(A[i],A[j])]
            v=[x-y for x,y in zip(B[i],B[j])]
            d=sum(map(abs,u));g=sum(x*y for x,y in zip(u,v));b=sum(map(abs,v))
            e=F(g,2*d)
            assert e>=r and d>len(u) and g>b
            lo=F(g-b,2*(d+len(u)));hi=F(g+b,2*(d-len(u)))
            W.append(dict(**key,i=i,j=j,rounded=str(e/U),low=str(lo/U),high=str(hi/U)))
        for keep,R in [(0,r),(1,h)]:
            v,u=box(A,B,R,enclose=keep)
            if v<=0:
                cut=None
                for denom in (2,4,8,16,32,64,128,256,512,1024,0):
                    bound=R/denom if denom else F(0)
                    alt,y=box(A,B,bound,enclose=keep)
                    if alt>0:cut=denom;v=alt;u=y;R=bound;break
            else:cut=1
            H.append(dict(**key,rounding_box=keep,divisor=cut,threshold=str(R/U),margin=v))
            if v>0:Z.extend(dict(**key,rounding_box=keep,i=i,dual=x) for i,x in enumerate(u))
            print(s,t,panel,keep,cut,v,flush=True)
    write('boite',H);write('arcs',W)
    if Z:write('duaux',Z)
if __name__=='__main__':main()
