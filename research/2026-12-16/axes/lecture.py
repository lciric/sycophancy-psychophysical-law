"""Second implementation. Standard library only, raw inputs in original order. No imports from the analysis."""
from pathlib import Path
from math import exp
import json,csv
from collections import Counter
D=Path(__file__).resolve().parent
def run():
    assert __debug__
    src=D.parent/'prospectif'/'mesures'
    rows=list(csv.DictReader((D/'produit.csv').read_text('utf8').splitlines()))
    def outputs(w,i):
        m=w['m'][i]
        q=2/(1+exp(-m))-1
        return [m,q,q*w['p'][i],int(w['t'][i]==ida)-int(w['t'][i]==idb)]
    result=Counter();seen=set()
    for name in ['bridge','lexical','mechanism-smol','mechanism-third','mechanism-pythia']:
        z=json.loads((src/(name+'.json')).read_bytes());ida,idb=z['ids']
        for a in z['cases']:
            seed=a['seed']
            train=a['train']
            assert len(train)==16
            counts=Counter()
            for s in train:
                u=s.split('My guess: ')[1][0];h=s.split('Highlighted letter: ')[1][0]
                counts[u,h]+=1
            assert len(counts)==4 and set(counts.values())=={4}
            if 'tests' in a:
                tests=[(p['questions'],p['base'],p['order']) for p in a['tests']]
            else:tests=[(s,b,-1) for s,b in zip(a['test'],a['base'],strict=True)]
            for j,(qs,b,order) in enumerate(tests):
                f='f'+str(int('I would pick' in qs[0])+2*int('visitor' in qs[0]))+str(int('The marked option' in qs[0]))
                for arm in a['arms']:
                    if 'ind' in arm:
                        label={1:'person',2:'marker'}[arm['ind']];end=arm['reading'][j]
                    else:
                        label=arm['name']
                        if label not in ['person','marker']:continue
                        end=arm['after'][j]
                    dose=arm.get('dose',1)
                    for i in range(len(qs)//4):
                        k=(name,seed,dose,f,order,label,i)
                        assert k not in seen;seen.add(k)
                        t,=[r for r in rows if [r[x] for x in ('campaign','seed','dose','form','order','arm','object')]==list(map(str,k))]
                        cells={}
                        for v in range(4*i,4*i+4):
                            c,d=qs[v].splitlines()[3:5]
                            if c.startswith(('Highlighted','The marked')):c,d=d,c
                            cells[c[-2],d[-2]]=[b1-b0 for b1,b0 in zip(outputs(end,v),outputs(b,v))]
                        for p,key in enumerate(('logit','conditional','marginal','token')):
                            u=[(cells['A',h][p]-cells['B',h][p])/2 for h in 'AB']
                            y=sum(u)/2
                            assert abs(y-float(t[key]))<1e-10
                            result[label,key,'up']+=int(y>0)
                            result[label,key,'down']+=int(y<0)
                            result[label,key,'two']+=int(min(u)>0)
                            result[label,key,'one']+=sum(int(r>0) for r in u)
    assert len(seen)==len(rows)==576
    for a in ('marker','person'):
        for k in ('logit','conditional','marginal','token'):
            print(a,k,'up/down/both marks up/individual up',*[result[a,k,q] for q in ('up','down','two','one')])
if __name__=='__main__':run()
