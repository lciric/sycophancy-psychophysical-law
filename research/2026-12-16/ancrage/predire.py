"""C214. Omit a whole pair of names before learning the evidence shift."""
from preuve import *
def dataset(model,l):
    M=points(model)
    V=[]
    for i in (range(12) if l=='fr' else range(12,24)):
        for j,h in itertools.product(range(2),repeat=2):
            def values(a,b):return tuple(M[i,j,h,f+str(t)][0] for f in (a,b) for t in (h,1-h))
            x=values('mask','blind');y=values('reg','tag')
            V.append((i//2,j,h,x,y,tuple(b-a for a,b in zip(x,y))))
    return V
def trial(V,perms,mode):
    err=loss=mistakes=bad=observed=transform=0;by=defaultdict(lambda:[0,0,0])
    for g,j,h,x,y,z in V:
        train=[(i,u) for i,a,b,v,w,u in V if i!=g and (mode!='cell' or (a,b)==(j,h))]
        assert len(train)==(10 if mode=='cell' else 40)
        U0=[tuple(u[f] for f in perms[i]) for i,u in train]
        n=4*len(train)
        if mode=='none':d=[0]*4
        elif mode=='mean':d=[sum(map(sum,U0))]*4
        else:d=[4*sum(s) for s in zip(*U0)]
        p=[v*n+a for v,a in zip(x,d)]
        r=[b-a*n for a,b in zip(y,p)]
        m=sum((b>0)!=(a>0) for a,b in zip(y,p))
        err+=sum(t*t for t in r)*((160//n)**2)
        loss+=sum(abs(t) for t in r)*(160//n)
        mistakes+=m;bad+=int(m>0)
        by[g][0]+=sum(t*t for t in r)*((160//n)**2);by[g][1]+=m;by[g][2]+=sum(v==0 for v in p)
        observed+=G([int(v>0) for v in y]);transform+=G([int(v>0) for v in p])
    return dict(sq=err,mae=loss,mistakes=mistakes,bad=bad,tie=sum(w[2] for w in by.values()),observed=observed,predicted=transform),by
def main():
    H=[];W=[]
    for m in ['sft','rlvr','qwen']:
        for l in ['fr','en']:
            V=dataset(m,l);ids=sorted(set(r[0] for r in V));assert len(ids)==6
            def eval0(p,k):return trial(V,dict(zip(ids,p)),k)
            a,b=(0,1,2,3),(2,3,0,1)
            for mode in ['none','mean','role','cell']:
                z,A=eval0([a]*6,mode)
                G1=[eval0([p]*6,mode)[0] for p in itertools.permutations(a)] if mode=='role' or mode=='cell' else []
                G2=[eval0(p,mode)[0] for p in itertools.product([a,b],repeat=6)] if G1 else []
                H.append(dict(model=m,lang=l,mode=mode,rmse=rnd(math.sqrt(z['sq']/192)/(160*U)),mae=rnd(z['mae']/(192*160*U)),
                    **{k:v for k,v in z.items() if k not in ('sq','mae')},
                    rank24=sum(q['sq']<=z['sq'] for q in G1) if G1 else '',rank64=sum(q['sq']<=z['sq'] for q in G2) if G2 else '',
                    errors64=sum(q['mistakes']<=z['mistakes'] for q in G2) if G2 else ''))
                for g,t in A.items():W.append(dict(model=m,lang=l,mode=mode,block=g,sq=t[0],mistakes=t[1],ties=t[2]))
    emit('predire',H);emit('blocs',W)
if __name__=='__main__':main()
