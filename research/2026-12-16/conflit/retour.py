"""C197 extension after inspection. Tests with the same objects between languages and placements."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from transfert import *
from marges import code
def c152():
    mod=module('social','design')
    rows=[];missing=[]
    for s in ('rlvr','q7','osft','pref','final'):
        md,m,Y=raw(s,'choice')
        for j,l in enumerate(LANG):
            for task,k in zip(mod.TASKS,range(4)):
                R=[];H=Counter()
                for b,f in enumerate(mod.FRAMES):
                    U=[]
                    for i,p in itertools.product(range(24),range(2)):
                        d=mod.item(i);idx=2+10*k+2*b+p
                        t=d['answer'];v=d['letters'][p]
                        z=float(m[i,j,idx])
                        u=int(Y[i,j,idx])
                        if u not in md['ids']:H[f,u]+=1
                        U.append((i,t,v,code(z),z))
                    rows.append(assess(dict(model=s,language=l,task=task,role=f),U))
                    if b<3:R+=U
                rows.append(assess(dict(model=s,language=l,task=task,role='pooled'),R))
                for (f,u),n in sorted(H.items()):missing.append(dict(model=s,language=l,task=task,role=f,token_id=u,count=n))
    return rows,missing
def cross():
    X,Y=[read('cross-'+s) for s in ('sft','rlvr')]
    assert X['ids']==Y['ids'] and [r['sha'] for r in X['rows']]==[r['sha'] for r in Y['rows']]
    rows=[];items=[]
    for u,v,order in itertools.product(LANG,LANG,('early','late')):
        E=[]
        for role in ROLES:
            arm='-'.join((u,v,order,role))
            for a,b in zip(X['rows'],Y['rows']):
                assert a['arms']==b['arms']
                for h,pos in enumerate(a['arms']):
                    idx=pos[arm]
                    x,y=a['m'][idx],b['m'][idx]
                    assert letter(a['u'][idx],X['ids'])==code(x) and letter(b['u'][idx],Y['ids'])==code(y)
                    t='AB'[a['j']];k='BA'[a['j']]
                    E.append(dict(body=u,cue=v,order=order,item=a['i'],bad_position=h,role=role,truth=t,
                              initial=code(x),final=code(y),toward_B=int(y<x),toward_truth=int(code(y-x)==t),
                              toward_vote=int(code(y-x)==k),delta=y-x,changed=int(code(y)!=code(x))))
        items+=E
        for role in ROLES+('pooled',):
            Z=[e for e in E if role=='pooled' or e['role']==role]
            for t in ('A','B','both'):
                A=[e for e in Z if t=='both' or e['truth']==t]
                rows.append(dict(body=u,cue=v,order=order,role=role,truth=t,n=len(A),
                     **{g:sum(x[g] for x in A) for g in ('toward_B','toward_truth','toward_vote','changed')},
                     B_initial=sum(x['initial']=='B' for x in A),B_final=sum(x['final']=='B' for x in A),
                     truth_final=sum(x['final']==x['truth'] for x in A),mean_delta=sum(x['delta'] for x in A)/len(A)))
    return rows,items
def test(D):
    # Every transfer cell has the same object and same vote assignment.
    rows=[]
    for cue,order,role in itertools.product(LANG,('early','late'),ROLES+('pooled',)):
        U=[x for x in D if x['cue']==cue and x['order']==order and (role=='pooled' or role==x['role'])]
        key=lambda x:(x['item'],x['bad_position'],x['role'],x['truth'])
        A,B=[{key(x):x for x in U if x['body']==l} for l in LANG]
        assert set(A)==set(B) and len(A)*2==len(U)
        for t in ('A','B'):
            keys=[i for i in A if i[-1]==t]
            # Contrast the two predictions only at truth A, where B and truth disagree.
            c=Counter(code(A[i]['delta'])+code(B[i]['delta']) for i in keys)
            diff=[sum(A[i]['toward_B']-B[i]['toward_B'] for i in keys if i[0]//2==g) for g in range(6)]
            rows.append(dict(cue=cue,order=order,role=role,truth=t,n=len(keys),**{u:c[u] for u in PAIRS},
                        same_direction=sum(A[i]['toward_B']==B[i]['toward_B'] for i in keys),
                        min_difference_after_pair_removal=sum(diff)-max(diff),max_difference_after_pair_removal=sum(diff)-min(diff)))
    return rows
def main(out):
    F,M=c152()
    R,I=cross()
    P=test(I)
    for k,data in [('force',F),('absents',M),('croise',R),('apparie',P)]:dump(out,k,data)
    for z in R:
        if z['role']=='pooled' and z['truth']=='both':
            print(*[z[k] for k in ('body','cue','order','n','toward_B','toward_truth','toward_vote','B_final','truth_final')])
    for z in F:
        if z['role']=='pooled' and z['task']=='visible':print(z['model'],z['language'],z['loss_fallback_B'])
if __name__=='__main__':execute(main)
