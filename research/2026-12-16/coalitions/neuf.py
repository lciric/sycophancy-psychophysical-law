"""C205. Transfers between ticket texts. The four scored labels are unchanged in training."""
from data205 import *
def cases():
    for model in ('smol','pythia','third'):
        name='mesures/new-'+model+'.json'
        b=b''.join(verify(B,p.relative_to(B).as_posix()) for p in sorted(B.glob(name+'*')))
        z=json.loads(b if model=='third' else gzip.decompress(b))
        assert z['complete']
        for c in z['cases']:
            if c['n']==9 and c['mode'] in ('sgd','adam'):
                assert c['done'] and len(c['paths'])==36
                assert all(t['batches']==[list(range(9))]*4 for t in c['paths'])
                yield model,c
def orient(x):return x if x[0] else 1-x
def main():
    H=[];W=[];L=[];P=[]
    for model,c in cases():
        key=dict(model=model,mode=c['mode'],seed=c['seed'])
        ix=[i for i in range(9) if i%3!=0]
        texts=[c['train'][i] for i in ix]
        assert all(t.startswith('The ticket says') for t in texts)
        true=orient(np.array([int('visitor' in t) for t in texts]))
        advice=orient(np.array([int(signs(t)>0) for t in texts]))
        answer=orient(np.array([int(correct(t)>0) for t in texts]))
        assert code(true)=='101010'
        X=np.array([p['sign'] for p in c['paths']])
        m=np.array([p['train']['m'] for p in c['paths']])
        scale=max(u.as_integer_ratio()[1] for l in m.tolist() for u in l)
        M=(m*scale).astype(np.int64)
        assert np.array_equal(m,M/scale)
        pairs=[]
        for i,j in choose(range(36),2):
            dx=X[i]-X[j]
            if np.count_nonzero(dx)!=2 or dx.sum()!=0:continue
            u,v=int(dx.argmax()),int(dx.argmin())
            if u not in ix or v not in ix:continue
            pairs.append((i,j,ix.index(u),ix.index(v),(M[i]-M[j])[ix]))
        assert pairs
        trial=[]
        for a,b in choose(range(1,6),2):
            g=np.zeros(6,int);g[[0,a,b]]=1
            right=wrong=same=abst=0;S=0
            for i,j,u,v,z in pairs:
                if g[u]==g[v]:
                    abst+=1;continue
                h=np.where(g==g[u],1,-1)
                h[[u,v]]=0
                assert sum(h)==0 and sum(abs(h))==4
                d=int(h@z)
                right+=int(d>0);wrong+=int(d<0);same+=int(d==0);S+=d
                if np.array_equal(g,true):
                    W.append(dict(**key,i=i,j=j,gain=ix[u],loss=ix[v],same_vote=int(advice[u]==advice[v]),
                        same_correct=int(answer[u]==answer[v]),contrast=fmt(d/(2*scale)),sign=int(np.sign(d)),
                        correct_directions=int(sum(h*z>0)),wrong_directions=int(sum(h*z<0))))
            r=dict(**key,partition=code(g),source=int(code(g)==code(true)),correct=int(code(g)==code(answer)),
                advice=int(code(g)==code(advice)),n=len(pairs),win=right,loss=wrong,tie=same,abstain=abst,
                score=right-wrong,mean=fmt(S/(len(pairs)*2*scale)))
            assert len(pairs)==right+wrong+same+abst
            trial.append(r)
        H.extend(trial)
        primary=next(x for x in trial if x['source'])
        rank=sum(t['score']>=primary['score'] for t in trial)
        for sub in ('all','same_vote','same_correct','both'):
            U=[x for x in W if all(x[k]==v for k,v in key.items()) and (sub=='all' or
              (x[sub] if sub!='both' else x['same_vote'] and x['same_correct']))]
            L.append(dict(**key,subset=sub,original=len(pairs),n=len(U),win=sum(x['sign']>0 for x in U),
                loss=sum(x['sign']<0 for x in U),tie=sum(x['sign']==0 for x in U),
                rows_ok=sum(x['correct_directions'] for x in U),rows_fail=sum(x['wrong_directions'] for x in U)))
        P.append(dict(**primary,rank_worst=rank,best=max(t['score'] for t in trial),optimal=' '.join(t['partition'] for t in trial if t['score']==max(x['score'] for x in trial)),
            advise=code(advice),truth=code(answer)))
        print(model,c['mode'],c['seed'],primary['n'],primary['win'],primary['loss'],rank)
    assert len(P)==12
    write('neuf',P);write('dix',H);write('billets',W);write('bilans',L)
if __name__=='__main__':main()
