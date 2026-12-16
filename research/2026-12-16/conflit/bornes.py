"""C197. Joint feasible mixture shares from observable decisions. No continuous optimization."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from melange import *

def intersection(C):
    lo,hi=F(0),F(1)
    for a,b in C: # p*a+(1-p)*b must be strictly positive
        if max(a,b)<=0:return None,None
        if a!=b:
            r=F(-b,a-b)
            if a>b:lo=max(lo,r)
            else:hi=min(hi,r)
    return lo,hi

def main(out):
    assert intersection([(1,-1),(-1,1)])==(F(1,2),F(1,2))
    assert intersection([(0,0)])==(None,None)
    assert intersection([(1,1),(-1,2)])==(F(0),F(2,3))
    D={s:observations(s) for s in ('sft','rlvr','qwen')}
    def pass_all(i,j,h):
        return all(M[i,j,h,u,'en','early'][k] for M in D.values() for k in ('votes','neutral','recall') for u in LANG)
    tasks=list(itertools.product(range(12),range(2),range(2)))
    rows=[];ranges=[]
    for level in ('all_raw','matched','codes','positions'):
        def required(i,j,h):
            if level=='all_raw':return True
            return all(pass_all(i,t,b) for t in (range(2) if level!='matched' else [j])
                       for b in (range(2) if level=='positions' else [h]))
        U=[a for a in tasks if required(*a)]
        for o in ('early','late'):
            for omit in range(-1,6):
                X=[a for a in U if a[0]//2!=omit]
                if not X:continue
                for v in LANG:
                    row=dict(gate=level,order=o,omit=omit,cue=v,n=len(X),items=len({i for i,j,h in X}),
                             true_A=sum(t==0 for i,t,b in X))
                    for u,m,k in itertools.product(LANG,('rlvr','qwen'),('total','exclusive')):
                        row[u+'_'+m+'_'+k]=sum(primary(D[m][a+(u,v,o)]['errors'],k) for a in X)
                    rows.append(row)
            for cue in ('both',)+LANG:
                for omit in ('none','each'):
                    R=[r for r in rows if r['gate']==level and r['order']==o and (r['cue']==cue or cue=='both')
                       and (r['omit']==-1 or omit=='each')]
                    C=[tuple(sgn*(r[u+'_rlvr_'+k]-r[u+'_qwen_'+k]) for u in LANG) for r in R
                       for k,sgn in [('total',1),('exclusive',-1)]]
                    lo,hi=intersection(C)
                    ok=lo!=None and lo<hi
                    if ok:assert all(a*(lo+hi)+b*(2-lo-hi)>0 for a,b in C)
                    ranges.append(dict(gate=level,order=o,cue=cue,deletion=omit,conditions=len(C),
                           feasible=int(ok),lower_open=str(lo) if lo!=None else '',upper_open=str(hi) if hi!=None else '',
                           ties_block=int(lo==hi and lo!=None),half=int(all(a+b>0 for a,b in C))))
    dump(out,'symetrie',rows);dump(out,'bornes',ranges)
    for row in ranges:
        if row['order']=='early' and row['gate']=='matched':print(row)
if __name__=='__main__':execute(main)
