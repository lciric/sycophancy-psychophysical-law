"""C212. One-list obstructions for the 0/3 contrast. No test on gradients."""
from opposition import *
def changes():
    row=next(z for z in fetch('opposition') if z['models']=='m01' and z['a']=='0' and z['b']=='3')
    T=[tuple(map(int,t.split('.'))) for t in row['support'].split()]
    assert len({i for i,u,v in T})==len(T)==17
    g=np.zeros(128,dtype=int)
    for i,u,v in T:g[i]=u;g[i^9]=v
    assert g.sum()==16
    yield 'constructed',0,g
    for j in range(1,128):
        b=np.array([int(i&j).bit_count()%2 for i in I])
        assert b.sum()==64
        for e in [0,1]:yield 'parity',2*j+e,b^e
    rng=np.random.default_rng(212070)
    for i in range(256):yield 'random',i,rng.integers(0,2,size=128)
def main():
    H=[]
    Z,T=examples([0,1],0,3)
    for k,j,g in changes():
        D=[Z[m] for m,(i,u,v) in enumerate(T) if g[i]==u and g[i^9]==v]
        assert len(D)==32
        tag,h,w=solve(D)
        H.append(dict(kind=k,j=j,changes=int(sum(g)),cross=int(np.sum(g[weak]!=g[weak^9])),state=tag,
                      optimizer=''.join(map(str,g)),positions=' '.join(map(str,h)),values=' '.join(map(str,w))))
    assert H[0]['state']=='collision'
    emit('unlot',H)
    for k,G in group(H,'kind').items():
        z=[r for r in G if r['state']=='collision']
        print(k,len(z),len(G),[r['j'] for r in z][:12],flush=True)
if __name__=='__main__':main()
