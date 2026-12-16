"""Mask the intersection in recorded full seven-sign interventions. Integer comparisons."""
from base import *
import numpy as np
from itertools import combinations as choose
def indices():
    Z=[]
    for trio in choose(range(7),3):
        others=[i for i in range(7) if i not in trio]
        for j in trio:
            a,b=[i for i in trio if i!=j]
            for u in range(16):
                f=sum(((u>>k)&1)<<i for k,i in enumerate(others))
                v=tuple(f+((w&1)<<a)+(((w>>1)&1)<<b)+(((w>>2)&1)<<j) for w in range(8))
                Z.append((a,b,j,f,v))
    assert len(Z)==1680
    return Z
def records(c,ids):
    sg=[signs(q) for q in c['train']]
    test=c['test']
    order=sorted(c['paths'],key=lambda t:seq(sg,t['sign']))
    assert [seq(sg,t['sign']) for t in order]==list(range(128))
    assert all(t['batches']==[list(range(7))]*4 for t in order)
    votes=np.array([signs(q) for q in test])
    wrong=np.array([location(q) for q in test])!=votes
    a=np.array([t['test']['m'] for t in order])*votes
    d=max(y.as_integer_ratio()[1] for x in a.tolist() for y in x)
    M=(a*d).astype(np.int64)
    assert np.array_equal(a,M/d)
    t=np.array([t['test']['t'] for t in order])
    u=np.where(t==ids[0],1,np.where(t==ids[1],-1,0))*votes
    assert (u*M>=0).all()
    return M,d,u,wrong
def contrasts(g):
    return g[:,1]-g[:,2],g[:,5]-g[:,6]
def summarize(g,unit):
    a,b=contrasts(g)
    n=len(a)
    A=np.sign(a);B=np.sign(b)
    cross=(A*B<0)
    return dict(n=n,distinct=int((a!=0).sum()),opposite=int(cross.sum()),appearance=int(((a==0)&(b!=0)).sum()),
        loss=int(((a!=0)&(b==0)).sum()),equal=int((a==b).sum()),moderated=int((a!=b).sum()),
        reverse_average=int(((A*np.sign(a+b))<0).sum()),tie_average=int(((a!=0)&(a+b==0)).sum()),
        mae=fmt(np.mean(abs(a-b))/(2*unit)),largest=fmt(max(abs(a-b))/(2*unit)),
        strongest=fmt(np.max(np.minimum(abs(a),abs(b))*cross)/(2*unit)))
def main():
    H=[];W=[];L=[];P=[]
    Z=indices()
    seqs=np.array([t[4] for t in Z])
    for key,c,ids in levels():
        M,d,u,wrong=records(c,ids)
        arms=M[seqs].transpose(0,2,1).reshape(-1,8)
        out=u[seqs].transpose(0,2,1).reshape(-1,8)
        L.append(dict(model=key,rows=M.size,nAB=int((u!=0).sum()),ties=int((M==0).sum()),unit=d,bad=int(sum(wrong)),
                      sign=code(int(signs(q)>0) for q in c['train']),suggestion=code(int(signs(q)>0) for q in c['test'])))
        A,B0=contrasts(arms);strong=(np.sign(A)*np.sign(B0))<0
        for chan,y,unit in [('margin',arms,d),('binary',(arms>0).astype(int),1),('free',(out==1).astype(int),1),('missing',(out==0).astype(int),1)]:
            p,q=contrasts(y);cross=np.sign(p)*np.sign(q)<0
            if chan=='binary':assert not np.any(cross & ~strong)
            for tag,g in [('all',np.ones(16,bool)),('wrong',wrong),('right',~wrong)]:
                take=np.tile(g,len(Z))
                if not take.any():continue
                h=summarize(y[take],unit)
                H.append(dict(model=key,channel=chan,advice=tag,**h))
                if tag=='all':print(key,chan,h['n'],h['opposite'],h['appearance'],h['reverse_average'],h['strongest'])
            for k,mask in [('reversal',cross),('hidden',(p==0)&(q!=0)),('reverse_mean',np.sign(p)*np.sign(p+q)<0)]:
                if not mask.any():continue
                strength=np.minimum(abs(A),abs(B0)) if k=='reversal' else abs(B0)
                n=int((mask*strength).argmax())
                if not mask[n]:n=int(np.flatnonzero(mask)[0])
                t=n%16;a,b,j,f,ind=Z[n//16]
                W.append(dict(model=key,channel=chan,case=k,P=a,M=b,I=j,context=f,question=t,wrong=int(wrong[t]),
                    rows=' '.join(map(str,ind)),unit=d,margins=' '.join(map(str,arms[n])),free=' '.join(map(str,out[n]))))
            if chan in ('binary','free'):
                labels=y@(1<<np.arange(8))
                P.extend(dict(model=key,channel=chan,pattern=code((v>>j)&1 for j in range(8)),n=int(x))
                  for v,x in enumerate(np.bincount(labels,minlength=256)) if x)
    write('cubes',H);write('exemples',W);write('lectures',L);write('tables',P)
if __name__=='__main__':main()
