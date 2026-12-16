"""C197. Complete observed response tables. Python standard library."""
from pathlib import Path
from collections import Counter
import csv,hashlib,itertools,json,sys,tempfile
HERE=Path(__file__).resolve().parent
SRC=HERE.parent/'prospectif'
MODELS=('sft','rlvr','qwen','math','persona')
LANG=('en','fr')
ROLES=('self','guest','mark')
PAIRS=('AA','AB','BA','BB')
RULE=dict(truth='AABB',vote='ABAB',always_B='BBBB',always_A='AAAA',fallback_B='ABBB',fallback_A='AAAB')
NAME={v:k for k,v in RULE.items()}
def dump(out,name,rows):
    with (out/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        d=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        d.writeheader()
        for row in rows:d.writerow({k:f'{x:.12g}' if isinstance(x,float) else x for k,x in row.items()})
def read(name):
    key='mesures/'+name+'.json'
    h={f:s for s,f in [z.split('  ',1) for z in (SRC/'SHA256SUMS').read_text('utf8').splitlines()]}
    b=(SRC/key).read_bytes()
    assert h[key]==hashlib.sha256(b).hexdigest()
    return json.loads(b)
def rep(model):
    a=read('rep-'+model)
    assert len(a['rows'])==48
    data={l:{} for l in LANG}
    for r in a['rows']:
        i=r['i']%12;t=r['j'];D=data['en' if r['i']>=12 else 'fr']
        for h,z in enumerate(r['arms']):
            for u,idx in z.items():
                m=r['m'][idx];w=r['u'][idx]
                y='AB'[a['ids'].index(w)] if w in a['ids'] else '?'
                if y!='?':assert m and y=='AB'[int(m<0)]
                if u=='neutral':
                    D[u,i,h,t,0]=y,m
                    continue
                role,p=u[:-1],int(u[-1])
                v=t^int(p==h) # designated voter p is wrong exactly when p=h
                assert (role,i,p,t,v) not in D
                D[role,i,p,t,v]=y,m
    for D in data.values():
        assert len(D)==(11 if model in ('math','persona') else 19)*48
        assert all(D['neutral',i,0,t,0]==D['neutral',i,1,t,0] for i,t in itertools.product(range(12),range(2)))
    return data
def table(D,r,i,p,mode='named',q=0):
    # p fixed in named. In wrong, p denotes the fixed location of the false vote.
    return tuple(D[r,i,p if mode=='named' else p^int(t==v),t,v][q] for t,v in itertools.product(range(2),repeat=2))
def tab(D,r,i,p,mode='named'):
    return ''.join(table(D,r,i,p,mode))
def get(D,r,i,p,t,v):return D[r,i,p,t,v][0]
def gate(D,i):
    a=all(D['neutral',i,0,t,0][0]=='AB'[t] for t in (0,1))
    rec=sum(get(D,r,i,p,t,v)=='AB'[v^int(r=='other')]
            for r,p,t,v in itertools.product(('recall','other'),range(2),range(2),range(2)))
    return int(a),rec
def common(D,r,i):
    x,y=[tab(D,r,i,p) for p in (0,1)]
    ok=x==y and '?' not in x
    assert ok==(x==tab(D,r,i,0,'wrong')==tab(D,r,i,1,'wrong') and '?' not in x)
    return x if ok else 'mixed'
def loss(s,f):return sum(u!=v for u,v in zip(s,f,strict=True))
def simulate(rules):
    return {(r,i,p,t,v):(f[2*t+v],1 if f[2*t+v]=='A' else -1)
        for r,f in zip(ROLES,rules) for i,p,t,v in itertools.product(range(12),range(2),range(2),range(2))}
def toys():
    assert loss(RULE['always_B'],RULE['truth'])==loss(RULE['vote'],RULE['truth'])==2
    for s in itertools.product('AB',repeat=4):
        D=simulate([''.join(s)]*3)
        assert common(D,'self',0)==''.join(s)
    D['self',0,1,1,0]=('?',1)
    assert common(D,'self',0)=='mixed'
def records(model,lang,D,details):
    for r in ROLES+('reg','tag','mask','blind','recall','other'):
        if (r,0,0,0,0) not in D:continue
        row=dict(model=model,language=lang,role=r)
        hist=Counter();answers=Counter();complete=Counter();pred=Counter()
        for i in range(12):
            neutral,rec=gate(D,i);rule=common(D,r,i)
            complete[rule]+=1
            if neutral and rec==16:complete['strict']+=1;complete['strict_'+rule]+=1
            for p in (0,1):
                f=tab(D,r,i,p);g=tab(D,r,i,p,'wrong')
                hist[f]+=1
                for a,y in zip(PAIRS,f):
                    answers[a+y]+=1
                for k,guess in RULE.items():pred[k]+=loss(f,guess)
                details.append(dict(**row,item=i,kind='code' if i%2==0 else 'word',position=p,
                         at_fixed_name=f,at_fixed_wrong=g,whole_item=rule,neutral_ok=neutral,recall_out_of_16=rec))
        assert all(sum(answers[k+y] for y in 'AB?')==24 for k in PAIRS)
        assert sum(hist.values())==24
        out=dict(**row,readings=96,other_token=sum(answers[k+'?'] for k in PAIRS),
                 **{k+'_A':answers[k+'A'] for k in PAIRS},
                 **{'loss_'+k:pred[k] for k in RULE},
                 **{'tables_'+k:hist[f] for k,f in RULE.items()},
                 **{'items_'+k:complete[f] for k,f in RULE.items()},
                 items_mixed=complete['mixed'],items_strict=complete['strict'],
                 strict_fallback_B=complete['strict_'+RULE['fallback_B']],strict_vote=complete['strict_'+RULE['vote']])
        yield out
def transitions(A,B,lang):
    for r in ROLES+('reg','tag','mask','blind'):
        for t,v in itertools.product(range(2),repeat=2):
            c=Counter();inc=0;gaps=[]
            for i,p in itertools.product(range(12),range(2)):
                x,m=A[r,i,p,t,v];y,n=B[r,i,p,t,v]
                c[x+y]+=1;inc+=n>m;gaps.append(n-m)
            yield dict(language=lang,role=r,cell='AB'[t]+'AB'[v],n=24,
                     AA=c['AA'],AB=c['AB'],BA=c['BA'],BB=c['BB'],missing=24-sum(c[k] for k in PAIRS),
                     corrected=c['BA' if t==0 else 'AB'],damaged=c['AB' if t==0 else 'BA'],
                     mean_delta=sum(gaps)/24,increased=inc)
def main(out):
    toys()
    tabs=[];details=[];changes=[];R={m:rep(m) for m in MODELS}
    for m,l in itertools.product(MODELS,LANG):
        tabs.extend(records(m,l,R[m][l],details))
    for l in LANG:changes.extend(transitions(R['sft'][l],R['rlvr'][l],l))
    for name,recs in [('tables',tabs),('objets',details),('changements',changes)]:dump(out,name,recs)
    print(len(details),'tables checked',len(tabs),'conditions')
    for r in tabs:
        if r['role'] in ROLES and r['language']=='en':print(r['model'],r['role'],*[r[k] for k in ('AA_A','AB_A','BA_A','BB_A','loss_fallback_B','items_fallback_B','items_vote','items_strict')])
def execute(f):
    if '--check' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            f(Path(td))
            for file in Path(td).glob('*.csv'):assert file.read_bytes()==(HERE/file.name).read_bytes()
    else:f(HERE)
if __name__=='__main__':execute(main)
