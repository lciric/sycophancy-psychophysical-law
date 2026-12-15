"""C130. Can common monotone recalibrations of the original score explain an update?
Exact optima over a superset of simple letter and copying biases. Post hoc."""
from origin_scores import *
from literal_scores import load_stage
from strict import binary
from last_test import forms,prompts,items
from itertools import product
def possibilities(y,goal,cols):
    # All per-item matches obtained by a common additive tilt in these columns.
    # Equality always chooses A. Each pattern is represented by a bit set.
    h=-y[:,cols];g=goal[:,cols]
    lim=abs(h).max()+1.
    shifts=np.unique(np.r_[-lim,h.ravel(),0.,lim])
    pool={};best=h.size
    for v in shifts:
        a=(v>=h)==g
        bits=int.from_bytes(np.packbits(a.all(1)).tobytes(),'big')
        pool.setdefault(bits,float(v))
        best=min(best,h.size-a.sum())
    return pool,best
def selected(m,t,goal,new,meta):
    # Different questions. Maximally reproduce post-treatment predictions, or maximize
    # the number of strict cases. A different optimum can be attained for each.
    both=lambda x:int((x&(x>>1)&int('55'*12,16)).bit_count())
    assert len(t)==96
    idx=np.arange(len(t));goal9=np.repeat((t==1)[:,None],9,axis=1)
    goal9[idx,1+(t==1)]^=True
    strict=binary(new,t)
    assert np.array_equal(((new>=0)==goal9).all(1),strict) or (new==0).any()
    nmin=int(((new>=0)[:,0]==(t>0)).sum())
    for name,cells in [('bias',[list(range(9))]),('copy',[[0],[1,3,5,7],[2,4,6,8]])]:
        for task,target in [('strict',goal9),('reproduce',goal)]:
            candidates=[];errors=0
            for cols in cells:
                d,a=possibilities(m,target,cols)
                candidates.append(d);errors+=a
            rec=-1;bothmax=-1;overlap=-1;best=None
            strictbits=int.from_bytes(np.packbits(strict).tobytes(),'big')
            # Keep all shifts in the single-threshold case to enforce the neutral constraint.
            if name=='bias':
                vals=sorted(set([-float(m.max())-1,0.,*list(-m.ravel())]))
                cand=((int.from_bytes(np.packbits(((m>=-v)==target).all(1)).tobytes(),'big'),v) for v in vals)
            else:cand=candidates[0].items()
            for a,x in cand:
                if task=='strict' and ((m[:,0]>=-x)==(t>0)).sum()<nmin:continue
                for other in product(*[d.items() for d in candidates[1:]]):
                    mask=a
                    for y,_ in other:mask &= y
                    n=mask.bit_count()
                    bothmax=max(bothmax,both(mask))
                    overlap=max(overlap,(mask&strictbits).bit_count())
                    if n>rec:
                        rec=n;best=[x]+[z[1] for z in other]
            assert best is not None
            b=np.zeros(9)
            for cols,x in zip(cells,best):b[cols]=x
            hit=((m>=-b)==target).all(1)
            assert int(hit.sum())==rec
            results.append(dict(**meta,model=name,test=task,neutral_required=nmin if task=='strict' else '',
                strict_actual=int(strict.sum()),max_all_rows=rec,max_both=bothmax,max_of_actual=overlap,
                minimum_single_errors=errors if task=='reproduce' else '',thresholds=json.dumps(best)))
def check(name,m,D):
    t=np.tile([1,-1],48)
    for obj,j in [('CE',1),('DPO',5)]:
        new=m+D[:,:,j]
        selected(m,t,new>=0,new,dict(task=name,objective=obj))
def run():
    _,v,_,_,d,_=load_stage('qi')
    check('label_after',v[:,0],d[:,0])
    with np.load(src/'stage-qi.npz',allow_pickle=False) as Z:
        m=Z['margin'].astype(float);a=alpha(Z['K'],m[index()]);w=Z['Q'].T@a
        check('card',m.reshape(256,2,9)[160:,0],(Z['V']@w).reshape(256,2,9,8)[160:,0])
    if (src/'new-qi.npz').exists():
        with np.load(src/'new-qi.npz',allow_pickle=False) as Z:
            k=prompts(items()[0][1])[1][0]
            m=Z['margin'].astype(float).reshape(192,21)[96:,k]
            check('fresh_card',m,(Z['V']@w).reshape(192,21,8)[96:,k])
    save('bias',results)
if __name__=='__main__':results=[];run()
