"""What is intrinsically missing if each measured network has its own increasing readout?"""
from mesures import *
def shape(x,odd=False):
    a=([abs(u) for u in x] if odd else list(x))+[0]
    levels=sorted(set(a))
    z=tuple(levels.index(v) for v in a)
    if odd:z+=tuple((v>0)-(v<0) for v in x)
    return z,tuple(v-u for u,v in itertools.pairwise(levels))
def distort(a,b):return max(max(Q(x,y),Q(y,x)) for x,y in zip(a,b,strict=True))
def analyse(A,odd):
    S=defaultdict(list)
    for i,x in enumerate(A):
        z,d=shape(x,odd);S[z].append((i,d))
    p=[(distort(d,e),i,j) for r in S.values() for (i,d),(j,e) in itertools.combinations(r,2)]
    best=min(p,default=(math.inf,-1,-1))
    all_price=max([v for v,i,j in p],default=1)
    return dict(classes=len(S),singletons=sum(len(s)==1 for s in S.values()),large=max(map(len,S.values())),
                 ambiguous=len(p),first=str(best[0]),threshold=fmt(best[0]),a=best[1],b=best[2],simultaneous=str(all_price))
def fixtures():
    assert analyse([[1,2],[-1,2]],False)['classes']==2
    assert analyse([[1,2],[2,5]],False)['first']=='3'
    assert analyse([[-1,2],[-2,1]],False)['first']=='2'
    assert analyse([[-1,2],[-2,1]],True)['classes']==2
def main():
    H=[]
    fixtures()
    for key,X,Y in samples((36,24)):
        A,d=dyadic(X)
        for odd in (0,1):
            t=analyse(A,odd)
            H.append(dict(bank=key,odd=odd,**t))
            if len(X)==36 and not odd:print(key,t['classes'],t['large'],t['threshold'])
    write('confondre',H)
if __name__=='__main__':main()
