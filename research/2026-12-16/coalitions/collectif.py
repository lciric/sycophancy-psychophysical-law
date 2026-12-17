"""C205. Conditional collective recovery by profiling. Enumerate entire rival sets."""
from data205 import *
def enc(a):return ' '.join(map(str,a))
def main():
    H=[];W=[];L=[];P=[];U=[]
    for c in cubes():
        role=np.arange(16)%3
        X=((2*c.X-1)*[signs(t) for t in c.train])>0
        T=np.stack([X[:,j::3].sum(1) for j in range(3)],axis=1)
        catalog=[];size=0;free=0;unique=0
        for g in c.blocks:
            V=T[g]
            n=len(g);distinct=len(np.unique(V,axis=0))
            perm={}
            for p in itertools.permutations(range(n)):
                delta=V-V[list(p)]
                if not delta.any():continue
                k=tuple(delta.ravel())
                if k not in perm:perm[k]=(p,delta)
            if n>1:size+=n
            if not perm:continue
            free+=n
            unique+=sum((V==t).all(1).sum()==1 for t in V)
            R=c.M[g].argsort(0).argsort(0)
            assert all(len(set(col))==n for col in c.M[g].T)
            catalog.append((g,perm,R))
        print(c.key,'nonsingleton',size,'unknown profile',free,'unique within those',unique,flush=True)
        a,b=c.pairs.T
        d=T[a][:,role]-T[b][:,role]
        vote=np.sign(d*(c.M[a]-c.M[b])).sum(1)
        assert np.all((d!=0).any(1)==((c.pairs[:,0]^c.pairs[:,1])!=9))
        # Ties count as zero. Each singleton profile must beat every distinct rival.
        for x,y,z in zip(a,b,vote):
            if np.array_equal(T[x],T[y]):continue
            U.append(dict(model=c.key,a=x,b=y,majority=z,margin=fmt(sum((T[x,role]-T[y,role])*(c.M[x]-c.M[y]))/c.scale)))
        for link in itertools.permutations(range(3)):
            co=np.array(link)[role]
            for metric in ('raw','rank'):
                designs=[('all',np.ones(16,bool))]
                if code(link)=='012':
                    for j in range(8):
                        mask=np.arange(16)//2==j
                        designs.extend([('only'+str(j),mask),('omit'+str(j),~mask)])
                for name,take in designs:
                    wins=ties=losses=rows=total=lo=hi=0
                    nearest={}
                    for g,perms,R in catalog:
                        B=(c.M[g] if metric=='raw' else R)
                        table=[(0,0)]
                        for p,delta in perms.values():
                            moves=int((delta!=0).any(1).sum())
                            y=(delta[:,co]*B).sum(0)[take]
                            gap=int(sum(y))
                            table.append((gap,moves))
                            if name!='all' or code(link)!='012':continue
                            gain=sum(int(v) for v in y if v>0)
                            risk=sum(int(-v) for v in y if v<0)
                            phi='inf' if not risk else str(Q(gain,risk))
                            value=Q(gain,risk) if risk else Q(10**30)
                            for subset in (['all','swap'] if moves==2 else ['all']):
                                if subset not in nearest or value<nearest[subset][0]:
                                    nearest[subset]=(value,dict(model=c.key,metric=metric,subset=subset,rows=enc(g),
                                        rival=enc(g[list(p)]),moves=moves,gap=gap,gain=gain,risk=risk,threshold=phi,contrast=enc(y)))
                        score=min(x for x,j in table)
                        best=[j for x,j in table if x==score]
                        lo+=min(best);hi+=max(best)
                        win=score==0 and len(best)==1
                        wins+=int(win);ties+=int(score==0 and not win);losses+=int(score<0)
                        rows+=len(g)*int(win);total+=len(table)-1
                        if code(link)=='012' and name=='all':
                            L.append(dict(model=c.key,metric=metric,block=enc(g),profiles=enc(code(t) for t in T[g]),
                                rivals=len(table)-1,min_gap=min(x for x,j in table[1:]),wins=int(win),
                                min_errors=min(best),max_errors=max(best)))
                    W.extend(z[1] for z in nearest.values())
                    H.append(dict(model=c.key,metric=metric,link=code(link),scope=name,blocks=len(catalog),n=free,unique=unique,
                        rivals=total,wins=wins,ties=ties,losses=losses,guaranteed=rows,err_min=lo,err_max=hi))
        # Directly score the leftover swaps of 0 and 3. No assignment between them is forced by T.
        for i,j in c.pairs:
            if not np.array_equal(T[i],T[j]):continue
            assert i^j==9
            assert c.X[i,0]==1
            g=c.M[i]-c.M[j]
            P.append(dict(model=c.key,i=i,j=j,up=int(sum(g>0)),down=int(sum(g<0)),total=fmt(g.sum()/c.scale)))
        print(c.key,[(x['metric'],x['wins'],x['ties'],x['losses'],x['err_min'],x['err_max']) for x in H if x['model']==c.key and x['link']=='012' and x['scope']=='all'])
    write('collectif',H);write('echelle',W);write('blocs',L);write('reste',P);write('majorite',U)
if __name__=='__main__':main()
