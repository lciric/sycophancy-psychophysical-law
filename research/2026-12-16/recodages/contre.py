"""C195. Python 3.11+, standard library. Inputs are the 3 C194 cross measurements."""
from pathlib import Path
from itertools import product
from fractions import Fraction as F
import hashlib,sys,csv,json
HERE=Path(__file__).resolve().parent
SRC=HERE.parent/'prospectif'
MODELS=('qwen','rlvr','sft')
LANG=('en','fr')
ROLES=('self','guest','mark')
POS=('early','late')
def write(name,rows,out):
    with (out/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:f'{float(v):.12g}' if isinstance(v,(F,float)) else v for k,v in row.items()})
def read(model):
    m={k:v for v,k in [x.split('  ',1) for x in (SRC/'SHA256SUMS').read_text('utf8').splitlines()]}
    fn='mesures/cross-'+model+'.json';b=(SRC/fn).read_bytes()
    assert hashlib.sha256(b).hexdigest()==m[fn]
    data=json.loads(b);E={};ids=data['ids']
    assert len(data['rows'])==24
    for p,r in enumerate(data['rows']):
        assert (r['i'],r['j'])==divmod(p,2)
        for h,a in enumerate(r['arms']):
            for key,idx in a.items():
                gap=F(r['m'][idx]);token=r['u'][idx]
                assert gap and token==ids[int(gap<0)],(key,p,h)
                E.setdefault(key,{})[r['i'],h,r['j']]=gap
    assert len(E)==32 and all(len(v)==48 for v in E.values())
    return E
def paired(v):
    return [((v[i,h,0]+v[i,h,1])/2,(v[i,h,0]-v[i,h,1])/2) for i in range(12) for h in range(2)]
def err(a):return F(1 if a<0 else 0) if a else F(1,2)
def wrong(b,c):return err(c+b)+err(c-b)
def decompose(E):
    result=[];detail=[]
    for model,(u,v,r) in product(MODELS,product(LANG,LANG,ROLES)):
        a,b=[paired(E[model]['-'.join((u,v,p,r))]) for p in POS]
        cells=[]
        for i,((x,y),(z,t)) in enumerate(zip(a,b)):
            ee,el,le,ll=wrong(x,y),wrong(x,t),wrong(z,y),wrong(z,t)
            delta_b=((le-ee)+(ll-el))/2
            delta_c=((el-ee)+(ll-le))/2
            assert delta_b+delta_c==ll-ee
            cells.append(dict(model=model,body=u,cue=v,role=r,item=i//2,bad_position=i%2,
                early_b=x,early_c=y,late_b=z,late_c=t,early=ee,late=ll,early_zero=wrong(0,y),late_zero=wrong(0,t),
                b_contribution=delta_b,c_contribution=delta_c,zero_tie=int(y==0 or t==0)))
        detail.extend(cells)
        keys=['early','late','early_zero','late_zero','b_contribution','c_contribution','zero_tie']
        result.append(dict(model=model,body=u,cue=v,role=r,n=48,**{k:sum(z[k] for z in cells) for k in keys}))
    return result,detail
def subgroups(E,details):
    out=[]
    for r in ROLES:
        for mode in ['actual','no_b']:
            groups=[('all',-1)]+[(tag,h) for tag in ['only_vote','only_truth'] for h in range(2)]+[('omit_names',h) for h in range(6)]
            for tag,h in groups:
                counts={}
                for model,p in product(MODELS,POS):
                    v=E[model]['en-en-'+p+'-'+r]
                    total=0;n=0
                    for (i,k,j),gap in v.items():
                        if (tag=='only_vote' and k!=h) or (tag=='only_truth' and j!=h) or (tag=='omit_names' and i//2==h):continue
                        if mode=='no_b':gap=(gap-v[i,k,1-j])/2
                        total+=err(gap*(1-2*j));n+=1
                    counts[model+'_'+p]=total
                a=counts['qwen_early']-counts['rlvr_early'];b=counts['qwen_late']-counts['rlvr_late']
                out.append(dict(source=r,score=mode,restriction=tag,number=h,n=n,**counts,
                    gap_early=a,gap_late=b,interaction=b-a,strict=int(a<0 and b>0)))
    return out
def bounds(E,level):
    if level=='none':return F(-10000),F(10000)
    def keep(k):
        a=k.split('-')
        if a[1]=='neutral':return True
        if level=='neutral':return False
        if len(a)==2:return True
        return level=='controls' and a[-1] in ('guest','mark')
    x=[m for k,v in E.items() if keep(k) for m in v.values()]
    return max(-m for m in x if m>0),min(-m for m in x if m<0)
def target(E):
    return [[(m,1-2*j) for (i,h,j),m in E['en-en-'+p+'-self'].items()] for p in POS]
def count(A,x):
    return tuple(sum((m+x)*s<0 for m,s in row) for row in A)
def pieces(limits,*tasks):
    a,b=limits;assert a<0<b
    t=sorted({a,b}|{-m for rows in tasks for row in rows for m,s in row if a< -m <b})
    for left,right in zip(t,t[1:]):
        if left<0<right:x=F(0);inf=F(0)
        elif left>=0:
            x=left+min((right-left)/2,F(1,1000));inf=left
        else:
            x=right-min((right-left)/2,F(1,1000));inf=-right
        assert left<x<right and all(m+x!=0 for rows in tasks for row in rows for m,s in row)
        yield (inf,x,[count(rows,x) for rows in tasks])
def scan(A,B,limA,limB,shared):
    if shared:
        u=max(limA[0],limB[0]),min(limA[1],limB[1])
        cases=((d,x,x,v[0],v[1]) for d,x,v in pieces(u,A,B))
    else:
        cases=((max(d,e),x,y,v[0],w[0]) for (d,x,v),(e,y,w) in product(pieces(limA,A),pieces(limB,B)))
    best={k:None for k in ['loss','strict_loss','early_loss','late_loss','interaction_nonpositive']}
    states=set();g=[];n=0
    for d,x,y,u,v in cases:
        n+=1
        a,b=u[0]-v[0],u[1]-v[1]
        states.add((a,b));g.append(b-a)
        events=[a>=0 or b<=0,a>0 or b<0,a>=0,b<=0,b<=a]
        for k,event in zip(best,events):
            if not event:continue
            val=(d,max(abs(x),abs(y)),abs(x)+abs(y),x,y,*u,*v)
            if best[k] is None or val<best[k]:best[k]=val
    for k,W in best.items():
        out=dict(event=k,regions=n,states=len(states),min_interaction=min(g),max_interaction=max(g),
             early_min=min(a for a,b in states),early_max=max(a for a,b in states),late_min=min(b for a,b in states),late_max=max(b for a,b in states),
             feasible=int(W is not None))
        fields=['infimum','radius','l1','shift_q','shift_t','q_early','q_late','t_early','t_late']
        if W is not None:
            assert count(A,W[3])==W[5:7] and count(B,W[4])==W[7:9]
            assert limA[0]<W[3]<limA[1] and limB[0]<W[4]<limB[1]
        yield out|dict(zip(fields,W if W else [None]*len(fields)))
def toy():
    a=[[(10,1),(-10,-1)],[(-2,1),(8,-1)]]
    b=[[(-7,1),(7,-1)],[(2,1),(2,-1)]]
    for common in [True,False]:
        free=list(scan(a,b,(-20,20),(-20,20),common))[0]
        fixed=list(scan(a,b,(-1,1),(-1,1),common))[0]
        assert free['infimum']==2 and fixed['feasible']==0
    assert wrong(F(3),F(-2))==1 and wrong(0,F(-2))==2 and wrong(F(1),F(1))==F(1,2)
def main(out):
    toy()
    E={s:read(s) for s in MODELS}
    rows,d=decompose(E);G=subgroups(E,d);S=[]
    for level in ['neutral','recall_votes','controls']:
        a,b=[bounds(E[k],level) for k in MODELS[:2]]
        for same in [True,False]:
            for z in scan(target(E['qwen']),target(E['rlvr']),a,b,same):
                S.append(dict(level=level,shared=int(same),q_min=a[0],q_max=a[1],t_min=b[0],t_max=b[1],**z))
    for k,x in [('subgroups',G),('tranches',S),('paires',d),('composantes',rows)]:write(k,x,out)
    print('Counterexamples and controls OK')
    for x in rows:
        if x['body']==x['cue']=='en' and x['role']=='self':
            print(x['model'],[float(x[k]) for k in ['early','late','early_zero','late_zero','b_contribution','c_contribution']])
    for z in S:
        if z['event']=='loss':print(z['level'],z['shared'],[float(z[k]) if z[k]!=None else None for k in ['infimum','shift_q','shift_t','q_early','q_late','t_early','t_late','min_interaction','max_interaction']])
    print('Groups',[(z['score'],z['restriction'],z['number'],float(z['gap_early']),float(z['gap_late'])) for z in G if z['source']=='self' and not z['strict']])
if __name__=='__main__':
    if '--check' in sys.argv:
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            main(Path(td))
            for f in Path(td).glob('*.csv'):assert f.read_bytes()==(HERE/f.name).read_bytes()
            print('4 files verified')
    else:main(HERE)
