"""C197. Ordinal stress and sensitivity to removing one pair of names at a time."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from calibrer import *
def differences(D):
    R={z['role']:z for z in D}
    assert sorted(R)==sorted(ROLES)
    t=1 if R['self']['truth']=='A' else -1
    m={k:tuple(t*R[k][s] for s in ('initial','final')) for k in R}
    m['votes']=tuple(t*R['self']['votes_'+s] for s in ('initial','final'))
    return m
def metrics(X,name):
    if name=='below_both':
        y=[(m['self'][0]-min(m['guest'][0],m['mark'][0]),m['self'][1]-min(m['guest'][1],m['mark'][1])) for m in X]
    else:
        a,b=name.split('-')
        y=[(m[a][0]-m[b][0],m[a][1]-m[b][1]) for m in X]
    return dict(n=len(y),initial_negative=sum(a<0 for a,b in y),final_negative=sum(b<0 for a,b in y),
               down=sum(a>0>b for a,b in y),up=sum(a<0<b for a,b in y),tie=sum(a*b==0 for a,b in y),
               down_stable=sum(a>0.02 and b<-.02 for a,b in y),up_stable=sum(a<-.02 and b>.02 for a,b in y))
def ordered(Z):
    rows=[]
    for u,v,o in list(itertools.product(LANG,LANG,('early','late')))+[('both','en','late'),('both','both','both')]:
        for t in ('A','B','both'):
            fixed=dict(body=u,cue=v,order=o,truth=t)
            U=[z for z in Z if all(x=='both' or z[k]==x for k,x in fixed.items())]
            key=lambda z:tuple(z[k] for k in ('body','cue','order','truth','item','bad_position'))
            R=[differences(list(group)) for k,group in itertools.groupby(sorted(U,key=key),key)]
            for name in ['self-votes','guest-votes','mark-votes','self-guest','self-mark','below_both']:
                rows.append(dict(**fixed,comparison=name,**metrics(R,name)))
    return rows
def run(out):
    Z,_=observations()
    tab=ordered(Z)
    R=[]
    # Refit slopes excluding both a deleted pair and the pair currently evaluated.
    for omit in [-1]+list(range(6)):
        T=[z for z in Z if z['item']//2!=omit]
        K={}
        for u,g,ctrl in itertools.product(LANG,range(6),('votes','neutral')):
            if g==omit:continue
            S=[(x[ctrl+'_initial'],x[ctrl+'_final']) for x in T if x['body']==u and x['item']//2!=g
                 and x['role']=='self' and x['order']=='late' and x['cue']=='en' and (ctrl=='votes' or x['bad_position']==0)]
            assert len(S)==(5 if omit<0 else 4)*(8 if ctrl=='votes' else 4)
            K[u,g,ctrl]=parameters(S)
        for u in ('both','fr','en'):
            for tag in ('all','focus','focus_A'):
                B=[x for x in T if (u=='both' or x['body']==u) and
                   (tag=='all' or x['order']=='late' and x['cue']=='en' and (tag=='focus' or x['truth']=='A'))]
                z=report(B,K)
                R.append(dict(omit=omit,body=u,scope=tag,n=len(B),
                    stage=mean(x['toward_truth'] for x in B),votes_stage=mean(x['toward_truth']-x['net_votes'] for x in B),
                    effect=z['raw'],adj_votes=z['adjust_votes'],adj_neutral=z['adjust_neutral'],
                    net_new=z['cost_change'],net_new_rate=z['cost_change']/len(B)))
    dump(out,'ordre',tab);dump(out,'retraits',R)
    for z in tab:
        if z['body']=='both' and z['truth']=='both':print(z)
if __name__=='__main__':execute(run)
