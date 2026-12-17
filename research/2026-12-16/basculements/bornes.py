"""C208. Sharp bounds from the actually observed design. Counts on initial denominators."""
from base import *
def main():
    R=data()[0]
    W=[];K=[]
    for (m,l,c,p),g in group([r for r in R if r['lot']=='cross'],'model','lang','cue','place').items():
        n=len(g);assert n==48
        for control in ['guest','mark']:
            def total(s):
                # s=+1 maximises the difference, -1 minimises it, 0 copies all decisions.
                def diff(r,k):
                    real=int(r[k]==1)
                    alt=real if s==0 else int((k=='self')==(s<0))
                    return real-alt
                return sum(diff(r,'self')-diff(r,control) for r in g)
            gap=sum(int(r['self']==1)-int(r[control]==1) for r in g)
            assert total(-1)==gap-n and total(0)==0 and total(1)==gap+n
            W.append(dict(model=m,lang=l,cue=c,place=p,control=control,N=n,observed=gap,
                          lower=total(-1),copy=total(0),upper=total(1),repair_lo=0,repair_hi=sum(r['strict'] for r in g)))
    write('bornes',W)
    # Minimum individual edits to restore a single scalar propensity with two
    # monotone deterministic thresholds. A mismatch edit may change one endpoint.
    import csv
    rows=list(csv.DictReader((D/'conjonctions.csv').read_text('utf8').splitlines()))
    for (m,l),g in group(rows,'model','lang').items():
        for gate in ['none','recall']:
            a=[r for r in g if gate=='none' or int(r['recall'])]
            u=sum(int(r['strict_self'])==1 and int(r['strict_reg'])==0 for r in a)
            v=sum(int(r['strict_self'])==0 and int(r['strict_reg'])==1 for r in a)
            def edits(t):
                return min(sum(int(r['strict_self'])==i and int(r['strict_reg'])!=i for r in t) for i in both)
            K.append(dict(model=m,lang=l,gate=gate,N=len(a),cue_only=u,register_only=v,
                       overlap=sum(int(r['joint']) for r in a),edits=edits(a),
                       with_j_h=sum(edits(t) for t in group(a,'j','h').values()),
                       with_letter=sum(edits(t) for t in group(a,'j').values())))
    write('emboitement',K)
if __name__=='__main__':main()
