"""C211. Close the triple-panel gap with joint intensity bounds for each partner pair."""
from intensites import *
def verify(A,B,H,lower,upper,rounding):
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
    T=[]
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
                d=min(d,weight(a+x,b,y,c+z,q))
            T[-1].append((k,d))
    V=[0]*128
    for _ in range(128):
        changed=False
        for i,E in enumerate(T):
            z=V[i]
            for k,v in E:
                if V[k]>z+v-1:V[k]=z+v-1;changed=True
        if not changed:break
    return min(d+V[i]-V[k] for i,E in enumerate(T) for k,d in E)>0,V
def main():
    A=[list(map(int,d['values'].split())) for d in read('tables') if d['task']=='external' and d['s']=='0' and d['panel']=='first_win']
    B=scaled([[r[k] for k in (2,9,12)] for r in banks()[1]['A']])
    W=[];Z=[]
    G=[r for r in read('arcs') if r['s']=='0' and r['panel']=='first_win']
    for robust in [1,0]:
        H={int(d[k]):F(d['high' if robust else 'rounded'])*U for d in G for k in ['i','j']}
        R=min(H.values())
        def search(a,b,depth=0):
            ok,v=verify(A,B,H,a,b,robust)
            if ok or depth==4:
                print(robust,float(a/U),float(b/U),ok,flush=True)
                W.append(dict(enclose=robust,low=str(a/U),high=str(b/U),ok=int(ok)))
                if ok:Z.append(dict(enclose=robust,low=str(a/U),high=str(b/U),dual=' '.join(map(str,v))))
                return ok
            middle=(a+b)/2
            return search(a,middle,depth+1) and search(middle,b,depth+1)
        if search(F(0),R):break
    write('intervalles',W)
    if Z:write('certificats',Z)
if __name__=='__main__':main()
