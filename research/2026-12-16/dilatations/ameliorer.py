"""Cross-regime scoring, fixed rank readers, alternating recovery, nested selection and null refitting."""
from lecteurs import *
def normalized(x):
    return x/np.linalg.norm(x,axis=1,keepdims=True)
def score_rows(U,T):
    A=mid(U.T).T
    V=np.c_[U,np.zeros(len(U))]
    S=mid(V.T).T
    Z=np.sign(U)*mid(abs(U).T).T
    for name,F in [('norm',normalized(U)),('signorder',S[:,:-1]-S[:,[-1]]),('roworder',A-.5),('oddorder',Z)]:
        yield name,F@T.T
def rearrange(F,R):
    # Assign the tentative empirical values in observed order with mean at tied measured levels.
    q=R.argsort(0,kind='stable')
    Z=np.empty_like(F);np.put_along_axis(Z,q,np.sort(F,axis=0),axis=0)
    for k in range(R.shape[1]):
        u,c=np.unique(R[:,k],return_counts=True)
        for t in u[c>1]:
            m=R[:,k]==t;Z[m,k]=Z[m,k].mean()
    return Z
def candidate(A,V,method):
    G=A@V.T
    if method=='direct':return G
    if method.startswith('step'):
        f=float(method.split('_')[-1])
        W=design(A,V,0.)['transport']
        P=A@W@V.T
        return (1-f)*G+f*P*np.linalg.norm(G)/np.linalg.norm(P)
    raise ValueError(method)
def alternatives(U,T):
    V=T-T.mean(0)
    Z=mid(U)
    for family,F in [('uniform',Z),('normal',ndtri(Z)),('logistic',logit(Z))]:
        A=F-F.mean(0)
        G=A@V.T
        yield family+'_direct',G
        for f in (.1,.25,.5):
            yield family+'_step'+str(f),candidate(A,V,'step_'+str(f))
        M=A;P=G
        for it in range(1,13):
            w=linear_sum_assignment(-P)[1]
            L=V[w]
            B=L@np.linalg.lstsq(L,M,rcond=None)[0]
            Q1=rearrange(B,A)
            M=.1*A+.9*Q1
            P=M@V.T
            if it in (1,4,12):yield family+'_iter'+str(it),P
    for gamma in (.4,.7,1.3,1.8):
        D=2*Z-1
        yield 'power'+str(gamma),(np.sign(D)*abs(D)**gamma)@V.T
def score_case2(X,Y,seed,noise):
    U,T,target=real(X,Y,seed,noise)
    H=[]
    for group,methods in [('row',score_rows(U,T)),('column',alternatives(U,T))]:
        for tag,M in methods:
            a=check(M,target,T)
            a.pop('aligned')
            H.append(dict(group=group,method=tag,**a))
    return H
def choose(B,trial,regime,names):
    Z=[]
    for name,H in B.items():
        model,mode,seed,num=name.split('_')
        tune=[k for k in B if k.split('_')[3]=='36' and k.split('_')[2]!=seed and
              (regime=='seed' or k.split('_')[0]!=model)]
        assert len(tune)==(6 if regime=='seed' else 4) and name not in tune
        for family in names:
            pool=[k for k in H if H[k]['group']=='column' and (family=='all' or k.endswith('_direct'))]
            def loss(k):
                return (-sum(B[t][k]['state']=='strict' for t in tune),-sum(B[t][k]['hits'] for t in tune),
                        sum(B[t][k]['bits'] for t in tune),k)
            s=min(pool,key=loss)
            Z.append(dict(bank=name,trial=trial,exclusion=regime,family=family,**H[s]))
    return Z
def main():
    H=[];J=[];F=[]
    B={i:{} for i in range(9)}
    for ix,(key,X,Y) in enumerate(samples((36,24))):
        x,z=np.array(X),np.array(Y);N=len(x)
        for j in B:
            seed=20301+ix*701+j*300101
            R=score_case2(x,z,seed,j>0)
            if j==0:
                H.extend(dict(bank=key,**a) for a in R)
                U,T,t=real(x,z,seed)
                for (_,p),(_,q) in zip(alternatives(U,T),alternatives(U**3,T)):assert np.array_equal(p,q)
            B[j][key]={r['method']:r for r in R}
    for j in B:
        for reg in ('seed','model'):
            J.extend(choose(B[j],j,reg,['all','direct']))
        for method in next(iter(B[j].values())):
            for n in ('36','24'):
                L=[v[method] for k,v in B[j].items() if k.endswith(n)]
                F.append(dict(trial=j,n=n,method=method,complete=sum(q['state']=='strict' for q in L),
                              hits=sum(q['hits'] for q in L),bits=sum(q['bits'] for q in L)))
    write('relire',H);write('choix',J);write('performance',F)
    for n in ('36','24'):
        realrows=[v for v in F if v['trial']==0 and v['n']==n]
        print(n,[(a['method'],a['complete'],a['hits']) for a in sorted(realrows,key=lambda r:(-r['complete'],-r['hits']))[:9]])
        print('rows',[(a['method'],a['complete'],a['hits']) for a in realrows[:4]])
        for reg in ('seed','model'):
            for family in ('all','direct'):
                y=[r for r in J if r['exclusion']==reg and r['trial']==0 and r['family']==family and r['bank'].endswith(n)]
                print(reg,family,sum(v['state']=='strict' for v in y),sum(v['hits'] for v in y),sum(v['bits'] for v in y))
if __name__=='__main__':main()
