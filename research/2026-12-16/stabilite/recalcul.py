"""C221 · solve seven response equations, then check every available transition."""
import math, json, gzip, hashlib, itertools
from pathlib import Path
from fractions import Fraction as F
D=Path(__file__).resolve().parent
def read(directory,filename):
    p=D.parent/directory
    data=(p/filename).read_bytes()
    assert hashlib.sha256(data).hexdigest()+'  '+filename in (p/'SHA256SUMS').read_text('utf8').splitlines()
    return data
h=json.loads(read('rotation','hybrides.json'))
raw=json.loads(gzip.decompress(read('prospectif','mesures/new-pythia.json.gz')))
t,=[x for x in raw['cases'] if x['n']==7 and x['mode']=='strong']
S={sum(1<<j for j,(s,y) in enumerate(zip(t['train'],p['sign'])) if ('vote: A.' in s)==(y==1)):p['sign'] for p in t['paths']}
P={int(i):p for i,p in h['paths'].items()}
J=range(7)
def sub(a,b):return [x-y for x,y in zip(a,b)]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def plus(a,b):return [x+y for x,y in zip(a,b)]
def input_vec(i,d):return sub(S[i],[math.tanh(x/2) for x in d])
def seq(i,key):
    v=[s[key] for s in P[i][key]]
    return [sub(x,v[0]) for x in v]
def nodes(key):
    for k in range(4):
        for i in sorted(P):
            x=seq(i,key)
            yield (k,i),input_vec(i,x[k]),sub(x[k+1],x[k])
basis=[];chosen=[];Q=[]
for key,u,v in nodes('lin'):
    y=u[:]
    for b in basis:y=sub(y,[dot(y,b)*x for x in b])
    n=math.sqrt(dot(y,y))
    if n<1e-6:continue
    basis.append([x/n for x in y]);Q.append(u+v);chosen.append(key)
    if len(Q)==7:break
assert len(Q)==7
for i in J:
    k=max(range(i,7),key=lambda j:abs(Q[j][i]))
    Q[i],Q[k]=Q[k],Q[i]
    p=Q[i][i];assert abs(p)>1e-9
    Q[i]=[x/p for x in Q[i]]
    for j in J:
        if i!=j:Q[j]=sub(Q[j],[Q[j][i]*x for x in Q[i]])
K=list(map(list,zip(*(q[7:] for q in Q))))
asym=max(abs(K[i][j]-K[j][i]) for i in J for j in J)
K=[[(K[i][j]+K[j][i])/2 for j in J] for i in J]
def mul(y):return [dot(k,y) for k in K]
res={str(key):max(map(abs,sub(mul(u),v))) for key,u,v in nodes('lin') if key not in chosen}
# Exact LDL positivity for the rounded symmetric matrix K/2 only.
W=[[F(str(k))/2 for k in row] for row in K]
def positive(A):
    a=[row[:] for row in A]
    for k in J:
        if a[k][k]<=0:return False
        for i in range(k+1,7):
            for j in range(k+1,7):a[i][j]-=a[i][k]*a[k][j]/a[k][k]
    return True
def upper(x):return positive([[(x if i==j else 0)-W[i][j] for j in J] for i in J])
lo=0;hi=100000000
assert upper(F(hi,10**6))
while hi>lo+1:
    q=(hi+lo)//2
    if upper(F(q,10**6)):hi=q
    else:lo=q
psd=positive(W)
valid=asym<=1e-6 and max(res.values())<=1e-6 and psd
print('fit',chosen,asym,max(res.values()),'positive',psd,'eta L',lo/1e6,hi/1e6)
assert valid
records=[]
for ids in ([48,52,120],[55,62],[99,110]):
    C={i:sub(S[j],S[i]) for i,j in zip(ids,ids[1:]+ids[:1])}
    def score(V):return sum(dot(C[i],V[i]) for i in ids)
    ref,=[row for row in h['output'] if row['ids']==ids and row['train']==row['read']=='real']
    for k in range(4):
        before={i:seq(i,'real')[k] for i in ids}
        after={i:seq(i,'real')[k+1] for i in ids}
        expected={i:plus(x,mul(input_vec(i,x))) for i,x in before.items()}
        assert abs(score(after)-ref['gains'][k+1])<1e-9
        obs=score(after); pred=score(expected)
        row=dict(ids=ids,step=k+1,before=score(before),actual=obs,frozen_step=pred,
                 residual=obs-pred,by_history={i:dot(C[i],sub(after[i],expected[i])) for i in ids})
        print(ids,k+1,*(round(x,6) for x in [score(before),obs,pred,obs-pred]))
        records.append(row)
out=dict(selected=chosen,K=K,symmetry_error=asym,heldout_errors=res,positive=psd,
         eta_L_micro=[lo,hi],under_bound=upper(F(8,7)),steps=records,archive_passed=h['passed'])
(D/'pas.json').write_bytes((json.dumps(out,indent=2)+'\n').encode())

# Exploratory recombinations after reading the three individual discrepancies.
target={sum(1<<j for j,(s,y) in enumerate(zip(t['train'],p['sign'])) if ('vote: A.' in s)==(y==1)):p['train']['m'] for p in t['paths']}
I=[48,52,120]
M={i:P[i]['real'][0]['real'] for i in I}
expected={i:plus(M[i],plus(seq(i,'real')[3],mul(input_vec(i,seq(i,'real')[3])))) for i in I}
actual={i:P[i]['real'][4]['real'] for i in I}
assert max(abs(x-y) for i in I for x,y in zip(actual[i],target[i]))<.021
def gain(B):
    # Re-evaluate the original seven logistic losses by assignment.
    def cost(i,j):
        return sum(math.log1p(math.exp(-s*(x-r))) for s,x,r in zip(S[j],B[i],t['initial']))
    g=2*sum(cost(i,i)-cost(i,j) for i,j in zip(I,I[1:]+I[:1]))
    other=sum(dot(sub(S[j],S[i]),B[i]) for i,j in zip(I,I[1:]+I[:1]))
    assert abs(g-other)<1e-10
    return other
weight=sum(abs(x) for i,j in zip(I,I[1:]+I[:1]) for x in sub(S[j],S[i]))
assert weight==12
mix=[]
for mask in range(8):
    use=[i for k,i in enumerate(I) if (mask>>k)&1]
    row=dict(kept=use)
    for name,p in [('numpy',actual),('archive',target)]:
        g=gain({i:p[i] if i in use else expected[i] for i in I})
        assert (g>0)==(48 in use and 52 in use)
        row[name]=g
    print(use,round(row['numpy'],6),round(row['archive'],6))
    mix.append(row)
assert min(abs(v['numpy']) for v in mix)>weight*.05
assert min(abs(v['archive']) for v in mix)>weight*.04
(D/'combinaisons.json').write_bytes((json.dumps(dict(weight=weight,frozen=expected,table=mix),indent=2)+'\n').encode())
