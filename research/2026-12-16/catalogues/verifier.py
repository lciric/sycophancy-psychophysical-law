"""C198 integrity, catalogue counts and key claims. Standard library only, no network."""
from pathlib import Path
import csv,hashlib,sys
from collections import Counter
ROOT=Path(__file__).resolve().parent
def read(name):
    with open(ROOT/(name+'.csv'),encoding='utf8') as f:return list(csv.DictReader(f))
def main():
    if not __debug__:raise SystemExit('Run without -O')
    manifest=(ROOT/'SHA256SUMS').read_text('utf8').splitlines()
    for line in manifest:
        digest,f=line.split('  ',1)
        assert f==Path(f).name and hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==digest,f
    A=read('ligne');B=read('direct')
    assert len(A)==len(B)==192
    for a,b in zip(A,B,strict=True):
        assert all(a[k]==b[k] for k in ('n','subset','edits','deletions','candidates','certified'))
        n=int(a['n'])
        assert int(a['candidates'])==[1+n*(128-n),n,n*(n-1)//2][int(a['deletions'])]
        assert a['certified']=='1'
    assert sum(int(x['candidates']) for x in A)==216832
    assert len(read('profils'))==128 and all(x['certified']=='1' for x in read('profils'))
    assert sum(int(x['candidates']) for x in read('profils'))==20542
    K={(x['n'],x['subset'],x['kind']):set(map(int,x['catalogue'].split())) for x in read('listes')}
    for r in read('effacer'):
        C=K[r['n'],r['subset'],r['kind']]
        a,b,v=map(int,(r['a'],r['b'],r['sign']))
        R=set(map(int,r['rows'].split()))
        assert len(R)==len(C)-int(r['erased']) and len(R-C)==int(r['added'])
        def apply(x):return x^((1<<a)|(1<<b)) if ((x>>a)^(x>>b)^v)&1 else x
        assert {apply(x) for x in R}==R and sum(apply(x)!=x for x in R)==int(r['moves'])
        if r['n']=='24' and r['subset']=='19629' and r['kind']=='intact' and r['erased']=='0':
            assert C-R=={52,104} and R-C=={9,65} and int(r['moves'])==10
    R=[x for x in read('essai') if x['selected']=='0']
    assert len(R)==558 and not any(int(x['accept']) for x in R)
    A=[x for x in R if x['kind']=='intact' and x['n']==x['hits']]
    assert len(A)==42
    assert Counter(int(x['bit']) for x in A if x['n']!=x['repair_hits'])=={0:14,3:14,6:1}
    assert sum(x['n']==x['repair_hits'] for x in R if x['kind']=='bit')==1
    assert not any(x['n']==x['hits'] for x in R if x['kind']=='scrambled')
    Z=[x for x in read('syndrome') if x['selected']=='0' and x['objective']=='whitened']
    assert sum(x['n']==x['l2'] for x in Z if x['kind']=='bit')==15
    assert sum(x['n']==x['l2'] for x in Z if x['kind']=='intact')==0
    assert len(read('paire'))==360
    print(len(manifest),'hashes, 192 catalogue certificates, 640 attacks and empirical claims checked')
if __name__=='__main__':main()
