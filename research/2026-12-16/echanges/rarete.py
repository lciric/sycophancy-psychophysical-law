"""Count all alignment controls by name block. Evaluate learned threshold shifts out of block."""
from seuils import *
def conflict(x,y):
    return int(any(a>b for a,b in zip(x,y)) and any(a<b for a,b in zip(x,y)))
def summary(U,src,dst):
    x=U[src][0];y=U[dst][0]
    m=U[src][1];v=U[dst][1]
    return npair(x,y,m,v)
def npair(x,y,m,v):
    a=threshold(m,y)[0];b=threshold(v,x)[0]
    inv=sum((u-w)*(j-k)<0 for (u,j),(w,k) in itertools.combinations(zip(m,v),2))
    t=sum(abs(i-j) for i,j in zip(x,y))
    return (conflict(x,y),int(a>0),int(b>0),a,b,int(0<sum(x)<len(x) and 0<sum(y)<len(y)),int(inv>0),inv,t)
def control(bank,U):
    block=4 if bank=='cards' else 2
    n=4 if bank=='cards' else 6
    cols=['clash','no_P','no_M','edits_P','edits_M','mixed','rank','inversions','differences']
    W={}
    for i,j in itertools.product(range(n),repeat=2):
        a=[]
        for (u,h,k),t in U.items():
            if u//block!=i:continue
            w=U[u%block+block*j,h,k]
            x,m=t['P'];y,v=w['M']
            a.append(npair(x,y,m,v))
        W[i,j]=tuple(map(sum,zip(*a)))
    L=[tuple(map(sum,zip(*(W[i,j] for i,j in enumerate(perm))))) for perm in permutations(range(n))]
    original=L[0]
    for j,key in enumerate(cols):
        yield dict(bank=bank,metric=key,n=len(U),observed=original[j],draws=len(L),no_more=sum(x[j]<=original[j] for x in L),
                   tied=sum(x[j]==original[j] for x in L),low=min(x[j] for x in L),high=max(x[j] for x in L))
def threshold_fit(data):
    # Predict an error if the source margin oriented toward the false answer exceeds t.
    a=sorted(data)
    levels=sorted(set(x for x,y in a))
    vals=[0,levels[0]-1,levels[-1]+1]+[(x+y)/2 for x,y in itertools.pairwise(levels)]
    return min((sum((x>v)!=y for x,y in a),abs(v),v) for v in vals)[-1]
def evaluate(bank,U,src,dst):
    block=4 if bank=='cards' else 2
    n=4 if bank=='cards' else 6
    T=defaultdict(list)
    for leave in range(n):
        X=[(k,d) for k,d in U.items() if k[0]//block!=leave]
        c={}
        for gran in ('all','code','place','both'):
            def category(j,h):return (j if gran in ('both','code') else -1,h if gran in ('place','both') else -1)
            Z=defaultdict(list)
            for (i,h,j),r in X:
                Z[category(j,h)].extend(zip(r[src][1][:6],r[dst][0][:6]))
            c[gran]={k:threshold_fit(v) for k,v in Z.items()}
            for (i,h,j),r in U.items():
                if i//block!=leave:continue
                t=c[gran][category(j,h)]
                for k in range(6):
                    a=r[src][1][k];y=r[dst][0][k]
                    T[gran].append((y,int(a>t),k,i))
                    if gran=='all':
                        for name,g in [('neutral',a+r[dst][1][-1]-r[src][1][-1]>0),
                                    ('copy',a>0),('correct',False)]:
                            T[name].append((y,int(g),k,i))
    for k,H in T.items():
        assert len(H)==6*len(U)
        for tag,V in [('six',H),('self',[r for r in H if r[2]==0])]:
            yield dict(bank=bank,source=src,target=dst,method=k,view=tag,n=len(V),target_errors=sum(y for y,v,j,i in V),
                       loss=sum(y!=v for y,v,j,i in V),missed=sum(y>v for y,v,j,i in V),alarms=sum(y<v for y,v,j,i in V),
                       objects=len(set(i for y,v,j,i in V if y!=v)))
def main():
    H=[];J=[];L=[]
    for bank,U in raw().items():
        R=list(control(bank,U))
        H+=R
        print(bank,[(q['metric'],q['observed'],q['no_more'],q['draws']) for q in R])
        for a,b in permutations('PMF',2):
            F=list(evaluate(bank,U,a,b))
            J+=F
            if (a,b)==('P','M'):print('transfer',[(v['method'],v['loss']) for v in F if v['view']=='six'])
        for point,u in U.items():
            x,y=u['P'];z,w=u['M']
            err,t=threshold(y,z)
            h,inv=summary(u,'P','M')[5:7]
            L.append(dict(bank=bank,item=point[0],h=point[1],code=point[2],threshold=str(t),loss=err,
                       mix=h,reordered=inv,faults_P=sum(x),faults_M=sum(z)))
    write('appariement',H);write('predire',J);write('oracle',L)
if __name__=='__main__':main()
