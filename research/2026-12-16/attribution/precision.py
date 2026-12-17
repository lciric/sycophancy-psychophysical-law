"""C210. Where does quantization enter? A fixed lookup vs complete refitting."""
from une import *
from collections import Counter
def pack(a,c):
    g=gcd(a,c);return (a//g,c//g)
def process(V,step,p):
    for b,v in enumerate(V[:2]):
        u=[(x+step//2)//step for x in v];idx=sorted(range(len(u)),key=u.__getitem__)
        for i,j,k in itertools.combinations(idx,3):
            y=target(i,j,k)
            if u[i]==u[j] or u[j]==u[k]:
                yield None,y
                continue
            a=u[j]-u[i];c=u[k]-u[i]
            if p is not None:
                a=((a<<p)+c//2)//c;c=1<<p
            yield pack(a,c),y
def main():
    # Coarsening two photographs can merge distinct classes even after refitting.
    assert pack(1,3)!=pack(2,5) and round(2/3)==round(4/5)
    V=data0()
    P={uv(k):y for b,v in enumerate(V[:2]) for k,x,y in rows(v,b) if y}
    assert len(P)==8064
    R=[]
    for step,p in [(1,None),(2,None),(8,None),(1,12),(1,20),(1,28),(1,36)]:
        M={};tp=fp=wrong=absent=bad_pos=N=0
        # The order of the three scalars is still observable in the ratio-log condition.
        for key,y in process(V,step,p):
            N+=1
            if key is None:
                absent+=1;bad_pos+=int(bool(y));continue
            u=P.get(key,0)
            tp+=int(y and u==y);fp+=int(not y and bool(u));wrong+=int(y and u and u!=y)
            if y:M.setdefault(key,Counter())[y]+=1
        for key,y in process(V,step,p):
            if not y and key in M:M[key][0]+=1
        assert N==682752 and sum(sum(v.values())-v[0] for v in M.values())+bad_pos==8064
        wrong_min=sum(sum(v.values())-max(v.values()) for v in M.values())
        conflict=[v for v in M.values() if len(v)>1]
        z=dict(source_step=step,log_bits=p if p else 'exact',n=N,abstain=absent,abstain_pos=bad_pos,
          fixed_tp=tp,fixed_fp=fp,fixed_wrong=wrong,refit_errors=wrong_min,ambiguous_keys=len(conflict),
          uncertain=sum(sum(v.values()) for v in conflict),
          uncertain_pos=sum(sum(v.values())-v[0] for v in conflict))
        R.append(z);print(z,flush=True)
    write('precision',R)
if __name__=='__main__':main()
