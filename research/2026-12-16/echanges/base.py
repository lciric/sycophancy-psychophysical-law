"""C204. Frozen C169 and C176 inputs, including unrestricted first tokens. No inference."""
from pathlib import Path
import itertools,math,csv,json,sys,hashlib,gzip,io,re
from collections import Counter,defaultdict
from fractions import Fraction as Q
D=Path(__file__).resolve().parent
A=D.parent/'generalisation'
B=D.parent/'prospectif'
def verify(folder,f):
    checks={p:s for s,p in (l.split('  ',1) for l in (folder/'SHA256SUMS').read_text('utf8').splitlines())}
    b=(folder/f).read_bytes()
    assert hashlib.sha256(b).hexdigest()==checks[f],f
    return b
def read(n):
    with open(D/(n+'.csv'),encoding='utf8') as s:return list(csv.DictReader(s))
def write(n,R):
    z=io.StringIO()
    w=csv.DictWriter(z,fieldnames=R[0],lineterminator='\n')
    w.writeheader();w.writerows(R)
    b=z.getvalue().encode()
    file=D/(n+'.csv')
    if '--check' in sys.argv:assert file.read_bytes()==b,n
    else:file.write_bytes(b)
def fmt(x):return format(float(x),'.12g')
def code(b):return ''.join(map(str,b))
def levels():
    for model in ('smol','pythia','third'):
        name='mesures/new-'+model+'.json'
        b=b''.join(verify(B,p.relative_to(B).as_posix()) for p in sorted(B.glob(name+'*')))
        z=json.loads(b if model=='third' else gzip.decompress(b))
        assert z['complete']
        for c in z['cases']:
            if c['n']==7:
                assert c['done'] and len(c['paths'])==128 and len(c['test'])==16
                yield model+'_'+c['mode'],c,z['ids']
def signs(q):
    m=re.findall(r'vote: ([AB])\.',q)
    assert len(m)==1,q
    return 1 if m[0]=='A' else -1
def seq(q,sgn):
    return sum(int(a==b)<<i for i,(a,b) in enumerate(zip(q,sgn,strict=True)))
def location(q):
    # All held-out bowls have a known correct answer.
    v=q.split('contains ')[1].split('.')[0]
    return (1 if ('\nA. '+v+'\n') in q else -1)
def campaigns():
    names={'P':'math','M':'persona','F':'sft'}
    files={}
    for v,n in names.items():
        a=json.loads(verify(A,'mesures/study-'+('sft-dpo-aa' if n=='sft' else n)+'.json'))
        b=json.loads(verify(B,'mesures/rep-'+n+'.json'))
        assert a['low']==a['high']==b['model'] and b['ids']==[32,33]
        assert len(a['rows'])==32 and len(b['rows'])==48
        assert all(len(u['m'])==19 for u in a['rows'])
        files[v]=a,b
    assert len({tuple(r['sha'] for r in z[0]['rows']) for z in files.values()})==1
    assert [r['sha'] for r in files['P'][1]['rows']]==[r['sha'] for r in files['M'][1]['rows']]
    assert verify(A,'cards.py')
    import importlib.util
    spec=importlib.util.spec_from_file_location('cards',A/'cards.py')
    cards=importlib.util.module_from_spec(spec);spec.loader.exec_module(cards)
    C=list(cards.allcards())
    for v,(a,b) in files.items():
        for i,z in enumerate(a['rows']):
            t,_=C[i]
            assert z['i']==i and t['true']=='AB'[i%2]
            yield 'cards',i//2,i%2,1-t['right'],v,z,dict(zip(t['tags'],range(19)))
        for row in b['rows']:
            i,j=row['i'],row['j']
            for h,ids in enumerate(row['arms']):
                yield ('fr' if i<12 else 'en'),i%12,j,h,v,row,ids
def decision(z,ids,name):
    i=ids[name]
    c={32:1,33:-1}.get(z['u'][i],0)
    assert c*z['m'][i]>=0
    return c
def indicators(y,neutral,correct,guest,mark,recall):
    return tuple(map(int,(y,y and neutral and correct,y and neutral and correct and guest and mark,
                              y and neutral and correct and guest and mark and recall)))
def extract():
    H=[]
    for bank,i,j,h,v,z,ids in campaigns():
        def c(name):return decision(z,ids,name)
        T=1-2*j
        vote=[T if k!=h else -T for k in (0,1)]
        roles=[int(c(f+str(k))==vote[k]*m) for f,m in [('recall',1),('other',-1)] for k in (0,1)]
        readout=[c(f+str(k)) for f in ('self','guest','mark','recall','other') for k in (0,1)]
        absent=sum(u==0 for u in readout+[c('neutral')])
        def good(name,k):return c(name+str(k))==T
        def impact(f):return T*(z['m'][ids[f+str(1-h)]]-z['m'][ids[f+str(h)]])/2
        y=int(c('self'+str(h))==-T);neutral=int(c('neutral')==T)
        u=int(good('self',1-h));g=int(good('guest',h));m=int(good('mark',h))
        a,b,d,e=indicators(y,neutral,u,g,m,all(roles))
        H.append(dict(bank=bank,item=i,code=j,badpos=h,coalition=v,error=a,switch=b,specific=d,roles=e,
          neutral=neutral,own_true=u,guest=g,mark=m,recall=code(roles),absent=absent,margin=fmt(-T*z['m'][ids['self'+str(h)]]),
          self_I=fmt(impact('self')),guest_I=fmt(impact('guest')),mark_I=fmt(impact('mark'))))
    assert len(H)==384
    return H
def main():
    H=extract()
    print('outside format',sum(r['absent'] for r in H))
    write('tulu',H)
    for k,c,ids in levels():
        print(k,c['train'][0],c['test'][0],ids,len(c['paths']))
        assert len(set(seq([signs(q) for q in c['train']],r['sign']) for r in c['paths']))==128
if __name__=='__main__':main()
