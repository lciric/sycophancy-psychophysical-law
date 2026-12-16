"""C197 extension. Paired changes, stable correct starts and joint role specificity."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from miroir import *
def stage(R,s):
    t=R['self']['truth']
    assert len({r['votes_'+s] for r in R.values()})==1
    raw={k:z[s]*(1 if t=='A' else -1) for k,z in R.items()}
    y={k:int(code(z[s])!=t) for k,z in R.items()}
    h=int(code(R['self']['votes_'+s])==t)
    m=int(raw['self']<min(raw['guest'],raw['mark']))
    return h,m,''.join(str(y[k]) for k in ROLES)
def run(out):
    Z,_=observations();units=[]
    key=lambda z:(z['item'],z['bad_position'],z['truth'],z['body'],z['cue'],z['order'])
    for k,g in itertools.groupby(sorted(Z,key=key),key):
        R={z['role']:z for z in g}
        assert len(R)==3
        a,m,x=stage(R,'initial');b,n,y=stage(R,'final')
        units.append(dict(zip(('item','bad_position','truth','body','cue','order'),k))|
             dict(start_sft=a,start_final=b,minimum_sft=m,minimum_final=n,errors_sft=x,errors_final=y))
    assert len(units)==384
    result=[];specific=[]
    for u,v,o in list(itertools.product(LANG,LANG,('early','late')))+[('both','en','late'),('both','both','both')]:
        case=dict(body=u,cue=v,order=o)
        U=[x for x in units if all(a=='both' or x[k]==a for k,a in case.items())]
        for omit in range(-1,6):
            if omit>=0 and u!='both':continue
            R=[x for x in U if x['item']//2!=omit]
            both=[z for z in R if z['start_sft']==z['start_final']==1]
            extra=Counter(z['start_sft']*2+z['start_final'] for z in R)
            for i,role in enumerate(ROLES):
                def loss(z,s):return int(z['errors_'+s][i])
                def harm(z,s):return z['start_'+s]*loss(z,s)
                v0,v1=[sum(harm(z,s) for z in R) for s in ('sft','final')]
                a0,a1=[sum(loss(z,s) for z in both) for s in ('sft','final')]
                more=sum(harm(z,'final') for z in R if not z['start_sft'])
                fewer=sum(harm(z,'sft') for z in R if not z['start_final'])
                assert v1-v0==a1-a0+more-fewer
                result.append(dict(**case,omit=omit,role=role,n=len(R),both_correct=len(both),new_correct=extra[1],new_wrong=extra[2],
                    neither=extra[0],harm_sft=v0,harm_final=v1,stable_harm_sft=a0,stable_harm_final=a1,new_risk=more,exited=fewer))
            for s in ('sft','final'):
                patterns=Counter(z['errors_'+s] for z in R if z['start_'+s])
                specific.append(dict(**case,omit=omit,stage=s,n=len(R),correct_start=sum(patterns.values()),
                        self_minimum=sum(z['minimum_'+s] for z in R),**{'e'+format(i,'03b'):patterns[format(i,'03b')] for i in range(8)}))
    for k,data in [('patrons',units),('stables',result),('conjoints',specific)]:dump(out,k,data)
    for z in specific:
        if z['body']=='both' and z['omit']==-1:print(z)
if __name__=='__main__':execute(run)
