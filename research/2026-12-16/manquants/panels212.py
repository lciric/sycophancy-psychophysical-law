"""C212. All 21 replacement panels and exact refitting under a conditional null."""
from lecteur import *
def code(truth,z,table):
    # For a panel to win it must induce the same label map across all removals.
    if table is None:return
    for i,j in zip(truth,z):
        if j==i:val=0
        elif (i&9) in (1,8) and int(i^j)==9:val=1
        else:return None
        k=(int(i)&118)|1
        if (i&9) in (1,8):
            if k in table and table[k]!=val:return None
            table[k]=val
    return table
def main():
    H=[]
    for s,t in ((0,1),(1,0)):
        for j,k in itertools.combinations(range(7),2):
            B,v,X,Y,x,y=blocks(s,t,(j,k))
            A,u=catalogue(B,v,X)
            assert np.array_equal(u,x)
            # Fit to the five strong signs and take the smallest within-pair separation.
            Z=X[np.argsort(u)]
            T=np.c_[np.ones(128),Q[:,strong]]
            R=Z-T@least(T,Z)
            gap=np.min(np.linalg.norm(R[weak]-R[weak^9],axis=1))
            table={};errors=perfect=rows=0
            for i in I:
                W=Y[y!=i];truth=y[y!=i]
                z=decide(A,W)[0];table=code(truth,z,table)
                errors+=int(sum(truth!=z));perfect+=int(np.array_equal(z,truth));rows+=len(z)
            if table is not None:assert len(table)==32
            mask=None if table is None else sum(table[h]<<i for i,h in enumerate(weak))
            H.append(dict(s=s,t=t,j=j,k=k,source_gap=rnd(gap),lists=128,rows=rows,exact=perfect,errors=errors,
                          mask=mask,selected=0))
            if k==6:print(s,j,perfect,flush=True)
        a=[r for r in H if r['s']==s]
        best=max(a,key=lambda r:r['source_gap']);best['selected']=1
        print(best,[(r['j'],r['k'],r['mask']) for r in a if r['mask'] is not None],flush=True)
    emit('combinaisons',H)
if __name__=='__main__':main()
