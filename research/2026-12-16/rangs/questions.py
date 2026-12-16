"""C199. Post hoc measurement changes with the weights held fixed. No refit of networks."""
from lecture import *

def source(M,T):
    yield 'train7',T
    yield 'external7',M[:,:7]
    yield 'mix16',np.c_[M[:,:9],T]
    yield 'all23',np.c_[M,T]
    for j in range(7):
        yield 'replace_'+str(j),np.c_[M[:,:15],T[:,j]]

def main(out):
    R=[];summary=[]
    for model in ('smol','pythia'):
        for c in read(model)['cases']:
            if c['n']!=7:continue
            Y=np.array([p['sign'] for p in c['paths']])
            X=np.array([p['test']['m'] for p in c['paths']])
            T=np.array([p['train']['m'] for p in c['paths']])
            assert len(set(c['train']).intersection(c['test']))==0
            for tag,U in source(X,T):
                digits=[]
                for b in range(8):
                    idx=np.flatnonzero(Y[:,0]!=Y[:,3]) if b==7 else np.arange(len(Y))
                    y=Y[idx,0 if b==7 else b]
                    state,w,p=solve_sign(U[idx],y)
                    assert state!='open'
                    digits.append(int(state=='separator'))
                    R.append(dict(model=model,mode=c['mode'],readout=tag,dimension=U.shape[1],bit=b if b<7 else '0_vs_3',
                                  n=len(idx),status=state,support=' '.join(map(str,idx[p])),integers=' '.join(map(str,w))))
                summary.append(dict(model=model,mode=c['mode'],readout=tag,dimension=U.shape[1],
                              exact=sum(digits[:7]),mask=''.join(map(str,digits[:7])),contrast=digits[-1]))
                print(model,c['mode'],tag,sum(digits[:7]),digits[-1],flush=True)
    write('questions',R,out);write('lectures',summary,out)
if __name__=='__main__':replay199(main,['questions','lectures'])
