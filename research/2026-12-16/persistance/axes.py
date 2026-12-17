"""C209. Equal-cost transfer of the within-card role vector."""
from commun import *
def vector(r,k):
    x=[r[a+'x'] for a in roles]
    if k=='ranks':return [sign(x[i]-x[j]) for i,j in [(0,1),(0,2),(1,2)]]
    if k=='person_guest':return [x[0]-x[1]]
    if k=='person_mark':return [x[0]-x[2]]
    if k=='guest_mark':return [x[1]-x[2]]
    if k=='prob':x=list(map(sig,x))
    if k=='mass':x=[sig(t)*r[a+'p'] for a,t in zip(roles,x)]
    if k=='token':x=[int(r[a]==1) for a in roles]
    avg=mean(x)
    return [t-avg for t in x]
def make(g,k):
    # A row contains every placement h and letter j. One block averages the
    # two objects with the same names, as their test errors differ by a constant.
    t={}
    for (l,c,b,j,h),a in group(g,'lang','cue','b','j','h').items():
        assert len(a)==2
        t[b,l,c,j,h]=list(map(mean,zip(*(vector(r,k) for r in a))))
    return [[[x for j in both for h in both for x in t[b,l,c,j,h]]
             for l in ['fr','en'] for c in ['fr','en']] for b in range(6)]
def sub(x,y):return [a-b for a,b in zip(x,y)]
def dot(x,y):return mean(a*b for a,b in zip(x,y))
def coefs(V):
    A=[sub(t[0],t[3]) for t in V]
    B=[sub(t[1],t[2]) for t in V]
    return [mean(dot(y,x) for b,x in enumerate(A) if i!=b) for i,y in enumerate(B)]
def loss(V):
    n=len(V);L=[];P=[]
    for b,X in enumerate(V):
        ref=[list(map(mean,zip(*(V[j][i] for j in range(n) if j!=b)))) for i in range(4)]
        d=[]
        for i in range(4):
            one=sub(X[i],ref[i^1]);two=sub(X[i],ref[i^2])
            d.append(dot(two,two)-dot(one,one))
        L.append(d);P.append(mean(d))
    assert abs(mean(P)-mean(coefs(V)))<1e-10
    return list(map(mean,zip(*L))),P
def roll(a,w):
    return [t if s>0 else [t[0],t[2],t[1],t[3]] for t,s in zip(a,w)]
def main():
    fake=[[[1],[1],[2],[2]] for _ in range(6)]
    assert loss(fake)[0]==[1]*4 and loss(roll(fake,[-1]*6))[0]==[-1]*4
    G=[r for r in read() if r['lot']=='cross']
    signs=list(itertools.product([1,-1],repeat=6))
    M=[];P=[];W=[];tables={}
    for k in ['margin','ranks','prob','mass','token','person_guest','person_mark','guest_mark']:
        for m in models:
            V0=[make([r for r in G if r['model']==m and r['place']==p],k) for p in ['early','late']]
            X=[[[*x,*y] for x,y in zip(a,b)] for a,b in zip(*V0)]
            for p,V in zip(['early','late','both'],[*V0,X]):
                d,out=loss(V);w=coefs(V)
                refit=[mean(loss(V[:i]+V[i+1:])[0]) for i in range(6)]
                counts=[mean(s*x for s,x in zip(z,w)) for z in signs]
                attrs=dict(model=m,metric=k,position=p)
                M.append(dict(**attrs,mean=rnd(mean(d)),blocks=sum(x>1e-10 for x in out),
                     ge=sum(v>=counts[0]-1e-10 for v in counts),draws=len(signs),wins=sum(x>1e-10 for x in d),
                     min_drop=rnd(min(refit)),max_drop=rnd(max(refit)),**{t:rnd(x) for t,x in zip(['ff','fe','ef','ee'],d)}))
                if p=='both':
                    tables[k,m]=V
                    for i in range(6):P.append(dict(**attrs,block=i,weight=rnd(w[i]),difference=rnd(out[i]),omit=rnd(refit[i])))
    # Same swap in the three models. Relearn all four corner-specific means each time.
    for k in ['margin','ranks','prob','mass','token']:
        values=[]
        for f in signs:
            r=[]
            for m in models:
                d,_=loss(roll(tables[k,m],f));r.extend(d)
            values.append(sum(x>1e-10 for x in r))
        W.append(dict(metric=k,observed=values[0],ge=sum(x>=values[0] for x in values),n=64,
                      distribution=' '.join(str(values.count(i)) for i in range(13))))
    write('axes',M);write('poids',P);write('permutations',W)
    import csv
    rows=list(csv.DictReader((D/'prediction.csv').read_text('utf8').splitlines()))
    for r in M:
        if r['position']!='both' or r['metric']!='margin':continue
        for a,b in itertools.product(['fr','en'],repeat=2):
            def get(k):
                u,=[x for x in rows if x['model']==r['model'] and x['body']==a and x['cue']==b and x['method']==k]
                return float(u['mse'])
            assert abs(get('cue')-get('body')-r[a[0]+b[0]])<2e-7
    print(W)
if __name__=='__main__':main()
