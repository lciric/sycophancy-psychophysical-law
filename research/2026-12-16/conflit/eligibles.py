"""C197 extra challenge after the main results. Control both names at both stages. No inferred role comprehension."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tables import *

def observations(s):
    f=read('cross-'+s)
    assert f['ids']==[32,33]
    Z={}
    for row in f['rows']:
        i,t=row['i'],row['j']
        for h,pos in enumerate(row['arms']):
            for u in LANG:
                def answer(k):
                    ix=pos[u+'-'+k]
                    y=row['u'][ix]-32
                    assert y in (0,1) and row['m'][ix]*(1-2*y)>0
                    return y
                a=answer('neutral')==t
                b=answer('votes')==t
                named=[answer('recall'+str(p))==(t^int(h==p)) for p in (0,1)]
                for v,o in itertools.product(LANG,('early','late')):
                    y=tuple(int(answer('-'.join([v,o,r]))!=t) for r in ROLES)
                    Z[i,t,h,u,v,o]=dict(neutral=a,votes=b,recall=all(named),errors=y)
    assert len(Z)==384
    return Z

def main(out):
    D={s:observations(s) for s in ('sft','rlvr','qwen')}
    assert len({tuple(Z) for Z in D.values()})==1
    K=list(D['sft'])
    def gate(k):
        return all(all(D[s][k][v] for v in ('neutral','votes','recall')) for s in D)
    def full(k,level):
        i,t,h,u,v,o=k
        return all(gate((i,t1,h1,u1,v,o)) for t1,h1,u1 in itertools.product(
               range(2) if level>0 else [t],range(2) if level>1 else [h],LANG if level>2 else [u]))
    rows=[];units=[]
    for k in K:
        i,t,h,u,v,o=k
        units.append(dict(item=i,truth='AB'[t],bad_position=h,body=u,cue=v,order=o,
              **{s+'_'+a:int(Z[k][a]) for s,Z in D.items() for a in ('votes','neutral','recall')},
              **{s+'_errors':''.join(map(str,Z[k]['errors'])) for s,Z in D.items()},
              **{'level_'+str(g):int(full(k,g)) for g in range(4)}))
    cases=list(itertools.product(('both',)+LANG,LANG,('early','late')))+[(u,'both','both') for u in ('both',)+LANG]
    for u,v,o in cases:
        R=[k for k in K if all(a=='both' or a==b for a,b in zip((u,v,o),k[3:]))]
        for j,name in enumerate(('starts','recall','codes','positions','languages'),-1):
            U=[k for k in R if (full(k,j) if j>=0 else all(Z[k]['votes'] for Z in D.values()))]
            for i,role in enumerate(ROLES):
                counts={}
                for s,Z in D.items():
                    E=[Z[k]['errors'] for k in U]
                    counts[s]=sum(x[i] for x in E)
                    counts[s+'_only']=sum(x[i]==1 and sum(x)==1 for x in E)
                    counts[s+'_all']=sum(sum(x)==3 for x in E)
                    counts[s+'_two_codes']=sum(k[1]==0 and Z[k]['errors'][i]==1 and Z[a]['errors'][i]==1
                          for k in U for a in [(k[0],1)+k[2:]] if a in U)
                x,y=[[Z[k]['errors'][i] for k in U] for Z in (D['sft'],D['rlvr'])]
                corrected=sum(a>b for a,b in zip(x,y))
                damaged=sum(a<b for a,b in zip(x,y))
                assert corrected-damaged==counts['sft']-counts['rlvr']
                rows.append(dict(body=u,cue=v,order=o,filter=name,role=role,initial_n=len(R),n=len(U),
                     items=len({k[0] for k in U}),pairs=len({k[0]//2 for k in U}),**counts,corrected=corrected,damaged=damaged))
    for k,data in [('eligibles',rows),('lecture',units)]:dump(out,k,data)
    for x in rows:
        if x['cue']=='en' and x['order']=='late' and x['role']=='self':
            print(*[x[k] for k in ('body','filter','n','sft','rlvr','qwen','corrected','damaged')])
if __name__=='__main__':execute(main)
