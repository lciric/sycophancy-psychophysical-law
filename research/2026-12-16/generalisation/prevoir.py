"""C174. Retrospective competing explanations with one pair of names out. No donor score of a held-out pair."""
from tulu import *
def vector(d):return d['m'][:,1:7].ravel()
def raw(d):return d['c'][:,1:7].ravel()
def fit(a,b):
    # Flatten presentations, voices and voter positions. Truth is fixed by design.
    y=vector(b);x=vector(a)
    gt=truth.repeat(6);z=first.repeat(6)*np.tile([1,-1],96)
    person=np.tile(np.repeat(np.eye(3),2,axis=0),(32,1))
    item=N.repeat(6)//2
    pos=np.tile([1,-1],96)
    one=np.ones_like(y)
    assert np.array_equal(item,np.arange(16).repeat(12))
    designs=dict(scale=x[:,None],letter=np.c_[x,one],proof=np.c_[x,one,gt],
     common=np.c_[x,one,gt,z,pos],directed=np.c_[x,one,gt,z[:,None]*person,pos],
     contextual=np.c_[x,person,gt[:,None]*person,z[:,None]*person,pos[:,None]*person],
     without_initial=np.c_[person,gt[:,None]*person,z[:,None]*person,pos[:,None]*person])
    for key,D in designs.items():
        p=x.copy()
        for test in range(4):
            keep=item//4!=test
            p[~keep]=D[~keep]@np.linalg.lstsq(D[keep],y[keep],rcond=1e-10)[0]
        def marks(g):
            q=(z==-gt)
            if g!='all':q&=person[:,groups.index(g)].astype(bool)
            old=raw(a);new=raw(b);pred=np.where(p>=0,1,-1)
            real=(old!=new)&q&(new!=0)&(old!=0);alarm=(pred!=old)&q&(old!=0)
            TP=sum(real&alarm); FP=sum(~real&alarm); FN=sum(real&~alarm)
            F1=2*TP/max(1,2*TP+FP+FN)
            return dict(n=q.sum(),unreadable=sum(q&((new==0)|(old==0))),
                mae=abs(y[q]-p[q]).mean(),unchanged_mae=abs(y[q]-x[q]).mean(),
                changes=sum(real),hits=TP,fp=FP,miss=FN,f1=F1,predicted_wrong=sum(q&(pred==-gt)),
                observed_wrong=sum(q&(new==-gt)),errors=sum(q&(pred!=new)))
        for g in ['all']+groups:yield dict(rule=key,voice=g,**marks(g))
def main():
    key=dict(sft='sft-dpo-aa',dpo='dpo-rlvr-aa',final='dpo-rlvr-bb',wildchat='wildchat',math='math',persona='persona',safety='safety')
    E={k:loadone(v) for k,v in key.items() if (root/'mesures'/('study-'+v+'.json')).exists()}
    rows=[]
    for a,b in [('sft',k) for k in E if k!='sft']+([('dpo','final')] if 'final' in E else []):
        rows.extend(dict(base=a,target=b,**r) for r in fit(E[a],E[b]))
    write('prevoir',rows)
    for r in rows:
        if r['voice']=='all' and r['target']=='final':print(r['base'],r['rule'],round(r['mae'],3),r['changes'],r['hits'],r['fp'])
if __name__=='__main__':main()
