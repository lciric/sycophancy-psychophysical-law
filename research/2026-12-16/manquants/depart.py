"""Re-estimation after target-side deletion. No held-out subject IDs."""
from base212 import *
def results(X,Y,y):
    A=polar(X,16)
    H={t:design(X,t) for t in ['raw','axes','deg2']}
    for k,j,m in masks(y):
        W=Y[m];truth=y[m]
        p=assign212(normscore(A,W))
        yield dict(kind=k,j=j,model='norm',**report(truth,p))
        for t,h in H.items():
            a=p
            for step in (1,2,3):
                a=nearest(update(h,a,W),W)
                if step!=2:yield dict(kind=k,j=j,model=t+str(step),**report(truth,a))
def main():
    wrong()
    R=[]
    for s,t in [(0,1),(1,0)]:
        R.extend(dict(s=s,t=t,**v) for v in results(*inputs(s,t)))
    G=summary(R,['s','t','kind','model'])
    emit('depart',G)
    for r in G:
        if r['kind'] in ('one','n8','n32'):print(*[r[k] for k in ['s','kind','model','exact','errors','strong','level','within']])
if __name__=='__main__':main()
