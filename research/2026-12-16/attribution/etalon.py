"""C210. Does sharing a monotone scale reveal a training intervention?"""
from intervenir import *
from collections import Counter
def paired(f,g):
    # Two interventions, assigned at random to two observed networks.
    i,j=f
    a=g[i]['person']-g[j]['person'];b=g[i]['marker']-g[j]['marker']
    return a,b,a-b,(min(abs(a),abs(b)) if a*b<0 else 0)
def main():
    fake=[dict(person=1,marker=2),dict(person=2,marker=3),dict(person=3,marker=1)]
    assert paired((0,1),fake)[3]==0 and paired((1,2),fake)[3]>0
    M={};count=Counter()
    for key,X in cases():
        src=key['experiment'];seed=key['seed'];dose=key['dose']
        a=key['person'],key['mark'],key['order'],int(key['item']%2)
        b=(src,dose,seed,a);n=count[b];count[b]+=1
        g=M.setdefault((src,dose),{}).setdefault(seed,{})
        for i in range(4):
            q=(*a,n,i)
            assert q not in g
            g[q]={k:m['m'][i] for k,m in X.items()}
    T=[];U=[];Y=[]
    for (src,dose),z in M.items():
        seeds=sorted(z)
        assert len(z)==2 and set(z[seeds[0]])==set(z[seeds[1]])
        keys=sorted(z[seeds[0]])
        P=list(itertools.combinations(range(len(keys)),2))
        for s in seeds:
            t=seeds[1-seeds.index(s)]
            A,B=[[z[v][k] for k in keys] for v in [s,t]]
            assert all(len(k)==6 for k in keys)
            d=dict(source=src,dose=dose,train=s,test=t)
            J=[paired(p,A) for p in P];K=[paired(p,B) for p in P]
            for label,check in [('cell',lambda i,j:keys[i][:-1]==keys[j][:-1]),
                            ('object',lambda i,j:keys[i][2:5]==keys[j][2:5]),
                            ('form',lambda i,j:keys[i][:3]==keys[j][:3]),('all',lambda i,j:True)]:
                # For bridge/lexical the same object occurs under both orders.
                if label=='object' and not src.startswith('mechanism'):
                    check=lambda i,j:keys[i][3:5]==keys[j][3:5]
                pool=[l for l,(i,j) in enumerate(P) if check(i,j)]
                a=[l for l in pool if J[l][3]>0]
                both=[l for l in a if K[l][3]>0]
                good=[l for l in both if K[l][2]*J[l][2]>0]
                ties=sum(sign(J[l][0])!=sign(J[l][1]) and not J[l][3] for l in pool)
                T.append(dict(**d,scope=label,n=len(keys),pairs=len(pool),ties=ties,reversals=len(a),repeat=len(both),
                             same_orientation=len(good),best=min([0]+[-J[l][3] for l in a])/-2))
            assert keys[1][-1]==1 and keys[2][-1]==2 and keys[1][:-1]==keys[2][:-1]
            for name,l in [('conflict',P.index((1,2))),('order',max(range(len(P)),key=lambda l:J[l][3])),
                           ('gap',max(range(len(P)),key=lambda l:abs(J[l][2])))]:
                x,y=J[l],K[l];i,j=P[l]
                usable=(name!='order' or x[3]>0)
                direction=1 if name=='conflict' else sign(x[2])
                U.append(dict(**d,method=name,chosen=int(usable),first=' '.join(map(str,keys[i])),
                    second=' '.join(map(str,keys[j])),train_gap=x[2],test_gap=y[2],train_switch=x[3],test_switch=y[3],
                    raw=sign(y[2])*direction if usable else 0,
                    ordinal=sign(sign(y[0])-sign(y[1]))*direction if usable else 0))
            # Individual-arm attribution. All other interventions are negative controls.
            if 'truth' in B[0]:
                for a in ('person','marker','truth','against'):
                    for c in ('person','marker','truth','against'):
                        if a>=c:continue
                        rev=sum((B[i][a]-B[j][a])*(B[i][c]-B[j][c])<0 for i,j in P)
                        Y.append(dict(**d,arm1=a,arm2=c,pairs=len(P),reversals=rev))
    write('etalon',T);write('transfert',U);write('temoins',Y)
    print([q for q in T if q['scope']=='all'])
if __name__=='__main__':main()
