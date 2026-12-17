"""C212. Exact minimax output error when a calibration curve is shared across voters."""
from votants import *
from cycles import U
@lru_cache(None)
def allcycles(n):
    return [t for k in range(1,n+1) for t in itertools.permutations(range(n),k) if t[0]==min(t)]
def fitjoint(V,k):
    n=6 if k else 3
    G={}
    for v in V:
        g=code(v,k)
        for i,j in itertools.permutations(range(6),2):
            if v['x'][i]<=v['x'][j]:
                d=v['y'][i]-v['y'][j]
                a,b=g[i],g[j]
                if (a,b) not in G or G[a,b]<d:G[a,b]=d
    value=F(0);w=()
    for c in allcycles(n):
        arcs=list(zip(c,c[1:]+c[:1]))
        if all(e in G for e in arcs):
            v=F(sum(G[e] for e in arcs),2*len(c))
            if v>value:value=v;w=c
    # Longest paths bound every possible difference b_i-b_j.
    d=value.denominator;t=value.numerator
    H={e:z*d-2*t for e,z in G.items()}
    for j in range(n):H[j,j]=max(0,H.get((j,j),0))
    for j in range(n):
        for a,b in itertools.product(range(n),repeat=2):
            if (a,j) in H and (j,b) in H:
                g=H[a,j]+H[j,b]
                H[a,b]=max(g,H.get((a,b),g))
    assert all(H[i,i]==0 for i in range(n))
    p=[max(w for (i,j),w in H.items() if i==a) for a in range(n)]
    for v in V:
        g=code(v,k);z=[v['y'][i]*d-p[g[i]] for i in range(6)]
        for i in range(6):
            score=max(z[j]-t for j in range(6) if v['x'][j]<=v['x'][i])
            assert abs(score-z[i])<=t
    def forced(j):
        return any(all(e in H for e in E) and sum(H[e] for e in E)>0 for E in [[(0,3),(j+3,j)],[(0,j),(j+3,3)]])
    return value/U,' '.join(map(str,w)),(int(forced(1) and forced(2)) if k==1 else '')
def joint():
    for key,pair in group(list(sample()),'source','target','lang','i','j','h').items():
        a,b=sorted(pair,key=lambda v:v['t'])
        yield dict(zip(('source','target','lang','i','j','h'),key),x=a['x']+b['x'],y=a['y']+b['y'],passed=a['full'],new=a['new'])
def main():
    fake=dict(x=[0]*6,y=[2*U,0,0,0,0,0],h=0,j=0)
    assert fitjoint([fake],0)[0]==1 and fitjoint([fake],1)[0]==0
    H=[];W=[]
    for key,G in group(list(joint()),'source','target','lang').items():
        if key[0]!='sft':continue
        groups=[('all',G),('control',[v for v in G if v['passed']]),('new',[v for v in G if v['new']])]
        if key==('sft','math','fr'):
            for f in range(6):groups.append(('omit'+str(f),[v for v in G if v['i']//2!=f]))
        for tag,V in groups:
            if not V:continue
            for k,name in enumerate(tags):
                r,z,b=fitjoint(V,k)
                H.append(dict(zip(('source','target','lang'),key),scope=tag,n=len(V),model=name,radius=r,approx=rnd(r),cycle=z,forced=b))
        if key==('sft','math','fr'):
            for v in G:
                e=[int(x>0) for x in v['y']]
                if cost(dict(v,e=e),0).min()>0:
                    for i in range(6):W.append(dict(i=v['i'],j=v['j'],h=v['h'],new=v['new'],passed=v['passed'],
                                                   designation=i//3,role=roles[i%3],x=v['x'][i]/U,y=v['y'][i]/U))
    assert len(W)==6
    print(W[2],W[5],flush=True)
    print([(r['model'],r['approx'],r['forced']) for r in H if (r['target'],r['lang'],r['scope'])==('math','fr','all')])
    emit('marges',H);emit('temoin',W)
if __name__=='__main__':main()
