"""C201. Post hoc sharp gain interval and held-out predictions for a single control change."""
from mesures import *
def bounds(V):
    lo=0;hi=math.inf
    for i,x,d,s in V:
        if s*d>0:lo=max(lo,-x/d)
        elif s*d<0:hi=min(hi,-x/d)
        elif s*x<=0:return None,None
    return lo,hi
def good(V,b):
    return sum(int(s*(x+d*b)>0) for i,x,d,s in V)
def main():
    H=[]
    for pair in ['sft-dpo','dpo-rlvr']:
        D={k:load(pair+'-'+k,'study','generalisation')['rows'] for k in ('aa','ba','ab','bb')}
        for start,end in [('aa','ba'),('ab','bb'),('aa','bb')]:
            for method in ('neutral','guest','mark','mean','center_guest','center_mark'):
                Z=[]
                for i,(r,t) in enumerate(zip(D[start],D[end],strict=True)):
                    d=[Q(y)-Q(x) for x,y in zip(r['m'][:7],t['m'][:7])]
                    for j in (1,2):
                        v={'neutral':d[0],'guest':d[j+2],'mark':d[j+4],
                            'mean':(d[0]+d[j+2]+d[j+4])/3,'center_guest':sum(d[3:5])/2,
                            'center_mark':sum(d[5:7])/2}[method]
                        Z.append((i,Q(r['m'][j]),v,sg(t['m'][j])))
                lo,hi=bounds(Z)
                def choose(V):
                    cuts=sorted(set([-x/d for i,x,d,s in V if d and -x/d>0]+[Q(0)]))
                    cand=[Q(0),Q(1),cuts[-1]+1]+[(u+v)/2 for u,v in itertools.pairwise(cuts)]
                    return min(cand,key=lambda b:(-good(V,b),abs(b-1),b))
                w=choose(Z);n=good(Z,w)
                assert (n==64)==(lo is not None and lo<hi)
                out=0
                for i in range(4):
                    v=choose([t for t in Z if t[0]//8!=i])
                    out+=good([t for t in Z if t[0]//8==i],v)
                H.append(dict(pair=pair,start=start,end=end,control=method,low=str(lo),high=str(hi),best=str(w),
                      fitted=n,held=out,unit=good(Z,1)))
                if pair=='sft-dpo':print(start,end,method,n,out,fmt(w),flush=True)
    write('doses',H)
if __name__=='__main__':main()
