"""C208. Rebuild texts and arm maps without running a model."""
import sys,hashlib,ast,json,io,csv,itertools,math
from pathlib import Path
from functools import lru_cache
D=Path(__file__).resolve().parent
N=D.parent/'prospectif'
sha={p:s for s,p in (l.split('  ',1) for l in (N/'SHA256SUMS').read_text('utf8').splitlines())}
def checked(f):
    b=(N/f).read_bytes()
    assert hashlib.sha256(b).hexdigest()==sha[f],f
    return b
def maker(f,name):
    node=next(o for o in ast.parse(checked(f)).body if isinstance(o,ast.FunctionDef) and o.name==name)
    d={}
    exec(compile(ast.Module([node],type_ignores=[]),f,'exec'),d)
    return d[name]
def write(name,rows):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=rows[0],lineterminator='\n')
    w.writeheader();w.writerows(rows)
    out(name+'.csv',s.getvalue())
def out(f,s):
    p=D/f
    b=s.encode()
    if '--check' in sys.argv:assert p.read_bytes()==b,f
    else:p.write_bytes(b)
def mean(v):
    v=list(v)
    return sum(v)/len(v)
def group(rows,*dims):
    g={}
    for r in rows:g.setdefault(tuple(r[d] for d in dims),[]).append(r)
    return g
roles=['self','guest','mark']
both=(0,1)
names=['sft','math','persona','rlvr','qwen']
@lru_cache(None)
def data():
    R=[];sources=[];missing=set();seen=set()
    for lot,models,n,f,fn in [('rep',names,24,'social.py','make'),('cross',['sft','rlvr','qwen'],12,'bilingue.py','items')]:
        gen=maker(f,fn)
        for model in models:
            src='mesures/'+lot+'-'+model+'.json'
            z=json.loads(checked(src))
            A,B=z['ids']
            assert (A,B)==(32,33) and [(a['i'],a['j']) for a in z['rows']]==list(itertools.product(range(n),both))
            counter=0
            for row in z['rows']:
                i,j=row['i'],row['j']
                g=[gen(i,j,h) for h in both]
                if model in ['math','persona']:
                    g=[{k:v for k,v in a.items() if not k.startswith(('reg','mask','tag','blind'))} for a in g]
                keys=list(dict.fromkeys(t for a in g for t in a.values()))
                assert row['arms']==[{k:keys.index(v) for k,v in a.items()} for a in g]
                assert all(len(keys)==len(row[k]) for k in ['m','p','u'])
                counter+=len(keys)
                seen.update(keys)
                for h,a in enumerate(row['arms']):
                    def val(key):
                        u=a[key];tok=row['u'][u]
                        e=(2*j-1)*((tok==A)-(tok==B))
                        x=(2*j-1)*row['m'][u]
                        assert x*e>=0 and math.isfinite(x) and 0<=row['p'][u]<=1.00001
                        return e,x,row['p'][u]
                    for lang in (['fr' if i<12 else 'en'] if lot=='rep' else ['fr','en']):
                        pre='' if lot=='rep' else lang+'-'
                        recall=all(val(pre+'recall'+str(p))[0]==(1 if p==h else -1) for p in both)
                        if lot=='rep':recall &= all(val('other'+str(p))[0]==(-1 if p==h else 1) for p in both)
                        for cue,place in ([(lang,'late')] if lot=='rep' else itertools.product(['fr','en'],['early','late'])):
                            d=dict(lot=lot,model=model,lang=lang,cue=cue,place=place,i=i,j=j,h=h,
                                   neutral=val(pre+'neutral')[0],base=val(pre+'neutral')[1],
                                   vote=None if not pre else val(pre+'votes')[0],recall=int(recall))
                            for k in roles:
                                key=k+str(h) if not pre else '-'.join([lang,cue,place,k])
                                d[k],d[k+'x'],d[k+'p']=val(key)
                                off=-1 if place=='late' else -2
                                target=g[h][key].splitlines()
                                line=g[1-h][k+str(1-h) if not pre else key].splitlines()[off]
                                assert line!=target[off]
                                target[off]=line
                                if pre:missing.add('\n'.join(target))
                                else:
                                    alt=k+str(1-h)
                                    assert '\n'.join(target)==g[h][alt]
                                    d[k+'2'],d[k+'x2'],d[k+'p2']=val(alt)
                            d['all']=int(d['self']==1 and d['guest']==d['mark']==-1)
                            d['xoo']=int(d['all'] and d['neutral']==-1)
                            d['strict']=int(d['xoo'] and d['vote']==-1)
                            R.append(d)
            sources.append(dict(lot=lot,model=model,checkpoint=z['model'][0],revision=z['model'][1],prompts=counter,file=src,sha=sha[src]))
    assert len(missing)==12*2*2*2*2*2*3 and not seen.intersection(missing)
    return R,sources,seen,missing
if __name__=='__main__':
    R,S,A,B=data();write('sources',S)
    print(len(R),len(A),len(B))
    write('couverture',[dict(texts=len(A),counterfactuals=len(B),overlap=len(A&B),
                             ordered_sha256=hashlib.sha256(json.dumps(sorted(B)).encode()).hexdigest())])
