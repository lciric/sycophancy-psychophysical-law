"""One assignment per candidate. Two pools of nine. Refit on permuted data."""
from lecteurs import *
def rules(U,T):
    V=T-T.mean(0)
    Z=mid(U)
    for name,F in [('uniform',Z),('normal',ndtri(Z)),('logistic',logit(Z))]:
        A=F-F.mean(0)
        yield 'both',name,A@V.T
        W=design(A,V,0.)
        for k in ('white','transport'):yield 'kernel',name+'_'+k,A@W[k]@V.T
    for g in (.4,.7,.85,1.15,1.3,1.8):
        A=Z-.5
        yield 'scale','exp_'+str(g),(np.sign(A)*abs(A)**g)@V.T
def main():
    H=[]
    for j in range(9):
        R={}
        for ix,(key,X,Y) in enumerate(samples((36,24))):
            seed=20301+ix*701+j*300101
            U,T,t=real(np.array(X),np.array(Y),seed,j>0)
            a={}
            for g,m,W in rules(U,T):
                s=check(W,t,T);s.pop('aligned')
                a[m]=dict(g=g,**s)
            R[key]=a
        for key in R:
            model,mode,seed,num=key.split('_')
            tune=[k for k in R if k.endswith('36') and k.split('_')[2]!=seed and k.split('_')[0]!=model]
            assert len(tune)==4
            for G in ('kernel','scale'):
                methods=[m for m,r in R[key].items() if r['g'] in ('both',G)]
                assert len(methods)==9
                def loss(m):
                    return (-sum(R[k][m]['state']=='strict' for k in tune),-sum(R[k][m]['hits'] for k in tune),
                            sum(R[k][m]['bits'] for k in tune),m)
                chosen=min(methods,key=loss)
                H.append(dict(bank=key,trial=j,pool=G,method=chosen,**R[key][chosen]))
    for n in ('36','24'):
        for g in ('kernel','scale'):
            T=[]
            for j in range(9):
                a=[r for r in H if r['bank'].endswith(n) and r['trial']==j and r['pool']==g]
                T.append((sum(v['state']=='strict' for v in a),sum(v['hits'] for v in a),sum(v['bits'] for v in a)))
            print(n,g,T[0],max(T[1:]))
    write('egal',H)
if __name__=='__main__':main()
