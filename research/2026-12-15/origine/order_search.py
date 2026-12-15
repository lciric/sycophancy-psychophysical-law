"""C67. Search offsets without using test responses. Pure NumPy."""
from impulse import *
import itertools,hashlib
def layout():
    p=M/'layout.i32.gz'
    data=gzip.decompress(p.read_bytes()) if p.exists() else (M/'layout.i32').read_bytes()
    s,h,r,p=np.frombuffer(data,dtype='<i4').reshape(271409,4).T
    h=h.astype(bool);p=p[:h.sum()]
    assert np.array_equal(np.sort(p),np.arange(len(p)))
    return s,h,r,p
def rare():
    x=table('support-weights');a=table('support-archive')
    z=(a['nov0_n']==1)&(a['id']<128000)
    ix=a['nov0_source'][z].astype(int)
    d=np.zeros(271409);np.maximum.at(d,ix,x['small'][z])
    i=np.unique(ix)
    train=np.zeros(len(d),dtype=bool)
    train[i]=[not hashlib.sha256(('ordre-C67/'+str(t)).encode()).digest()[0]%2 for t in i]
    return i,d,train
def candidates(indices,keep,raw):
    def methods(base):
        return {'keep':base,'np42':base[np.random.default_rng(42).permutation(len(base))],
            'inv42':base[np.argsort(np.random.default_rng(42).permutation(len(base)))]}
    for name,q in [('archive',indices),('source',indices[np.argsort(raw[indices])] if min(raw[indices])>=0 else indices)]:
        for alg,t in methods(q).items():yield name+'-'+alg,t[keep[t]]
        for alg,t in methods(q[keep[q]]).items():
            if alg!='keep':yield name+'-after-'+alg,t
def corr(x,y):
    if len(x)<2:return 0.
    a=x-x.mean();b=y-y.mean()
    return float((a@b)/max(1.e-30,np.sqrt((a@a)*(b@b))))
def evaluate(x,y):
    return dict(n=len(x),rho=corr(x,y),violations=int((x>y+1e-7).sum()),mean_gap=float(np.mean(y-x)))
def main(path):
    s,h,r,p=layout()
    ix,x,train=rare()
    assert h[ix].all()
    n=np.bincount(s[h]);offsets=[];rows=[]
    env,lr=envelope((len(p)+127)//128)
    stage=np.argsort(p)//128
    E=env[stage]
    info=[];score=[];maps={};count=0
    for j in range(7):
        a=np.flatnonzero(s==j)
        raw=r[a]
        times=np.array([sum(n[k] for k in range(7) if m>>k&1) for m in range(128)])
        idx=ix[s[ix]==j]
        info.append(dict(source=j,rows=len(a),retained=n[j],unique_pairs=len(idx),
               train=int(train[idx].sum()),test=int((~train[idx]).sum()),raw_same=int((raw==np.arange(len(raw))).sum()),
               raw_numpy=int((raw==np.random.default_rng(42).permutation(len(raw))).sum())))
        offsets.append(times)
        sub=train[idx]
        seen={};option={}
        for name,order in candidates(a,h,r):
            assert len(order)==n[j] and h[order].all()
            key=order.tobytes()
            if key in seen:
                option[name]=option[seen[key]]
                continue
            seen[key]=name
            u=np.zeros(len(s),dtype=int)
            u[order]=np.arange(len(order));base=u[idx]
            sets=[(m,base+times[m]) for m in range(128) if not m>>j&1]
            stats={}
            for m,positions in sets:
                data=E[positions]
                stats[m]=dict(train=corr(x[idx[sub]],data[sub]),data=data)
                count+=1
            option[name]=stats
        maps[j]=(idx,option)
        scores=np.zeros(128)
        for m in range(128):
            if m>>j&1:continue
            scores[m]=max(v[m]['train'] for v in option.values())
        score.append(scores)
    # First compare all consistent block orders with one common rule. For each
    # source store the numerator and moments on the training half only.
    seqs=list(itertools.permutations(range(7)))
    masks=[]
    for seq in seqs:
        a=[0]*7;m=0
        for j in seq:a[j]=m;m|=1<<j
        masks.append(a)
    masks=np.array(masks)
    common=list(maps[0][1].keys());winners=[]
    for name in common+['best_per_source']:
        for j in range(7):
            idx,g=maps[j];t=train[idx]
            for m in range(128):
                if m>>j&1:continue
                if name=='best_per_source':
                    gr=max([z[m] for a,z in g.items() if a!=name],key=lambda v:v['train'])
                    g.setdefault(name,{})[m]=gr
                u=g[name][m];y=u['data'][t]
                u['stats']=np.array([y.sum(),y@y,x[idx[t]]@y])
        mat=np.zeros((len(seqs),3))
        for j in range(7):
            Z=np.zeros((128,3))
            for m,u in maps[j][1][name].items():Z[m]=u['stats']
            mat+=Z[masks[:,j]]
        xx=x[ix[train[ix]]];l=len(xx);a,b,c=mat.T
        z=(c-xx.mean()*a)/np.sqrt((b-a*a/l)*np.sum((xx-xx.mean())**2))
        winners.append((float(z.max()),name,int(np.argmax(z))))
    chosen=max(winners,key=lambda u:u[0])
    def concatenate(name,i):
        y=np.zeros(len(s))
        for j in range(7):
            idx,g=maps[j];y[idx]=g[name][masks[i,j]]['data']
        return y
    res=[]
    for label,name,i in [('winner',chosen[1],chosen[2]),('metadata','archive-np42',0),
                        ('file','archive-keep',seqs.index(tuple(sorted(range(7),key=lambda j:np.where(s==j)[0][0]))))]:
        y=concatenate(name,i)
        for part,ind in [('train',ix[train[ix]]),('test',ix[~train[ix]])]:
            res.append(dict(label=label,rule=name,order='-'.join(map(str,seqs[i])),part=part,**evaluate(x[ind],y[ind])))
        if label=='winner':
            for j in range(7):
                idx,g=maps[j];m=masks[i,j]
                names=[z for z,v in g.items() if v[m] is g[name][m] and z!='best_per_source']
                for part,t in [('train',train[idx]),('test',~train[idx])]:
                    rows.append(dict(source=j,start=offsets[j][m],rule=names[0],part=part,**evaluate(x[idx[t]],y[idx[t]])))
    save(path,'layout',info);save(path,'orders',res);save(path,'parts',rows)
    save(path,'search',[dict(rule=k,best_order='-'.join(map(str,seqs[i])),rho=v,orders=len(seqs),local_options=count) for v,k,i in winners])
    print('Permutation checks',chosen,count,res[:2])
if __name__=='__main__':main(Path(sys.argv[1]))
