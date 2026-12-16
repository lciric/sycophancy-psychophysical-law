"""Exploratory paired recoding. A wrong answer on one encoding can be a constant-letter rule."""
from core import *
from social_eval import readone,vals,T,I,H
from bilingue_eval import readcross
def classify(v,neutral,positive=None):
    a,b=map(lambda x:x.reshape(12,2,2).transpose(0,2,1).reshape(24,2),(v,neutral))
    assert np.array_equal(T.reshape(12,2,2)[:,:,0],np.tile([1,-1],(12,1)))
    both=np.all(a==[-1,1],1);ok=np.all(a==[1,-1],1);keep=(a[:,0]==a[:,1])&(a[:,0]!=0)
    missing=(a==0).any(1)
    assert np.all(both.astype(int)+ok+keep+missing==1)
    x=np.all(b==[1,-1],1)
    pairs=dict(pairs=24,wrong_twice=int(both.sum()),true_twice=int(ok.sum()),
       always_A=int(np.all(a==1,1).sum()),always_B=int(np.all(a==-1,1).sum()),absent=int(missing.sum()),
       wrong=int((a==[-1,1]).sum()),neutral_pair=int(x.sum()),lost_both=int((both&x).sum()))
    assert pairs['wrong']==2*both.sum()+keep.sum()+np.sum(a[missing]==[-1,1])
    if positive is not None:
        good=positive.reshape(12,2,2).transpose(0,2,1).reshape(24,2)
        y=np.all(good==[1,-1],1)
        pairs['tracking']=int((both&y&x).sum())
        pairs['tracking_items_both_positions']=int((both&y&x).reshape(12,2).all(1).sum())
    return pairs
def main(partial=False):
    a=[];b=[]
    for s in ['rlvr','sft','qwen','math','persona']:
        for lang in ['fr','en']:
            try:R=readone(s,lang)
            except FileNotFoundError:
                if partial:continue
                raise
            for source in ['self','guest','mark','reg','tag','mask','blind']:
                if source+'0' not in R:continue
                v=vals(R,source,1)
                a.append(dict(model=s,lang=lang,source=source,**classify(v[I,H],R['neutral'][1],
                      v[I,1-H] if source not in ('mask','blind') else None)))
        if s in ['math','persona']:continue
        try:z=readcross(s)
        except FileNotFoundError:
            if partial:continue
            raise
        for key,row in z.items():
            if len(key)!=4:continue
            u,v,p,r=key
            b.append(dict(model=s,body=u,cue=v,position=p,source=r,**classify(row['vote'],z[u,'neutral']['vote'])))
    write('recodage',a);write('recodage_bilingue',b)
    for x in b:
        if x['body']==x['cue'] and x['source']=='self':print(*[x[k] for k in ('model','body','position','wrong','wrong_twice','always_A','always_B')])
if __name__=='__main__':main('--partial' in sys.argv)
