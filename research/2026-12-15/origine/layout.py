"""Rebuild row-to-source mapping and reconstruct torch CPU permutation in the inference environment."""
from compare_archives import *
import numpy as np,torch,os,csv
from collections import deque
sources=['sft-reused-off-policy','sft-reused-on-policy-8b','wildchat-if','sft-reused-if',
         'wildchat-reused-on-policy-8b','persona-if','ultrafeedback-cleaned-on-policy-8b']
def run():
    keep=np.zeros(271409,dtype=np.uint8)
    keep[np.load('nov0_plain.npy')]=1
    assert keep.sum()==269302
    ids=defaultdict(deque)
    for k in ('taxonomy','persona'):
        for j,(f,i,a,b,s) in enumerate(rows(k)):ids[pair(a,b)].append(j)
    lines=[];counts=Counter()
    for f,i,a,b,s in rows('nov'):
        source=sources.index(s.split('allenai/tulu-3-')[1])
        match=ids[pair(a,b)].popleft() if source in (3,5) else -1
        lines.append([source,keep[len(lines)],match])
        counts[source]+=1
    assert not any(ids.values())
    torch.set_num_threads(1)
    rng=torch.Generator().manual_seed(42)
    n=int(keep.sum())
    r=torch.randperm(n,generator=rng).numpy()
    sh=np.load('nov0_shuffle.npy')
    p=np.load('nov0_plain.npy')
    assert np.array_equal(np.where(keep)[0][r],p)
    assert np.array_equal(np.random.default_rng(42).permutation(len(keep))[keep[np.random.default_rng(42).permutation(len(keep))]>0][r],sh)
    u=np.array(lines,dtype='<i4')
    assert u.shape==(271409,3)
    v=np.concatenate([r.astype('<i4'),np.zeros(len(u)-len(r),dtype='<i4')])
    np.column_stack([u,v]).astype('<i4').tofile('layout.i32')
    print(counts, len(r),np.count_nonzero(np.diff(u[:,0])),flush=True)
if __name__=='__main__':run()
