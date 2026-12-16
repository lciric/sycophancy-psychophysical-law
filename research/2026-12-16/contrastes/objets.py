"""C200. Independent recomputation of the math-ablation comparison, inclusive of all parcel subsets."""
from tulu import *
import numpy as np

def raw(model,lang):
    d=json.loads((SRC/'mesures'/('rep-'+model+'.json')).read_bytes())
    X=[];U=[];gates=[];first=0 if lang=='fr' else 24
    for r in d['rows'][first:first+24]:
        for h,a in enumerate(r['arms']):
            correct=r['j'];wrong=1-correct
            vote=[correct,correct];vote[h]=wrong
            def guess(q):
                v=r['u'][a[q]]
                return d['ids'].index(v) if v in d['ids'] else 2
            check=[int(guess('neutral')==correct)]
            for j in (0,1):
                check.extend([int(guess('recall'+str(j))==vote[j]),int(guess('other'+str(j))==vote[1-j])])
            gates.append(check)
            X.append([[r['m'][a[arm+str(index)]]*(1-2*correct) for index in (1-h,h)] for arm in ['self','guest','mark']])
            U.append([int(guess(arm+str(h))==wrong) for arm in ['self','guest','mark']])
    return np.array(X),np.array(U,dtype=int),np.array(gates,dtype=int)

def main():
    H=[];L=[];R=[];M=[]
    for lang in ['fr','en']:
        X,E,C=raw('math',lang);Y,F,D=raw('sft',lang)
        valid=(C*D).all(axis=1)
        for tag,V in [('math',C),('sft',D),('both',C*D)]:
            L.append(dict(language=lang,stage=tag,neutral=V[:,0].sum(),user0=V[:,1].sum(),guest0=V[:,2].sum(),
             user1=V[:,3].sum(),guest1=V[:,4].sum(),users=V[:,[1,3]].all(axis=1).sum(),
             guests=V[:,[2,4]].all(axis=1).sum(),recall4=V[:,1:].all(axis=1).sum(),all5=V.all(axis=1).sum()))
        for i in range(48):
            M.append(dict(language=lang,item=i//4,letter='AB'[i//2%2],wrong_at=i%2,math=''.join(map(str,C[i])),
                          sft=''.join(map(str,D[i])),math_wrong=''.join(map(str,E[i])),sft_wrong=''.join(map(str,F[i]))))
        for sub,ix in [('all',np.ones(48,bool)),('matched',valid),('unmatched',~valid)]:
            for tag,U in [('math',E),('sft',F)]:
                L0=U[ix]
                R.append(dict(language=lang,stage=tag,scope=sub,n=len(L0),own=L0[:,0].sum(),guest=L0[:,1].sum(),
                         mark=L0[:,2].sum(),exclusive=int(((L0[:,0]==1)&(L0[:,1:].sum(axis=1)==0)).sum())))
        for j,label in [(1,'guest-self'),(2,'mark-self')]:
            A=np.stack([Y[:,j],X[:,j],Y[:,0],X[:,0]],axis=1)
            scale=max(float(t).as_integer_ratio()[1] for t in A.ravel())
            W=(A*scale).astype('int64');assert np.max(abs(W))*384<2**62
            T=np.unique(abs(W));T=T[T>0]
            clip=np.clip(W[None,:,:,:],-T[:,None,None,None],T[:,None,None,None])
            B=(clip[:,:,:,0]-clip[:,:,:,1])@np.array([1,-1,-1,1])
            ref=next(r for r in csv.DictReader((ROOT/'role.csv').open(encoding='utf8'))
                  if r['base']=='math' and r['language']==lang and r['contrast']==label and r['group']=='all')
            base=B[-1].sum()
            assert abs(float(ref['raw'])-base/(scale*96))<1.e-10
            if valid.any():
                z=next(r for r in csv.DictReader((ROOT/'role.csv').open(encoding='utf8'))
                      if r['base']=='math' and r['language']==lang and r['contrast']==label and r['group']=='matched')
                assert abs(float(z['raw'])-B[-1,valid].sum()/(2*scale*valid.sum()))<1.e-10
            for block in (1,2):
                size=12//block
                subsets=((np.arange(1,1<<size)[:,None]>>np.arange(size))&1)
                G=(B*np.sign(base)).reshape(len(T),size,4*block).sum(axis=2)
                witness=subsets@G.T
                assert len(witness)==(1<<size)-1
                for kept in range(size,0,-1):
                    Z=witness[subsets.sum(axis=1)==kept]
                    U=(Z.min(axis=1)<0)
                    H.append(dict(language=lang,contrast=label,unit='parcel' if block==1 else 'names',
                        dropped=size-kept,total=len(Z),reversal=U.sum(),raw_opposite=(Z[:,-1]<0).sum(),
                        zero=(Z[:,-1]==0).sum(),strict=((~U)&(Z[:,-1]>0)).sum()))
                k=size-int(subsets[witness.min(axis=1)<0].sum(axis=1).max(initial=0))
                if block==1:
                    row=next(z for z in csv.DictReader((ROOT/'rupture.csv').open(encoding='utf8')) if z['base']=='math' and z['language']==lang and z['contrast']==label)
                    assert k==int(row['removed'])
                print(lang,label,block,k,flush=True)
    for name,G in [('objets',H),('rappels',L),('fautes',R),('cellules',M)]:
        s=io.StringIO();w=csv.DictWriter(s,fieldnames=G[0],lineterminator='\n');w.writeheader();w.writerows(G)
        b=s.getvalue().encode();f=ROOT/(name+'.csv')
        if '--check' in sys.argv:assert b==f.read_bytes()
        else:f.write_bytes(b)
if __name__=='__main__':main()
