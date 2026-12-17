"""C216. Independent geometric fits for matched and corrupted views. Never supply the seven bits."""
from source216 import *
from aveugles import predict
def code(B):
    P,reader=predict(B.copy())
    return ''.join(format(sum(int(b)<<i for i,b in enumerate(p)),'02x') for p in P),reader
def decode(s):
    z=list(bytes.fromhex(s))
    assert sorted(z)==list(range(64))
    return z
def main():
    H=[]
    swap=np.r_[1,0,2:64]
    for t,k,V,truth,rows,W in aligned():
        for label,B in [('first',V[:,:8]),('last',V[:,8:]),('even',V[:,[0,1,4,5,8,9,12,13]]),
           ('odd',V[:,[2,3,6,7,10,11,14,15]]),('firstSwap',V[swap,:8]),('lastSwap',V[swap,8:]),
           ('lure',W),('lureA',W[:,:8]),('lureB',W[:,8:])]:
            s,r=code(B)
            decode(s)
            H.append(dict(model=t,face=k,panel=label,method=r,code=s))
        if k%4==1:print(t,k,flush=True)
    emit('lectures',H)
if __name__=='__main__':main()
