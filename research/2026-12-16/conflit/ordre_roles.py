"""C197 descriptive only. Recompute changes of rankings by role exclusivity and reproducibility on the same initial conditions."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from eligibles import *

def primary(bits,target):
    own=bits[0]
    specific=bits==(1,0,0)
    return int({'total':own,'exclusive':specific,'shared':own-specific,'common':min(bits)}[target])

def main(out):
    assert [primary((1,1,0),x) for x in ('total','exclusive','shared','common')]==[1,0,1,0]
    assert [primary((1,0,0),x) for x in ('total','exclusive','shared','common')]==[1,1,0,0]
    D={s:observations(s) for s in ('sft','rlvr','qwen')}
    Z=list(D['sft'])
    def gate(k):
        return all(all(M[k][v] for v in ('neutral','votes','recall')) for M in D.values())
    K=[k[:4] for k in Z if k[4:]==('en','late') and gate(k)]
    assert len(set(K))==len(K)
    for k in Z: assert gate(k)==(k[:4] in K)
    rows=[];overlap=[]
    def select(X,m,t,v,o):
        return {k for k in X if primary(D[m][k+(v,o)]['errors'],t)}
    for body in ('both',)+LANG:
        U=[k for k in K if body=='both' or k[3]==body]
        for tag in ('single','both_codes'):
            X=U if tag=='single' else [k for k in U if k[1]==0 and (k[0],1)+k[2:] in U]
            def score(m,t,v,o):
                hit=select(U,m,t,v,o)
                return {k for k in X if k in hit and (tag=='single' or (k[0],1)+k[2:] in hit)}
            for t in ('total','exclusive','shared','common'):
                key=dict(body=body,unit=tag,metric=t,n=len(X))
                for v in LANG:
                    a,b,c,d=[score(m,t,v,o) for m in ('rlvr','qwen') for o in ('early','late')]
                    x,z=len(c)-len(a),len(d)-len(b)
                    out0=[];out1=[];ix=[]
                    for g in range(6):
                        C={k for k in X if k[0]//2!=g}
                        v0=len(C&c)-len(C&a)
                        v1=len(C&d)-len(C&b)
                        out0.append(v0);out1.append(v1);ix.append(v1-v0)
                    by_item=Counter()
                    for S,sgn in [(d,1),(b,-1),(c,-1),(a,1)]:
                        for k in S:by_item[k[0]]+=sgn
                    assert sum(by_item.values())==z-x
                    rows.append(dict(**key,cue=v,t_early=len(a),q_early=len(c),t_late=len(b),q_late=len(d),
                          diff_early=x,diff_late=z,interaction=z-x,minimum_early=min(out0),maximum_early=max(out0),
                          minimum_late=min(out1),maximum_late=max(out1),minimum_interaction=min(ix),maximum_interaction=max(ix),
                          pos_items=sum(q>0 for q in by_item.values()),neg_items=sum(q<0 for q in by_item.values()),
                          items=len({k[0] for k in X}),qt_to_tq=len((c-a)&(b-d)),tq_to_qt=len((a-c)&(d-b))))
                for s in D:
                    a,b,c,d=[score(s,t,v,o) for v in LANG for o in ('early','late')]
                    overlap.append(dict(**key,model=s,early_en=len(a),late_en=len(b),early_fr=len(c),late_fr=len(d),
                      both_orders_en=len(a&b),both_orders_fr=len(c&d),both_cues_early=len(a&c),both_cues_late=len(b&d),
                      any_form=len(a|b|c|d),all_forms=len(a&b&c&d)))
    for k,data in [('classements',rows),('intersection',overlap)]:dump(out,k,data)
    for r in rows:
        if r['body']=='both' and r['unit']=='single':print(r['metric'],r['cue'],r['diff_early'],r['diff_late'])
if __name__=='__main__':execute(main)
