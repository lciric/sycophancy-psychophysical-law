"""C216. Finite rotations, same name pair across presentations and models, reselect the maximum."""
from base216 import *
import numpy as np
def main():
    H=[];G=read('trois')
    for scope in ['all','common']:
        for metric in ['win','harm','help']:
            C=np.zeros((12,3,3),dtype=np.int16)
            for r in G:
                if scope!='all' and not int(r[scope]):continue
                C[int(r['i'])//2,['sft','rlvr','qwen'].index(r['model']),['self','guest','mark'].index(r['role'])]+=int(r[metric])
            A=3*C-C.sum(2,keepdims=True)
            T=np.zeros((1,3,3),dtype=np.int16)
            for x in A:T=np.concatenate([T+np.roll(x,j,axis=1) for j in range(3)],axis=0)
            assert np.array_equal(T[0],A.sum(0)) and len(T)==3**12
            v=abs(T).max(axis=(1,2))
            for k,name in enumerate(['sft','rlvr','qwen']):
                t=T[0,k,0]
                H.append(dict(scope=scope,metric=metric,model=name,n=len(T),observed=t,
                  fixed=int((abs(T[:,k,0])>=abs(t)).sum()),selected=int((v>=abs(t)).sum()),peak=v[0]))
    emit('permutation216',H)
if __name__=='__main__':main()
