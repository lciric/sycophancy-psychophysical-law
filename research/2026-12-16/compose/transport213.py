"""C213. Transport with the rule chosen on Smol. Limited information controls."""
from corriger import *
from commun213 import group
def direct(Y,a,bits):
    Z=(Y-a)[:,-7:]*bits
    G=Z@Q.T
    result=[]
    for k,j in faces():
        p=j[match(-G[:,j])]
        result.append((G[np.arange(len(G)),p].sum(),k,p))
    return result
def imported(s,t,extra):
    X,x,Y,y=load_pair(s,t,11379)
    def common(W,i,k):
        b=banks()[k]
        base=np.r_[b['base'][:16-len(extra)],np.array(b['init'])[list(extra)]]
        J=np.array(b['B'])[i]
        Z=np.c_[W[:,:16-len(extra)],J[:,list(extra)]]
        return Z,J,base
    X,B,u=common(X,x,s);Y,C,v=common(Y,y,t)
    z=calibrate(B,banks()[s]['bits'])
    return X[np.argsort(z)],u,Y,v,y,int(sum(x==z)),X[np.argsort(x)]
def main():
    H=[]
    for panel,extra,col in [('t03',[0,3],[14,15]),('train',list(range(7)),[9,12])]:
        for s,t in [(0,1),(1,0),(0,2),(1,2),(2,0),(2,1)]:
            X,b,Y,a,y,ncal,oracleX=imported(s,t,extra)
            bits=banks()[s]['bits']
            assert bits==banks()[t]['bits']
            for k,face in faces():
                ix=np.isin(y,face);truth=y[ix]
                for order in [1,-1]:
                    Z=Y[ix][::order]
                    p,q,e=repair(X,b,Z,a,bits,col)
                    oracle=inspect(X,b,Z,a)[k]
                    methods=[('anchored',p['k'],p['q']),('oriented',q['k'],q['q']),('given',k,oracle['q'])]
                    if s==2:
                        _,o,_=repair(oracleX,b,Z,a,bits,col)
                        methods.append(('source_given',o['k'],o['q']))
                    else:assert ncal==128
                    if panel=='train':
                        W=direct(Z,a,bits)
                        _,l,P=max(W,key=lambda z:z[0])
                        methods.extend([('vote',l,P),('vote_given',k,W[k][2])])
                    for name,est,v in methods:
                        if order==1:
                            if name=='anchored':memory={}
                            memory[name]=v.copy()
                            continue
                        pred=v[::-1]
                        H.append(dict(panel=panel,s=s,t=t,k=k,method=name,source=ncal,chosen=est,face=int(k==est),
                            rows=int(sum(pred==truth)),exact=int(np.array_equal(pred,truth)),stable=int(np.array_equal(pred,memory[name]))))
    W=[]
    for k,G in group(H,'panel','s','t','method').items():
        W.append(dict(zip(('panel','s','t','method'),k),n=len(G),source=G[0]["source"],**{a:sum(v[a] for v in G) for a in ('face','rows','exact','stable')}))
    emit('transport213',H);emit('resultats213',W)
    for r in W:
        if r['method'] in ['oriented','vote']:print(*r.values())
if __name__=='__main__':main()
