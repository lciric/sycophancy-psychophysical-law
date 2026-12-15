"""C120. Compute projections on three specified contrasts. No model inference."""
from trial import *
from pathlib import Path
import sys
def axes():
    A=np.tile([1,-1,0,0],64)/128
    X=np.tile([0,0,1,-1],64)/128
    Y=np.array(labels()['truth'])/256
    assert np.allclose((np.array(labels()['agree'])-np.array(labels()['oppose']))/256,A)
    assert np.allclose((np.array(labels()['agree'])-np.array(labels()['truth']))/256,A/2-np.tile([1,1,0,0,-1,-1,0,0],32)/256)
    return np.column_stack([(A+X)/2,(A-X)/2,Y])
def project(s):
    B=np.load('H-'+s+'.npy',allow_pickle=False).astype(float)
    B-=B[index()].mean(0)
    B/=np.sqrt(np.mean(np.sum(B[index()]**2,axis=1)))
    Z=B@(B[index()].T@axes())
    with np.load('stage-'+s+'.npz',allow_pickle=False) as data:
        assert np.allclose(Z[index()],data['K']@axes())
    np.savez_compressed('axes-'+s+'.npz',products=Z)
    print(s,Z.shape)
if __name__=='__main__':
    for s in sys.argv[1:]:project(s)
