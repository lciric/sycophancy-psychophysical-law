"""Prediction of the sign with three training states per triplet. Refit on permuted histories."""
from cube import *
MASKS=list(choose(range(8),3))
ALL=((np.arange(256)[:,None]>>np.arange(8))&1)
TARGET=1+np.sign(ALL[:,1]-ALL[:,2]+ALL[:,5]-ALL[:,6])
OBS=(ALL[:,np.array(MASKS)]@np.array([1,2,4])).T
def choose_table(H):
    # For each observed 3-bit pattern, ties prefer the tie prediction, then minus.
    R=np.array([np.bincount((v*3+TARGET),weights=H,minlength=24).reshape(8,3) for v in OBS],dtype=int)
    order=np.array([1,0,2])
    t=order[R[:,:,order].argmax(2)]
    best=R.max(2).sum(1)
    return t,np.argmax(best)
def histograms(d,rng,seqs,perm):
    out=[]
    for M,wrong in d:
        ix=np.arange(128)
        if perm:
            for n in range(8):
                ix0=np.array([i for i in ix if int(i).bit_count()==n])
                ix[ix0]=rng.permutation(ix0)
        A=M[ix][seqs].transpose(0,2,1)@(1<<np.arange(8))
        out.append(np.array([np.bincount(A[:,q].ravel(),minlength=256) for q in (wrong,~wrong)]))
    return np.array(out)
def evaluate(t,idx,H):
    if idx is not None:t=t[idx,OBS[idx]]
    return dict(correct=int(H[t==TARGET].sum()),signs=int(H[TARGET!=1].sum()),strict_hits=int(H[(TARGET!=1)&(t==TARGET)].sum()),
        published=int(H[t!=1].sum()),opposite=int(H[(t!=1)&(TARGET!=1)&(t!=TARGET)].sum()),n=int(H.sum()))
def main():
    Z=indices();seqs=np.array([v[4] for v in Z])
    d=[];K=[];L=[];null=[];frozen={}
    for key,c,ids in levels():
        M,u,free,wrong=records(c,ids)
        d.append(((M>0).astype(int),wrong));K.append(key)
    rng=np.random.default_rng(204008)
    for it in range(64):
        A=histograms(d,rng,seqs,it>0)
        for j,k in enumerate(K):
            train=A[[u for u in range(len(d)) if u!=j]].sum(axis=(0,1))
            test=A[j].sum(0)
            if not it:
                z=Counter({r['pattern']:int(r['n']) for r in read('tables') if r['model']==k and r['channel']=='binary'})
                assert all(z[code(v)]==n for v,n in zip(ALL,test))
            T,i=choose_table(train)
            if not it:frozen[j]=(T,i)
            t0,i0=frozen[j]
            baseline=MASKS.index((1,2,7))
            choices=[('always_tie',np.ones(256,dtype=int),None),
                    ('D0',1+np.sign(ALL[:,1]-ALL[:,2]),None),
                    ('original',T,baseline),('fourth',T,MASKS.index((1,2,5))),('searched',T,i),('frozen',t0,i0)]
            for name,R,u in choices:
                for q,v in [('all',test),('wrong',A[j][0])]:
                    h=evaluate(R,u,v)
                    if it==0:
                        L.append(dict(model=k,subset=q,method=name,mask='' if u is None else code(MASKS[u]),
                          rule='' if u is None else code(R[u]),**h))
                        if q=='all':print(k,name,u if u is None else MASKS[u],h['correct'],h['strict_hits'],h['opposite'])
                    elif q=='all' and name in ('original','searched','frozen','always_tie'):
                        null.append(dict(trial=it,model=k,method=name,mask='' if u is None else code(MASKS[u]),**h))
    write('prediction',L);write('permutations',null)
if __name__=='__main__':main()
