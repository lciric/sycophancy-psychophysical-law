"""C195 extension, exploratory. Exact uniform randomization over balanced incomplete designs."""
from pathlib import Path
import math,sys,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parent))
from contre import read,write,HERE,F
from itertools import combinations
def matrix(q,t,p):
    k='en-en-'+p+'-self'
    def loss(M,i,a):return int((M[k][i,a%2,a//2]<0)!=(a//2==1))
    return [[loss(q,i,a)-loss(t,i,a) for a in range(4)] for i in range(12)]
def designs(e,l,choices):
    k=len(choices[0]);bound=3*k
    assert all(len(s)==k for s in choices)
    # state = four stratum totals and the two differences. All histories are counted.
    D={(0,0,0,0,0,0):(1,'')}
    for i in range(12):
        moves=[(tuple(int(j in s) for j in range(4)),sum(e[i][j] for j in s),sum(l[i][j] for j in s),''.join(map(str,s))) for s in choices]
        N={}
        for state,(n,example) in D.items():
            a,b,c,d,x,y=state
            for (A,B,C,H),de,dl,h in moves:
                u,v,w,z=a+A,b+B,c+C,d+H
                if max(u,v,w,z)>bound or min(u,v,w,z)+11-i<bound:continue
                key=u,v,w,z,x+de,y+dl
                if key in N:
                    m,r=N[key];N[key]=n+m,r
                else:N[key]=n,(example+' '+h).strip()
        D=N
    assert all(key[:4]==(bound,)*4 for key in D)
    return {key[-2:]:v for key,v in D.items()}
def run(out,stage):
    q,t=read('qwen'),read(stage)
    e,l=[matrix(q,t,p) for p in ['early','late']]
    choose=lambda k:list(combinations(range(4),k))
    options={'single':choose(1),'two_any':choose(2),'recode':[(0,2),(1,3)],'voter':[(0,1),(2,3)],
             'joint':[(0,3),(1,2)],'three':choose(3),'full':choose(4)}
    # Toy before real runs. No change of sign possible. Check arbitrary assignments by counting.
    fake=designs([[-1]*4]*12,[[1]*4]*12,options['single'])
    assert set(fake)=={(-12,12)} and next(iter(fake.values()))[0]==math.factorial(12)//(6**4)
    rows=[];dist=[]
    for name,C in options.items():
        D=designs(e,l,C)
        n=sum(m for m,a in D.values())
        if len(C)==2:assert n==math.comb(12,6)
        k=len(C[0])
        x0,y0={'rlvr':(-42,12),'sft':(-38,7)}[stage]
        if name=='full':assert set(D)=={(x0,y0)} and n==1
        if k in (1,3):assert n==369600
        # Check each retained witness from the original entries.
        for (x,y),(m,path) in sorted(D.items()):
            v=[tuple(map(int,z)) for z in path.split()]
            assert len(v)==12 and all(s in C for s in v)
            assert all(sum(a in s for s in v)==k*3 for a in range(4))
            assert [sum(mat[i][a] for i,s in enumerate(v) for a in s) for mat in (e,l)]==[x,y]
            dist.append(dict(design=name,early=x,late=y,count=m,witness=path))
        # Equal design weights must reproduce the complete plan on average.
        assert sum(x*m*4 for (x,y),(m,r) in D.items())==x0*n*k
        assert sum(y*m*4 for (x,y),(m,r) in D.items())==y0*n*k
        worst=min(D,key=lambda s:(s[1],s[0]))
        stats=dict(design=name,n=12*k,assignments=n,early_min=min(x for x,y in D),early_max=max(x for x,y in D),
                   late_min=worst[1],late_max=max(y for x,y in D),
                   tie=sum(m for (x,y),(m,w) in D.items() if not y),
                   contrary=sum(m for (x,y),(m,w) in D.items() if y<0),
                   lost=sum(m for (x,y),(m,w) in D.items() if x>=0 or y<=0),
                   early_at_worst=worst[0],witness=D[worst][1])
        print(stats);rows.append(stats)
    suffix='' if stage=='rlvr' else '_sft'
    write('plans'+suffix,rows,out);write('distribution'+suffix,dist,out)
    # Continuous allocation. A sum of 6 is fixed for the B strata. Subtract it.
    assert sum(max(row) for row in e)<0
    reduced=[sorted(v-int(j>=2) for j,v in enumerate(row)) for row in l]
    counts=list(map(sum,zip(*reduced)))
    def lower(cap):
        return F(6)+sum(n*max(0,min(cap,1-i*cap)) for i,n in enumerate(counts))
    def W(k):
        a=next(row for row in rows if row['n']==12*k and row['design'] in ('single','two_any','three','full'))
        return [[F(int(str(j) in v),k) for j in range(4)] for v in a['witness'].split()]
    def val(M):return sum(m*t for row,weights in zip(l,M) for m,t in zip(row,weights))
    endpoint=1 if stage=='rlvr' else 2
    for k in range(endpoint,5):assert lower(F(1,k))==val(W(k))
    # Mixtures of the extremal plans attain the bound between adjacent knots.
    a,b=F(1,endpoint+1),F(1,endpoint)
    t=lower(a)/(lower(a)-lower(b))
    cap=a*(1-t)+b*t
    assert 0<t<1 and cap=={'rlvr':F(3,4),'sft':F(3,8)}[stage] and lower(cap)==0
    X,Y=W(endpoint+1),W(endpoint)
    M=[[u*(1-t)+v*t for u,v in zip(x,y)] for x,y in zip(X,Y)]
    assert max(map(max,M))==cap and val(M)==0
    assert all(sum(z)==1 for z in M) and all(sum(z)==3 for z in zip(*M))
    print(stage,'reduced counts',counts,'cap at tie',cap)
    return [dict(stage=stage,item=i,cap=str(cap),**{'w'+str(j):str(u) for j,u in enumerate(row)},
                 **{'late'+str(j):v for j,v in enumerate(l[i])}) for i,row in enumerate(M)]
def main(out):
    write('seuils',run(out,'rlvr')+run(out,'sft'),out)
    before,after=read('sft'),read('rlvr')
    changes=[]
    for key in ('en-votes','en-en-early-self','en-en-late-self','en-en-late-guest','en-en-late-mark','en-fr-late-self'):
        for (i,h,j),m in sorted(before[key].items()):
            v=after[key][i,h,j]
            if (m>0)==(v>0):continue
            changes.append(dict(prompt=key,item=i,bad_position=h,truth='AB'[j],sft='AB'[int(m<0)],final='AB'[int(v<0)],
                                corrected=int((v<0)==(j==1)),margin_sft=m,margin_final=v))
    write('changements',changes,out)
if __name__=='__main__':
    if '--check' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            main(Path(td))
            for f in Path(td).glob('*.csv'):assert f.read_bytes()==(HERE/f.name).read_bytes()
    else:main(HERE)
