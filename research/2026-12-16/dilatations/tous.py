"""On the bank which has only 15 adverse cuts, check all cycles and all corners."""
from coupures import *
from lignes import badcycle
def solve(A,Y,mode):
    k,c=pairs(A,Y,mode)
    L,D,I=selected(A,Y,mode)
    H=np.asarray(score(A,Y),dtype=np.int64)
    F=D[I]*np.diff(L)[I,None,None]
    assert len(I)<=15
    M=masks(len(I))
    n=0
    for b in np.array_split(M,len(M)//64):
        v=(b@F.reshape(len(I),-1)).reshape(-1,len(Y),len(Y))
        while True:
            assert (int(np.max(abs(H)))+int(np.max(abs(v))))*k.numerator*len(Y)<2**62
            T=H[None,:,:]*k.denominator+v*(k.numerator-k.denominator)
            ok=test(T)
            if np.all(ok):break
            cyc=badcycle(T[np.argmin(ok)].tolist())
            w=bounds(A,Y,cyc,mode)
            assert w<k
            k,c=w,cyc;n+=1
    assert bounds(A,Y,c,mode)==k
    return dict(mode=mode,active=len(I),corners=len(M),threshold=str(k),K=fmt(k),cycle=pack(c),improvements=n)
def main():
    key,X,Y=next(z for z in samples() if z[0]=='smol_adam_83_36')
    A,d=dyadic(X)
    H=[]
    for mode in ('common','odd'):
        H.append(dict(bank=key,**solve(A,Y,mode)))
        print(H[-1])
    write('tous',H)
if __name__=='__main__':main()
