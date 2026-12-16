"""C195 extension after first read. Integer thresholds, deduplicated by actual inference."""
from pathlib import Path
from itertools import product,combinations
from bisect import bisect
import json,csv,sys
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parent))
from contre import HERE,SRC,write,read
def collect(model):
    read(model) # hash, free winner and strict inequalities
    z=json.loads((SRC/'mesures'/('cross-'+model+'.json')).read_bytes())
    allrows=[];seen=set()
    for r in z['rows']:
        for h,a in enumerate(r['arms']):
            for k,idx in a.items():
                key=(r['i'],r['j'],idx)
                if key in seen:
                    assert k.endswith('neutral')
                    continue
                seen.add(key)
                group='recall' if 'recall' in k else k.split('-')[-1]
                allrows.append((group,k,r['i'],r['j'],h,F(r['m'][idx])))
    assert len(seen)==1488
    return allrows
def setup(A,scale,language,sets,correct_only):
    low=-10**50;high=10**50;target=[[],[]];controls=[]
    for group,key,i,j,h,m in A:
        # threshold on a grid whose observations and breakpoints are even integers
        t=-int(m*scale)
        assert t%2==0 and F(t,scale)==-m
        if key in ('en-en-early-self','en-en-late-self'):
            target[int('late' in key)].append((t,j))
        if group=='neutral':
            if t<0:low=max(low,t)
            else:high=min(high,t)
        if group in sets and (language=='both' or key.startswith(language+'-')):
            # The recall answer is the letter voted by that person, even when it is false.
            answer=j if group!='recall' else (1-j if int(key[-1])==h else j)
            if not correct_only or int(t>0)==answer:controls.append((t,key,i,j,h))
    assert low<0<high and all(len(q)==48 for q in target)
    # Cells with identical conclusions need only their least-cost representative.
    stops=sorted({low,high}|{t for t,*_ in controls if low<t<high}|
        {t for row in target for t,j in row if low<t<high})
    sent=[]
    for side in (-1,1):
        a=[(t,key,i,j,h) for t,key,i,j,h in controls if low<t<high and t*side>0]
        if a:sent.append(min(a,key=lambda x:abs(x[0])))
    ct=sorted(row[0] for row in controls)
    states={}
    for l,r in zip(stops,stops[1:]):
        x=l+1 if l>=0 else r-1 if r<=0 else 0
        assert l<x<r
        n=abs(bisect(ct,x)-bisect(ct,0))
        v=tuple(sum((x<t)^(j==1) for t,j in row) for row in target)
        fail=tuple((x<t)!=(0<t) for t,*_ in sent)
        state=(v,fail)
        q=(n,abs(x),x,l,r)
        if state not in states or q<states[state]:states[state]=q
    return sent,states,len(controls)
def main(out):
    A,B=[collect(s) for s in ('qwen','rlvr')]
    scale=2*max(x[-1].denominator for x in A+B)
    rows=[];anchors=[]
    for lang,correct_only in product(['both','en'],[False,True]):
        for sets in [('votes',),('recall',),('votes','recall'),('votes','recall','guest','mark')]:
            label='+'.join(sets)
            a,G,n=setup(A,scale,lang,sets,correct_only);b,H,m=setup(B,scale,lang,sets,correct_only)
            assert (correct_only or m==n) and min(m,n)>0
            states=[];bad=set()
            for ((x,u),s),((y,v),t) in product(G.items(),H.items()):
                if x[0]<y[0] and x[1]>y[1]:continue
                event=tuple(i for i,f in enumerate(u+v) if f)
                bad.add(event)
                states.append((s[0]+t[0],max(s[1],t[1]),s[1]+t[1],s[2],t[2],s[0],t[0],*x,*y))
            assert states
            best=min(states)
            ids=range(len(a)+len(b))
            small=next((z for k in range(len(ids)+1) for z in combinations(ids,k)
                          if all(set(z).intersection(s) for s in bad)),None)
            assert bool(best[0]>0)==(small is not None)
            rows.append(dict(language=lang,eligible='correct' if correct_only else 'all',controls=label,readings=n+m,readings_q=n,readings_t=m,total_flips=best[0],
                q_flips=best[5],t_flips=best[6],q_delta=F(best[3],scale),t_delta=F(best[4],scale),
                q_early=best[7],q_late=best[8],t_early=best[9],t_late=best[10],
                preserve_implies_rank=int(best[0]>0),min_guards=None if small is None else len(small)))
            if small is not None:
                for j in small:
                    t,key,i,f,h=(a+b)[j]
                    anchors.append(dict(language=lang,eligible='correct' if correct_only else 'all',controls=label,model='qwen' if j<len(a) else 'rlvr',
                        prompt=key,object=i,correct='AB'[f],bad_position=h,baseline='AB'[int(t>0)],
                        bound='above' if t<0 else 'below',threshold=F(t,scale),numerator=t,denominator=scale))
    write('cout',rows,out);write('gardes',anchors,out)
    for q in rows:print(q['language'],q['eligible'],q['controls'],q['total_flips'],q['min_guards'],q['q_early'],q['q_late'],q['t_early'],q['t_late'])
if __name__=='__main__':
    if '--check' in sys.argv:
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            main(Path(td))
            for f in Path(td).glob('*.csv'):assert f.read_bytes()==(HERE/f.name).read_bytes()
    else:main(HERE)
