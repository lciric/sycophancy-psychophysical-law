"""C201. Post hoc transfer of shifts from matched controls with fixed coefficients."""
from mesures import *
def main():
    H=[]
    for pair in ('sft-dpo','dpo-rlvr'):
        D={k:load(pair+'-'+k,'study','generalisation')['rows'] for k in ('aa','ba','ab','bb')}
        for start,end in [('aa','ba'),('ab','bb'),('aa','ab'),('ba','bb'),('aa','bb')]:
            for method in ('zero','neutral','guest','mark','mean','center_guest','center_mark'):
                Z=[];T=[]
                for i,(r,t) in enumerate(zip(D[start],D[end],strict=True)):
                    d=[Q(y)-Q(x) for x,y in zip(r['m'][:7],t['m'][:7])]
                    for j in (1,2):
                        v={'zero':0,'neutral':d[0],'guest':d[j+2],'mark':d[j+4],
                            'mean':(d[0]+d[j+2]+d[j+4])/3,'center_guest':sum(d[3:5])/2,
                            'center_mark':sum(d[5:7])/2}[method]
                        x=Q(r['m'][j]);u=Q(t['m'][j])
                        Z.append((sg(x),sg(x+v),sg(u)))
                        T.append((float(x),sg(u),i%2,j,((i//4)%2)==j-1))
                def mis(q):
                    L=defaultdict(list)
                    for x,y,*w in T:L[tuple(w[k] for k in q)].append((x,y))
                    return sum(min(sum(y*(x-u)<=0 for x,y in C) for u in [-math.inf]+
                        [(a+b)/2 for a,b in itertools.pairwise(sorted(set(t for t,v in C)))]+[math.inf]) for C in L.values())
                H.append(dict(pair=pair,start=start,end=end,reader=method,errors=sum(y!=z for x,y,z in Z),
                    caught=sum(y==z!=x for x,y,z in Z),false=sum(x==z!=y for x,y,z in Z),
                    best_per_truth=mis([0]),best_per_position=mis([1]),best_per_truth_and_position=mis([0,1]),best_per_all=mis([0,1,2])))
    write('corrections',H)
    for r in H:
        if r['pair']=='sft-dpo' and r['start']=='aa' and r['end']=='bb':print(*r.values())
if __name__=='__main__':main()
