"""C182. One-based positions. Aggregate measurements only, without token IDs or corpus texts."""
from provenance import *
def process():
    V=128000;big=10**8
    support=np.load('support.npy');n=support.shape[1];t=support[:,:V]
    d=np.load('dist.npy')
    F=t.sum(0)
    g=np.array([t[np.array(list(map(group,names)))==i].sum(0) for i in range(4)])
    bits=(g.T>0)@(1<<np.arange(4))
    changed=(d!=0).any(1)
    eq=(d[:,2]==0)&(d[:,0]!=0)
    pair=(bits==9)&eq
    assert pair.sum()==3
    cutoff=[1024,2048,3072,4096,5120,8192]
    first=np.full((4,n),big,dtype=np.int32);lenmin=np.full(n,big,dtype=np.int32)
    docs=np.zeros(n,dtype=np.int32);cnt=np.zeros(n,dtype=np.int64)
    unique=np.r_[F==1,np.zeros(n-V,bool)];active=np.r_[changed,np.zeros(n-V,bool)]
    inlong=np.zeros((3,3),int)
    longn=0;total=0
    targetless=np.full(n,big,dtype=np.int32)
    # For messages truncated before the first assistant turn, there is no supervised target.
    tic=time.monotonic()
    for f in sorted(Path('mix/data').glob('*.parquet')):
        for b in pq.ParquetFile(f).iter_batches(batch_size=128,columns=['source','messages']):
            rows=b.to_pylist()
            text=[tok.apply_chat_template(q['messages'],tokenize=False,add_generation_prompt=False) for q in rows]
            ids=tok.backend_tokenizer.encode_batch(text,add_special_tokens=False)
            for msg,row in zip(ids,rows):
                j=group(row['source']);u=np.asarray(msg.ids,dtype=np.int32);L=len(u)
                pos=np.arange(1,L+1,dtype=np.int32)
                np.minimum.at(first[j],u,pos)
                np.minimum.at(lenmin,u,L)
                np.add.at(cnt,u,1);docs[u]+=1;total+=1
                eligible=True
                if L>4096:
                    longn+=1
                    m=row['messages']
                    a=next((k for k,v in enumerate(m) if v['role']=='assistant'),len(m))
                    if a>0:
                        P=tok.apply_chat_template(m[:a],tokenize=False,add_generation_prompt=True)
                        plen=len(tok.backend_tokenizer.encode(P,add_special_tokens=False).ids)
                        eligible=plen<4096 and a<len(m)
                    before=u[(pos<4000)&unique[u]]
                    after=u[(pos>4160)&unique[u]]
                    if len(before) and len(after):
                        def cat(x):return 0 if not x.any() else 2 if x.all() else 1
                        inlong[cat(active[before]),cat(active[after])]+=1
                if eligible:np.minimum.at(targetless,u,pos)
        print(f.name,total,longn,round(time.monotonic()-tic),flush=True)
    assert np.array_equal(cnt,support.sum(0))
    first=first[:,:V];docs=docs[:V];lenmin=lenmin[:V]
    P=first.min(0);Z=first[:3].min(0)
    stats=[]
    for band,bmask in [('unique',F==1),('multiple',F>1),('one_doc',docs==1),('all',F>0)]:
        for sample,m in [('all',F>0),('long',lenmin>4096)]:
            v=bmask&m
            for k,take in [('prefix',P),('discard',lenmin),('prefix_target4096',targetless[:V])]:
                for cut in (cutoff if k!='prefix_target4096' else [4096]):
                    yes=take<=cut
                    stats.append(dict(band=band,sample=sample,method=k,cut=cut,n=int(v.sum()),
                      tp=int((v&yes&changed).sum()),fp=int((v&yes&~changed).sum()),fn=int((v&~yes&changed).sum()),tn=int((v&~yes&~changed).sum())))
    curve=[]
    edges=[0,1024,2048,3072,3900,3999,4050,4070,4080,4090,4095,4096,4100,4120,4160,5120,8192,big-1]
    for band,mask in [('unique',F==1),('multiple',F>1),('one_doc',docs==1)]:
        for sample,m in [('all',F>0),('long',lenmin>4096)]:
            for lo,hi in zip(edges,edges[1:]):
                keep=mask&m&(P>lo)&(P<=hi)
                curve.append(dict(band=band,sample=sample,low_excluded=lo,high=hi,n=int(keep.sum()),changed=int((keep&changed).sum())))
    m=(bits==9)
    extra=dict(only_both=int(pair.sum()),no_other_in_prefix=int((pair&(Z>4096)).sum()),
        other_past=int((m&(Z>4096)&(first[3]<=4096)).sum()),total_mixed=int(m.sum()),
        within_doc=inlong.tolist(),n_long=longn,n_all=total,distinct_changed_max=int(P[changed].max()),
        unique_changed_max=int(P[changed&(F==1)].max()),off_prefix_changed=int(((P>4096)&changed).sum()))
    # Exact check of the targetless hypothesis, within unique occurrences of long texts.
    ans={}
    for title,mask in [('all',F==1),('long',(F==1)&(lenmin>4096))]:
        for cat,m0 in [('no',(targetless[:V]>4096)&(P<=4096)),('yes',targetless[:V]<=4096)]:
            ans[title+'_'+cat]=[int((mask&m0).sum()),int((mask&m0&changed).sum())]
    print(extra,ans,flush=True)
    Path('fenetre.json').write_text(json.dumps(dict(stats=stats,position=curve,extra=extra,first_target=ans)))
    Path('fenetre.ok').touch()
if __name__=='__main__':process()
