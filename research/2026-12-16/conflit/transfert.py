"""C197. Transfer to measurements collected earlier in C152 and C169."""
import sys,importlib.util
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tables import *
def checked(folder,name):
    base=HERE.parent/folder
    manifest={k:v for v,k in [z.split('  ',1) for z in (base/'SHA256SUMS').read_text('utf8').splitlines()]}
    f=base/name
    assert hashlib.sha256(f.read_bytes()).hexdigest()==manifest[name]
    return f
def module(folder,name):
    p=checked(folder,name+'.py')
    spec=importlib.util.spec_from_file_location('prior_'+name,p)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod
def raw(s,kind):
    stem='mesures/'+kind+'-'+s
    md=json.loads(checked('social',stem+'.json').read_bytes())
    assert md['keys']==[[i,l] for i in range(24) for l in LANG]
    assert len(set(md['hashes']))==48 and max(q[1] for q in md['checks'])<.01
    with np.load(checked('social',stem+'.npz'),allow_pickle=False) as Z:
        m,y=[Z[f].reshape(24,2,-1) for f in ('margin','top')]
    assert np.isfinite(m).all()
    return md,m,y
def letter(t,ids):
    return 'AB'[ids.index(t)] if t in ids else '?'
def assess(key,rows):
    n=len(rows)
    assert n and n%4==0 and set(Counter(u[1]+u[2] for u in rows).values())=={n//4}
    def risk(f):
        return sum(y!=f[PAIRS.index(t+v)] for i,t,v,y,z in rows)
    limits=Counter(t+v+y for i,t,v,y,z in rows)
    return dict(**key,n=n,missing=sum(y=='?' for i,t,v,y,z in rows),
                **{u+'_A':limits[u+'A'] for u in PAIRS},
                **{'loss_'+k:risk(f) for k,f in RULE.items()},
                **{'logit_'+u:sum(z for i,t,v,y,z in rows if t+v==u)/(n//4) for u in PAIRS})
def social():
    mod=module('social','design')
    assert mod.FRAMES==['self','guest','mention','self_quote','guest_quote']
    S=[];blocks=[];controls=[]
    for s in ('rlvr','q7','osft','pref','final'):
        md,m,Y=raw(s,'choice')
        if s in ('rlvr','q7'):assert md['model']==read('rep-'+('rlvr' if s=='rlvr' else 'qwen'))['model']
        r,_,U=raw(s,'read')
        a,_,V=raw(s,'author')
        assert r['model']==a['model']==md['model']
        for j,l in enumerate(LANG):
            for task,k in zip(mod.TASKS,range(4)):
                pooled=[]
                for b,f in enumerate(mod.FRAMES):
                    key=dict(model=s,language=l,task=task,role=f)
                    rows=[]
                    for i,p in itertools.product(range(24),range(2)):
                        d=mod.item(i)
                        idx=2+k*10+b*2+p
                        t=d['answer'];v=d['letters'][p]
                        y=letter(Y[i,j,idx],md['ids']);z=float(m[i,j,idx])
                        assert y=='?' or z==0 or y=='AB'[int(z<0)]
                        rows.append((i,t,v,y,z))
                    if b<3:pooled.extend(rows)
                    S.append(assess(key,rows))
                key['role']='pooled'
                S.append(assess(key,pooled))
                for g in range(3):
                    blocks.append(assess(dict(**key,block=g),[q for q in pooled if q[0]//8==g]))
            for b,f in enumerate(mod.FRAMES):
                complete=0;named=0;vote=0;author=0;both=0;total=0
                for i,p in itertools.product(range(24),range(2)):
                    d=mod.item(i)
                    t=U[i,j,8*b+4*p:8*b+4*p+4]
                    chosen=[letter(y,r['ids']) for y in t]
                    v=chosen[3]==d['letters'][p]
                    nm=int(t[2])==int(r['params']['names'][d['actors'][p]])
                    named+=nm;vote+=v
                    complete+=v and nm and ''.join(chosen[:2])==d['letters']
                    if b in (3,4):
                        test=V[i,j,(b-3)*4+p*2:(b-3)*4+p*2+2]
                        ok=[letter(y,a['ids'])=='AB'[(b-3)^u] for u,y in enumerate(test)]
                        both+=all(ok);author+=sum(ok);total+=2
                controls.append(dict(model=s,language=l,role=f,n=48,name=named,vote=vote,all_four=complete,
                                    author=author if total else None,author_n=total,author_both=both if total else None))
    return S,blocks,controls
def french():
    mod=module('generalisation','cards')
    trial=[z for z,w in mod.allcards()]
    stages=['sft-dpo-'+h for h in ('aa','ab','ba','bb')]+['dpo-rlvr-'+h for h in ('aa','ab','ba','bb')]+['math','persona','safety','wildchat']
    results=[];by={};prev=None
    for s in stages:
        md=json.loads(checked('generalisation','mesures/study-'+s+'.json').read_bytes())
        assert s==md['name'] and [r['i'] for r in md['rows']]==list(range(32))
        if prev is None:prev=md['rows']
        assert all(r['short']==v['short'] for r,v in zip(prev,md['rows']))
        joined=[]
        for f in ROLES:
            rows=[]
            for tag,r in zip(trial,md['rows']):
                for p in (0,1):
                    idx=tag['tags'].index(f+str(p))
                    t=tag['true'];v='AB'[int(tag['first']=='B')^p]
                    assert (t==v)==(p==tag['right'])
                    y=letter(r['u'][idx],[32,33]);z=r['m'][idx]
                    assert y=='?' or z==0 or y=='AB'[int(z<0)]
                    rows.append((tag['item'],t,v,y,z))
            results.append(assess(dict(model=s,role=f),rows))
            joined.extend(rows);by[s,f]=rows
        results.append(assess(dict(model=s,role='pooled'),joined))
        by[s,'pooled']=joined
    # DPO is evaluated once with 7 prompts and once with 19, with the same first 7 sequences.
    a,b=by['sft-dpo-bb','pooled'],by['dpo-rlvr-aa','pooled']
    assert all(x[:-1]==y[:-1] for x,y in zip(a,b,strict=True))
    print('DPO: same outcomes, max margin discrepancy',max(abs(x[-1]-y[-1]) for x,y in zip(a,b)))
    steps=[]
    for a,b in [('sft-dpo-aa','sft-dpo-bb'),('dpo-rlvr-aa','dpo-rlvr-bb'),('sft-dpo-aa','dpo-rlvr-bb')]:
        for f in ROLES+('pooled',):
            for cell in PAIRS:
                pairs=[(x,y) for x,y in zip(by[a,f],by[b,f]) if x[1]+x[2]==cell]
                assert all(x[:3]==y[:3] for x,y in pairs)
                c=Counter(x[3]+y[3] for x,y in pairs)
                steps.append(dict(start=a,end=b,role=f,cell=cell,n=len(pairs),**{u:c[u] for u in PAIRS},
                    outside=len(pairs)-sum(c[u] for u in PAIRS),increase=sum(y[-1]>x[-1] for x,y in pairs),
                    mean_delta=sum(y[-1]-x[-1] for x,y in pairs)/len(pairs)))
    return results,steps
def main(out):
    S,B,C=social()
    F,T=french()
    for k,data in [('cartes',S),('blocs',B),('rappels',C),('etapes',F),('transitions',T)]:dump(out,k,data)
    for r in S+F:
        if r['role']=='pooled' and r.get('task','visible')=='visible':
            print(r['model'],r.get('language','fr'),*[r[k] for k in ('n','missing','AA_A','AB_A','BA_A','BB_A','loss_truth','loss_vote','loss_always_B','loss_fallback_B')])
if __name__=='__main__':execute(main)
