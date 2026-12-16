"""C197 extra challenge. Exact ranking thresholds for mixtures using the same balanced contexts, including leave-outs."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ordre_roles import *
from fractions import Fraction as F

def root(x,y):
    # Error difference for p share English, (1-p) French
    return F(-y,x-y) if x!=y and x*y<=0 else None

def main(out):
    assert root(-2,1)==F(1,3) and root(1,2)==None
    assert root(0,0)==None and root(1,0)==0
    S,T,Q=[observations(s) for s in ('sft','rlvr','qwen')]
    def gate(k):
        return all(all(M[k][v] for v in ('neutral','votes','recall')) for M in (S,T,Q))
    U=[k[:3] for k in S if k[3:]==('en','en','late') and all(gate(k[:3]+tail)
                    for tail in itertools.product(LANG,LANG,('early','late')))]
    assert len(set(U))==len(U)
    def score(i,M,u,v,o,target):
        return primary(M[i+(u,v,o)]['errors'],target)
    rows=[];items=[];zones=[]
    for v,o in itertools.product(LANG,('early','late')):
        for omit in range(-1,6):
            R=[k for k in U if k[0]//2!=omit]
            deltas={}
            for t in ('total','exclusive','shared','common'):
                key=dict(cue=v,order=o,omit=omit,metric=t,n=len(R))
                z={}
                for u in LANG:
                    a,b=[[score(k,M,u,v,o,t) for k in R] for M in [T,Q]]
                    z['t_'+u]=sum(a);z['q_'+u]=sum(b);z['diff_'+u]=sum(b)-sum(a)
                    if omit<0:
                        for k,x,y in zip(R,a,b):
                            items.append(dict(cue=v,order=o,metric=t,item=k[0],truth='AB'[k[1]],bad_position=k[2],body=u,
                                              tulu=x,qwen=y))
                x,y=z['diff_en'],z['diff_fr'];p=root(x,y)
                deltas[t]=(x,y)
                rows.append(dict(**key,**z,tie_fraction=str(p) if p!=None else '',
                       tie_english=float(p) if p!=None else '',equal_mix=(x+y)/(2*len(R))))
            for h in range(2):
                assert deltas['total'][h]==deltas['exclusive'][h]+deltas['shared'][h]
            def d(t,p):
                x,y=deltas[t]
                return (p*x+(1-p)*y)/len(R)
            cuts=sorted({F(0),F(1)}|{p for t in ('total','exclusive') if (p:=root(*deltas[t]))!=None})
            for a,b in zip(cuts,cuts[1:]):
                p=(a+b)/2
                zones.append(dict(cue=v,order=o,omit=omit,n=len(R),lower=str(a),upper=str(b),
                       tulu_higher_total=int(d('total',p)<0),qwen_higher_exclusive=int(d('exclusive',p)>0),
                       opposite=int(d('total',p)*d('exclusive',p)<0)))
    for k,data in [('melange',rows),('frontieres',zones),('appariements_langues',items)]:dump(out,k,data)
    for r in rows:
        if r['order']=='early' and r['metric'] in ('total','exclusive') and r['cue']=='en':print(r)
if __name__=='__main__':execute(main)
