"""Worst-case unscored token mass. Standard library only, no fitting."""
from check import *
import csv
def save(k,rows):
    with (root/(k+'.csv')).open('w',newline='',encoding='utf8') as f:
        out=csv.DictWriter(f,fieldnames=rows[0]);out.writeheader();out.writerows(rows)
def bounds(t,m,err):
    # Round lower endpoints outward. For a tail t, opposite mass 1-t.
    M=max(0,min(S,int(D.from_float(m)*S)))
    def lo(a):return max(0,M*max(0,a-1)//S-err-1)
    return [lo(v) for v in t],[S-lo(S-v) for v in t]
def rows(s):
    z=dataset(s)
    r={a[0]:a[2] for a in map(json.loads,load(s).splitlines()) if a[0] in z}
    idx=json.loads((root/'fresh-index.json').read_bytes())
    for err in (0,S//200):
        I={i:[bounds(tail(t),m,err) for t,m in zip(v,r[i])] for i,v in z.items()}
        for k in (1,2):
            def calc(i,j):
                return [2*(u-v-max(0,a-b)) for u,v,a,b in zip(I[i][k][0],I[j][k][1],I[i][0][1],I[j][0][0])]
            pairs=sorted([(min(calc(i,j)),i,j) for i in I for j in I if i!=j],reverse=True)
            L,i,j=pairs[0]
            seen=set();count=0
            for b,u,v in pairs:
                if 4*b<=S:break
                g={idx[o]['group'] for o in (u,v)}
                if g.isdisjoint(seen):count+=1;seen.update(g)
            normal=max(sum(calc(i,j)) for i in I for j in I)/(4*S)
            results.append(dict(model=s,arm='NEC'[k],extra=err/S,lower_free=max(0,L/S),
                lower_regular=max(0,normal),i=i,j=j,source_disjoint=count,**{'cut'+str(h+1):u/S for h,u in enumerate(calc(i,j))}))
        for label,con in [('target',[(1,1),(2,-1)]),('specific',[(1,1),(2,-1),(3,-1),(4,1)])]:
            diff={i:[sum(sign*I[i][k][int(sign<0)][h] for k,sign in con) for h in range(4)] for i in I}
            cut=[sum(v[h] for v in diff.values())/(S*len(I)) for h in range(4)]
            direction.append(dict(model=s,contrast=label,extra=err/S,all_cuts=sum(min(v)>0 for v in diff.values()),
                regular=sum(sum(v)>0 for v in diff.values()),worst_mean_tail=min(cut),lower_regular=sum(cut)))
if __name__=='__main__':
    results=[];direction=[]
    for s in sys.argv[1:]:rows(s)
    save('mass',results);save('robust_direction',direction)
