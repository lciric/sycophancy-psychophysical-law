"""C200. Integer test of shared odd powers. A rival is saved for every loss."""
from banques import *
from collections import Counter

def gap(A):
    n=len(A)
    return [[int(A[i][i])-int(A[i][j]) for j in range(n)] for i in range(n)]
def cycle(M,p):
    return sum(M[i][j] for i,j in zip(p,p[1:]+p[:1]))
def negative(M):
    n=len(M);d=[0]*n;b=[None]*n
    for _ in range(n):
        k=None
        for i in range(n):
            for j in range(n):
                if d[j]>d[i]+M[i][j]:
                    d[j]=d[i]+M[i][j];b[j]=i;k=j
        if k is None:return [],d
    for _ in range(n):k=b[k]
    p=[k];j=b[k]
    while j!=k:p.insert(0,j);j=b[j]
    assert cycle(M,p)<0
    return p,None
def outcome(M):
    n=len(M)
    p=next(([i,j] for i in range(n) for j in range(i) if M[i][j]+M[j][i]<0),[])
    if not p:p,_=negative(M)
    if p:return 'beaten',p
    p,_=negative([[n*v-int(i!=j) for j,v in enumerate(r)] for i,r in enumerate(M)])
    return ('tie',p) if p else ('strict',[])
def leading(A,Y):
    n=len(A)
    for i in range(n):
        for j in range(i):
            c=Counter()
            for u,v,r,s in zip(A[i],A[j],Y[i],Y[j]):
                c[abs(u)]+=(r-s)*int(np.sign(u))
                c[abs(v)]-=(r-s)*int(np.sign(v))
            m=sorted([x for x in c if c[x] and x>0],reverse=True)
            if m and c[m[0]]<0:return [i,j]
    return []
def main(out):
    assert outcome([[0,-5,9],[9,0,-5],[-5,9,0]])[0]=='beaten'
    assert outcome([[0,1,-1],[-1,0,-2],[1,2,0]])[0]=='tie'
    rows=[]
    for key,X,Y in samples():
        A,d=exact(X);L=A@Y.T.astype(object)
        v=leading(A,Y)
        grid=(1,3,5,7,9,15,31,63)
        for k in grid:
            C=(A**k)@Y.T.astype(object)
            for mix in (0,1):
                M=gap(C+mix*(d**(k-1))*L)
                z,p=outcome(M)
                rows.append(dict(**key,order=k,plus_linear=mix,status=z,rival=packed(p),large_power_swap=packed(v)))
        if key['n']==36:print(*key.values(),''.join(z['status'][0] for z in rows[-16:]),v,flush=True)
    write('puissances',rows,out)
if __name__=='__main__':run(main,['puissances'])
