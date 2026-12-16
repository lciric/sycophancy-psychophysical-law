"""C198 targeted follow-up. Every pair and every nonconstant interaction. Known factorial labels required."""
from spectre import *
def main(out):
    Z=[]
    for m in ['smol','pythia']:
        for c in read(m)['cases']:
            if c['n']!=7:continue
            Y=np.array([p['sign'] for p in c['paths']])
            X=np.array([p['test']['m'] for p in c['paths']])
            H=transform(Y)
            C=H.T@X/128
            G=H[:,[1<<i for i in range(7)]]@C[[1<<i for i in range(7)]]+C[0]
            E=np.sum(C[1:]**2);ref=sum(defect(X,Y))
            S=[]
            for j in range(1,128):
                if j.bit_count()<2:continue
                V=np.outer(H[:,j],C[j])
                D=defect(X-V,Y)
                F=defect(G+V,Y)
                assert np.max(abs(X-(X-V+V)))<1e-10
                S.append(dict(model=m,mode=c['mode'],order=j.bit_count(),bits='-'.join(str(i) for i in range(7) if j>>i&1),
                       energy=np.sum(C[j]**2)/E,before=ref,after_remove=sum(D),change=ref-sum(D),
                       alone=sum(F),alone03=F[0]+F[3]))
            assert len(S)==120
            Z+=S
            print('by removal',max(S,key=lambda r:r['change']))
            print('by addition',max(S,key=lambda r:r['alone']))
    write('paire',Z,out)
if __name__=='__main__':replay(main,['paire'])
