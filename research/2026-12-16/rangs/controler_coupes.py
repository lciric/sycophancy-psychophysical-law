"""C199. Replay the losing permutations and their exact integer sums, without refitting."""
from certifier import *
from collections import defaultdict

def identity(row):
    return tuple(str(row[k]) for k in ('model','mode','n','subset','selected','kind','ordered'))

def main():
    H=table('coupes')
    P=defaultdict(list)
    for z in table('preuves'):P[identity(z)].append(z)
    i=excluded=0
    for key,X,Y,t,target,old in data199():
        if key['kind']!='intact':continue
        n=len(X)
        U=np.linalg.svd(X-X.mean(axis=0),full_matrices=False)[0]
        A=np.rint(100000*U.T[:,:,None]*U.T[:,None,:]).astype('int64')
        B=fixed(project(target,7)[0]).astype('int64')
        for ordered in (0,1):
            row=H[i];i+=1
            k=identity(dict(**key,ordered=ordered))
            assert k==identity(row)
            if row['state']!='excluded':
                assert row['state']=='feasible' and k not in P
                continue
            excluded+=1
            score=np.zeros(16,dtype=object);reserve=score.copy()
            count=single=0
            for z in P.pop(k):
                w=int(z['multiplier'])
                assert w>=0
                v=np.fromstring(z['permutation'],sep=' ',dtype=int)
                assert np.array_equal(np.sort(v),np.arange(n))
                moved=v!=np.arange(n)
                assert moved.sum()>=2
                D=B[v][:,v]-B
                g=(A*D).sum(axis=(1,2))
                e=np.abs(A[:,v][:,:,v]-A).sum(axis=(1,2))+np.abs(D).sum()+8*n
                if moved.sum()>2:e+=2*(moved[:,None]|moved[None,:]).sum()
                if ordered:g=g.cumsum();e=e.cumsum()
                if w==0:
                    assert min(g-e)>0
                    single+=1
                    continue
                count+=1
                score+=w*g.astype(object)
                reserve+=w*(g-e).astype(object)
            assert single==int(row['single_stable']) and count==int(row['count'])
            assert min(score)==int(row['margin'])>0
            assert min(reserve)==int(row['reserve']) and int(min(reserve)>0)==int(row['stable'])
    assert not P and i==len(H)==384
    print(excluded,'exclusions verified with their permutation witnesses')
if __name__=='__main__':main()
