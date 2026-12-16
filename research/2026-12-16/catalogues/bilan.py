"""C198 reproducibility. Score whole banks, verify intervention manifests and every correspondence. No optimization rerun."""
from syndrome import *
from collections import defaultdict, Counter
def get(name):
    with open(ROOT/(name+'.csv'),encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def bins(data,keys):
    b=defaultdict(list)
    for row in data:b[tuple(row[k] for k in keys)].append(row)
    for k,H in b.items():yield dict(zip(keys,k)),H
def encode(F):return sorted(((1-F)//2)@(1<<np.arange(7)))
def verify():
    verified()
    H={(int(r['n']),int(r['subset']),r['kind']):sorted(map(int,r['catalogue'].split())) for r in get('listes')}
    P=get('essai')
    Q=get('syndrome')
    W=get('indices')
    assert (len(P),len(Q),len(W))==(576,1728,1152)
    a=b=c=0
    def same(z,v):
        for k,r in v.items():
            if isinstance(r,str):assert r==z[k]
            else:assert abs(float(z[k])-float(r))<2e-8*(1+abs(float(r))),(k,z[k],r)
    for key,U,Z,C,truth,h0 in grids():
        n,k=key['n'],key['subset']
        F,i,j=alter(Z,n,k)
        assert encode(Z)==H[n,k,'intact'] and encode(F)==H[n,k,'bit']
        for label,X,Y in [('intact',U,Z),('scrambled',C,Z),('bit',U,F)]:
            p=P[a];a+=1
            same(p,key|dict(kind=label))
            target=Z[truth]
            def hits(T):return int(np.all(T==target,axis=1).sum())
            for obj in ('whitened','binary','oracle'):
                q=Q[b];b+=1
                same(q,key|dict(kind=label,objective=obj))
                if obj=='oracle':t=truth
                else:
                    w=W[c];c+=1;same(w,key|dict(kind=label,objective=obj))
                    t=np.array(list(map(int,w['permutation'].split())))
                assert sorted(t)==list(range(n))
                v,G,J,D=diagnose(X,Y[t])
                same(q,v|dict(indices=int(sum(t==truth)),hits=hits(Y[t]),l2=hits(G),linf=hits(J),
                              true_required=np.max(abs((D@target)/D.diagonal()[:,None]))))
                if obj=='whitened':
                    m,A=audit(X,Y,t)
                    same(p,m|dict(hits=hits(Y[t]),correct_indices=int(sum(t==truth)),repair_hits=hits(A),
                         located=int(label=='bit' and i==m['suspect']),corrected_bit=int(label=='bit' and i==m['suspect'] and j==m['bit'])))
    assert (a,b,c)==(576,1728,1152)

def report(out):
    verify()
    A=[];B=[];C=[]
    for key,R in bins(get('essai'),('model','mode','n','selected','kind')):
        def tot(k):return sum(int(z[k]) for z in R)
        def right(k):return sum(z[k]==z['n'] for z in R)
        A.append(dict(**key,count=len(R),initial=tot('profile'),matches=tot('hits'),total=len(R)*int(key['n']),
             exact=right('hits'),index_exact=right('correct_indices'),accept=tot('accept'),
             wrong_accepted=sum(z['hits']!=z['n'] and z['accept']=='1' for z in R),
             located=tot('located'),bit=tot('corrected_bit'),repaired=right('repair_hits'),
             broken=sum(z['hits']==z['n'] and z['repair_hits']!=z['n'] for z in R),
             min_distance=min(float(z['distance']) for z in R)))
    for key,R in bins(get('syndrome'),('model','mode','n','selected','kind','objective')):
        def right(k):return sum(z[k]==z['n'] for z in R)
        def tot(k):return sum(int(z[k]) for z in R)
        B.append(dict(**key,count=len(R),matches=tot('hits'),exact=right('hits'),index_exact=right('indices'),l2=right('l2'),
             linf=right('linf'),inside=tot('inside'),inside_wrong=sum(z['inside']=='1' and z['linf']!=z['n'] for z in R),
             unique_one=tot('unique_one'),wrong_one=sum(z['unique_one']=='1' and z['linf']!=z['n'] for z in R),
             true_under_one=sum(float(z['true_required'])<1 for z in R),
             true_under_radius=sum(float(z['true_required'])<float(z['radius']) for z in R)))
    for key,R in bins(get('syndrome'),('model','mode','n','selected','kind')):
        L=R[0::3];M=R[1::3]
        assert all(x['subset']==y['subset'] for x,y in zip(L,M,strict=True))
        for k in ('indices','l2','linf'):
            x={a['subset'] for a in L if a['n']==a[k]}
            y={a['subset'] for a in M if a['n']==a[k]}
            C.append(dict(**key,metric=k,count=len(L),only_white=len(x-y),only_binary=len(y-x),both=len(x&y),neither=len(L)-len(x|y)))
    for name,T in [('bilan',A),('criteres',B),('apparie',C)]:write(name,T,out)
    print('verified 1152 optimized assignments, 576 reference assignments')
if __name__=='__main__':replay(report,['bilan','criteres','apparie'])
