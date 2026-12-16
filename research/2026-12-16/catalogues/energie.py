"""C198. Diagnostic signal subtraction at equal squared change or equal removed variance. Uses the whole known cube."""
from spectre import *

def run(out):
    A=[];B=[];C=[]
    results={(r['model'],r['mode'],int(r['n']),int(r['subset'])):r for r in csv.DictReader((ROOT/'essai.csv').open(encoding='utf8'))
              if r['kind']=='intact'}
    for m in ['smol','pythia']:
        for c in read(m)['cases']:
            if c['n']!=7:continue
            key=dict(model=m,mode=c['mode'])
            Y=np.array([p['sign'] for p in c['paths']])
            X=np.array([p['test']['m'] for p in c['paths']])
            H=transform(Y);coeff=H.T@X/128
            order=np.array([i.bit_count() for i in range(128)])
            second=H[:,order==2]@coeff[order==2]
            higher=H[:,order>=3]@coeff[order>=3]
            ratio=np.sum(second**2)/np.sum(higher**2)
            assert 0<ratio<1
            base=((X-X.mean(axis=0))**2).sum()
            for a,b in combinations(range(7),2):
                v,w=coeff[1<<a],coeff[1<<b]
                # Relative displacement expected if two opposite preferences exchange their labels.
                cosine=v@w/(np.linalg.norm(v)*np.linalg.norm(w))
                sel=(Y[:,a]==1)&(Y[:,b]==-1)
                ids=np.flatnonzero(sel);other=ids^(1<<a)^(1<<b)
                swap=np.linalg.norm(X[ids]-X[other],axis=1)
                assert len(swap)==32
                C.append(dict(**key,a=a,b=b,cosine=cosine,predicted_swap=np.linalg.norm(2*(v-w)),
                              observed_mean=swap.mean(),observed_min=min(swap),observed_max=max(swap)))
            for method,R in [('measured',X),('no_pairs',X-second),('equal_change',X-higher*np.sqrt(ratio)),
                             ('equal_variance',X-higher*(1-np.sqrt(1-ratio)))]:
                d=defect(R,Y)
                A.append(dict(**key,method=method,change=np.sum((X-R)**2)/base,
                       removed=1-((R-R.mean(axis=0))**2).sum()/base,total=d.sum(),first_pair=d[0]+d[3]))
                for n in (24,36):
                    exact=0;bad=0;changed=0;local=0
                    for _,k,ix,chosen in plans(n):
                        if chosen:continue
                        row=results[m,c['mode'],n,k]
                        good=int(row['hits'])==n
                        U,Z=R[ix],Y[ix]
                        rec,F=audit(U,Z,np.arange(n))
                        damage=int(not np.array_equal(F,Z))
                        exact+=good;bad+=damage*good;changed+=damage
                        if good and method=='measured':
                            assert damage==(row['repair_hits']!=str(n))
                            assert rec['bit']==int(row['bit'])
                        P=rounded(U,7);Q=rounded(Z,7)
                        local+=int(gains(P,Q).max()>0)
                    B.append(dict(**key,method=method,n=n,banks=31,original_exact=exact,
                                  broken_on_exact=bad,modified_on_true_order=changed,beneficial_swap=local))
            assert abs(A[-4]['change'])<1e-12
            assert abs(A[-3]['change']-A[-2]['change'])<1e-10
            assert abs(A[-3]['removed']-A[-1]['removed'])<1e-10
    for name,z in [('energie',A),('dommages',B),('echanges',C)]:write(name,z,out)
    for r in A:print(r['model'],r['mode'],r['method'],round(r['total'],6))
if __name__=='__main__':replay(run,['energie','dommages','echanges'])
