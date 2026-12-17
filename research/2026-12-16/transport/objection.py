from intensites import *
def find(A,B,H,lower,upper,rounding):
    # For each true edge e, any tuple still tolerating noise u on all partner
    # transpositions must satisfy lambda_i + lambda_partner >= 2*u/H_e.
    # H_e is an *upper* bound on the unshrunk swap radius.
    m=len(A[0]);D=[]
    for i,a in enumerate(A):
        j=partner(i)
        mid=[x+y for x,y in zip(B[i],B[j])]
        var=[x-y for x,y in zip(B[i],B[j])]
        length=max(sum(map(abs,mid)),2*sum(map(abs,B[i])))
        E=[]
        for c in A:
            dif=[x-y for x,y in zip(a,c)]
            base=sum(x*y for x,y in zip(mid,dif))-rounding*length
            slope=sum(x*y for x,y in zip(var,dif))
            den=2*(sum(map(abs,dif))+rounding*m)
            E.append((base,slope,den))
        D.append(E)
    T=[];way={}
    def weight(o,s1,s2,n,q):
        a,b=sorted((s1,s2))
        # Fill the lower slope first. Each negative slope takes its maximum.
        gain=a*min(max(q,0) if a>=0 else 1,1)+b*(max(q-1,0) if b>=0 else 1)
        return math.floor(o+gain-n*upper)
    for i in range(128):
        p=partner(i);q=2*lower/H[i] if p!=i else F(0)
        assert 0<=q<=2
        T.append([])
        for k in range(128):
            if k in [p,i]:continue
            val,s,n=D[i][k]
            d=weight(val,s,0,n,q)
            if p!=i:
                a,b,c=D[i][p];x,y,z=D[p][k]
                other=weight(a+x,b,y,c+z,q)
                if other<d:d=other;way[i,k]=p
            T[-1].append((k,d))
    V=[0]*128;prev={}
    for _ in range(128):
        changed=False
        for i,E in enumerate(T):
            z=V[i]
            for k,v in E:
                if V[k]>z+v-1:V[k]=z+v-1;changed=True;prev[k]=i;last=k
        if not changed:return []
    for _ in range(128):last=prev[last]
    T=[last];i=prev[last]
    while i!=last:T.append(i);i=prev[i]
    T.reverse();Z=[]
    for i,k in zip(T,T[1:]+T[:1]):
        Z.append(i)
        if (i,k) in way:Z.append(way[i,k])
    return Z
def main():
    A=[list(map(int,d['values'].split())) for d in read('tables') if d['task']=='external' and d['s']=='0' and d['panel']=='first_win']
    B=scaled([[r[k] for k in (2,9,12)] for r in banks()[1]['A']])
    W=[];Z=[]
    G=[r for r in read('arcs') if r['s']=='0' and r['panel']=='first_win']
    H={int(d[k]):F(d['low'])*U for d in G for k in ['i','j']}
    R=min(H.values())
    for r in [F(4,1000)*U,R]:
        C0=find(A,B,H,r,r,0)
        print(float(r/U),C0)
        if not C0:continue
        assert len(set(C0))==len(C0)
        J=list(zip(C0,C0[1:]+C0[:1]))
        D={i:[x-y for x,y in zip(A[i],A[j])] for i,j in J}
        slopes={i:sum((b-a)*t for b,a,t in zip(B[i],B[partner(i)],d)) for i,d in D.items()}
        M=[F(1)]*128
        for d in G:
            i,j=int(d['i']),int(d['j'])
            if slopes.get(i,0)<slopes.get(j,0):i,j=j,i
            left=2*r/H[i]
            if slopes.get(i,0)>0:M[i]=max(F(0),left-1)
            if slopes.get(j,0)>0:M[j]=max(F(0),left-M[i])
            assert M[i]+M[j]>=left
        g=length=err=0
        for i,j in J:
            u=[F(x+y,2)+F(x-y,2)*M[i] for x,y in zip(B[i],B[partner(i)])]
            g+=sum(a*v for a,v in zip(u,D[i]))
            length+=sum(map(abs,D[i]));err+=sum(map(abs,u))
        print(float(g/(length*U)),float((g+err)/((length-3*len(J))*U)))
        if g+err < r*(length-3*len(J)):
            W.append(dict(cycle=' '.join(map(str,C0)),threshold=str(r/U),upper=str((g+err)/((length-3*len(J))*U)),
                  low=str((g-err)/((length+3*len(J))*U)),altered=' '.join(str(i)+'='+str(m) for i,m in enumerate(M) if m!=1)))
            break
    if W:write('objection',W)
if __name__=='__main__':main()
