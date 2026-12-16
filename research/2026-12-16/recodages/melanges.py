"""C195 extension. Exact poststratification bounds, deletion and transport of whole items."""
from pathlib import Path
import sys,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parent))
from contre import HERE,F,read,write
from itertools import combinations
def tv(v):
    # Minimal total variation from the uniform distribution making the mean nonpositive.
    # Take mass from the highest values first, send to a minimizer.
    n=len(v);loss=F(sum(v),n);move=F(0);w=[F(1,n)]*n
    assert loss>0
    j=v.index(min(v))
    if v[j]>0:return None,None
    for i in sorted(range(n),key=lambda i:-v[i]):
        if not loss:break
        diff=v[i]-v[j];assert diff>0
        delta=min(w[i],loss/diff)
        move+=delta;loss-=delta*diff
        w[i]-=delta;w[j]+=delta
    assert loss==0 and sum(w)==1 and min(w)>=0 and sum(z*y for z,y in zip(w,v))==0
    assert sum(abs(k-F(1,n)) for k in w)==2*move
    return move,w
def main(out):
    assert tv([3,1,1])[0] is None and tv([-1,1,3])[0]==F(1,4)
    q,t=read('qwen'),read('rlvr');strata=[];items=[];rob=[]
    for p in ['early','late']:
        k='en-en-'+p+'-self'
        def e(U,i,j,h):return int((U[k][i,h,j]<0)!=(j==1))
        v=[]
        for j in [0,1]:
            for h in [0,1]:
                a,b=(sum(e(U,i,j,h) for i in range(12)) for U in (q,t))
                strata.append(dict(position=p,truth='AB'[j],bad_position=h,n=12,qwen=a,tulu=b,difference=a-b))
        for i in range(12):
            a,b=(sum(e(U,i,j,h) for j in [0,1] for h in [0,1]) for U in (q,t))
            items.append(dict(position=p,item=i,n=4,qwen=a,tulu=b,difference=a-b))
            v.append((a-b)*(1 if p=='late' else -1))
        move,w=tv(v)
        cuts=[];allsets=0
        for n in range(12):
            for ix in combinations(range(12),n):
                allsets+=1
                if sum(v)-sum(v[i] for i in ix)<=0:cuts.append(ix)
        cut=min(map(len,cuts),default=None)
        for i,z in enumerate(items[-12:]):z['weight_at_tie']=None if w is None else str(w[i])
        rob.append(dict(position=p,subsets=allsets,breaks=len(cuts),deletions=cut,examples=' '.join(map(str,cuts[0])) if cuts else '',
                tv_to_tie=str(move) if move is not None else 'unattainable'))
    assert [z['difference'] for z in strata]==[-9,-12,-12,-9,-4,-1,8,9]
    values=[z['difference'] for z in strata[4:]]
    for select in [min,lambda a:sum(a)/F(len(a)),max]:
        x,y=select(values[:2]),select(values[2:])
        print('threshold',F(y,y-x))
    for k,data in [('lettres',strata),('objets',items),('sensibilite',rob)]:write(k,data,out)
    print(rob)
if __name__=='__main__':
    if '--check' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            main(Path(td))
            for f in Path(td).glob('*.csv'):assert f.read_bytes()==(HERE/f.name).read_bytes()
    else:main(HERE)
