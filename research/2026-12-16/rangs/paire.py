"""C199. Post hoc localization on the pair of opposed signs. All 21 pairs are tested identically."""
from degre import *
from itertools import combinations
def main(out):
    rows=[]
    for key,X,Y in grids_read():
        for a,b in combinations(range(7),2):
            pos=np.flatnonzero(Y[:,a]!=Y[:,b])
            F=X[pos]
            labels=Y[pos,a]
            Z=np.delete(Y[pos],[a,b],axis=1)
            for d in range(1,7):
                H=np.column_stack([np.ones(len(Z))]+[Z[:,v].prod(axis=1) for k in range(1,d) for v in combinations(range(5),k)]).astype(int)
                U=np.c_[F,H[:,1:]]
                state,w,p=solve_sign(U,labels)
                assert state!='open'
                if state=='collision':assert len(w)==len(p)
                rows.append(dict(**key,a=a,b=b,degree=d,state=state,
                    support=' '.join(map(str,pos[p])),weights=' '.join(map(str,w))))
                if state=='separator':break
            if d>1 or (a,b)==(0,3):print(*key.values(),a,b,d,state,flush=True)
    write('paire',rows,out)
if __name__=='__main__':replay199(main,['paire'])
