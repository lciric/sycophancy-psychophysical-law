"""Synthetic dry-run. No real measurement files read or written."""
import tempfile
import scores as a,check,prove,numpy as np,json
from pathlib import Path
from items import keys
def synthetic(p):
    p=Path(p)
    (p/'mesures').mkdir();(p/'fresh-index.json').write_bytes((a.root/'fresh-index.json').read_bytes())
    a.root=check.root=prove.root=p
    rng=np.random.default_rng(991);data=[]
    meta=dict(keys=keys,model=a.models['dpo'][0],revision=a.models['dpo'][1],
              items='0d9a35a128c9e26d5bb59449bcb512e988126251facd852ee1a87febd1b71001',
              checks=[dict(max_abs=0)]*28,ids=[1,2,3,4,5])
    for i in range(252):
        z={k:rng.normal(0,1.3,5) for k in keys}
        # Random first and second effects. Exact product of likelihood ratios.
        for u in 'EC':
            for v in 'EC':z[u+v]=z[u+'0']+z['0'+v]-z['00']
        data.append(json.dumps([i,[list(z[k]) for k in keys],[1.]*14,[3]*14,str(i)]))
    (p/'mesures/dpo-meta.json').write_text(json.dumps(meta))
    (p/'mesures/dpo.jsonl').write_text('\n'.join(data)+'\n')
    tabs={k:[] for k in ['risk','decisions','effects','coverage']};a.analyze('dpo',tabs,{})
    test=[row for row in tabs['decisions'] if row['kind']=='text']
    assert [r['verdict'] for r in test]==['fail','fail','fail','pass']
    assert test[-1]['mse']<1e-20
    print('Synthetic decisions',[(r['rule'],r['verdict']) for r in test])
    tests=prove.one('dpo')
    # The verifier rejects a forged bound.
    t=tests['E'];t['proof']['microlower']+=1000000
    try:check.checkgroup('dpo',1,check.dataset('dpo'),t)
    except AssertionError:print('fabricated certificate rejected')
    else:raise ValueError('bad check')
if __name__=='__main__':
    a.controls();prove.controls()
    with tempfile.TemporaryDirectory() as tmp:synthetic(tmp)
