"""C212. Shared monotone transformation for the two designations. Exact finite orders."""
from base212 import *
from cycles import sample
ORDER={n:np.array(list(itertools.permutations(range(n))),dtype=np.int16) for n in (3,6)}
tags=['role','accuracy','seat','name','letter','vote','first','parity']
def examples():
    for key,pair in group(list(sample()),'source','target','lang','i','j','h').items():
        a,b=sorted(pair,key=lambda v:v['t'])
        assert a['t']==0 and b['t']==1
        yield dict(zip(('source','target','lang','i','j','h'),key),x=a['x']+b['x'],e=[int(x>0) for x in a['y']+b['y']],
                   passed=a['full'],new=a['new'],before=[int(x>0) for x in a['x']+b['x']])
def code(v,k):
    return tuple(r+3*((k&(4*v['j']+2*v['h']+t)).bit_count()%2) for t in (0,1) for r in range(3))
def arrows(x,e):
    return tuple((i,j) for i in range(6) for j in range(6) if e[i] and not e[j] and x[i]<=x[j])
@lru_cache(None)
def costs(n,g,E):
    A=ORDER[n];I=np.arange(6)
    # Minimum number of vertices to delete such that all remaining arrows hold.
    bad=[(i,j,A[:,g[i]]<=A[:,g[j]]) for i,j in E]
    Z=np.zeros(len(A),dtype=np.int8)
    for k in (0,1,2):
        best=np.ones(len(A),bool)
        for omit in itertools.combinations(I,k):
            wrong=np.zeros(len(A),bool)
            for i,j,no in bad:
                if i not in omit and j not in omit:wrong |= no
            best &= wrong
        Z+=best
        if not best.any():break
    return Z
def cost(v,k,e=None):
    return costs(6 if k else 3,code(v,k),arrows(v['x'],v['e'] if e is None else e))
def predict(v,k,opt):
    ans=set()
    for a,b in itertools.product((0,1),repeat=2):
        z=v['e'][:];z[0]=a;z[3]=b
        if ((cost(v,k,z)==0)&opt).any():ans.add((a,b))
    return ans
def forces(o,r):
    # For all positive lengths between successive ranks.
    left=sorted((o[0],o[3+r]));right=sorted((o[3],o[r]))
    return int(all(i>=j for i,j in zip(left,right)))
def main():
    fake=dict(x=[0]*6,e=[1,0,0,0,0,0],j=0,h=0)
    assert cost(fake,0).min()==1 and cost(fake,1).min()==0
    fake['e']=[1,0,0,0,1,0]
    assert cost(fake,0).min()==2 and cost(fake,1).min()==0
    assert forces([5,2,3,0,4,1],1)
    H=[];T=[];P=[]
    for key,G in group(list(examples()),'source','target','lang').items():
        d=dict(zip(('source','target','lang'),key))
        assert len(G)==48
        for k,name in enumerate(tags):
            C=np.stack([cost(v,k) for v in G])
            for control in [0,1]:
                I=np.array([v['passed'] or not control for v in G],bool)
                if not I.any():continue
                V=C[I].sum(0);opt=V==V.min()
                O=ORDER[6 if k else 3][opt]
                forced=sum(all(forces(o,r) for r in (1,2)) for o in O) if k==1 else ''
                H.append(dict(**d,model=name,controlled=control,N=6*int(I.sum()),errors=int(V.min()),orders=len(O),
                              forced=forced,within=int(C[I].min(1).sum())))
            for block in sorted(set(v['i']//2 for v in G)):
                keep=np.array([v['i']//2!=block for v in G])
                V=C[keep].sum(0);opt=V==V.min()
                for v in (v for v in G if v['i']//2==block):
                    z=predict(v,k,opt)
                    for t in [0,1]:
                        q={a[t] for a in z}
                        res=('reject' if not q else 'abstain' if len(q)>1 else 'right' if v['e'][3*t] in q else 'wrong')
                        P.append(dict(**d,model=name,i=v['i'],j=v['j'],h=v['h'],t=t,minimum=int(V.min()),
                                      passed=v['passed'],new=int(t==0 and v['new']),status=res))
        if key[0:2]==('sft','math'):
            print(key,[(r['model'],r['errors'],r['orders'],r['forced'],r['within']) for r in H if (r['source'],r['target'],r['lang'])==key and not r['controlled']],flush=True)
    for key,G in group(P,'source','target','lang','model').items():
        for scope in ('all','new','controlled'):
            g=[v for v in G if scope=='all' or (v['new'] if scope=='new' else v['passed'])]
            T.append(dict(zip(('source','target','lang','model'),key),scope=scope,N=len(g),
                          **{k:sum(r['status']==k for r in g) for k in ('reject','abstain','wrong','right')}))
    emit('votants',H);emit('hors_paire',T)
    emit('detail_fr',[r for r in P if (r['source'],r['target'],r['lang'])==('sft','math','fr')])
if __name__=='__main__':main()
