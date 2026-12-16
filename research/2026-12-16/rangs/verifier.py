"""C199. Standard library only, integrity and numerical claims."""
import csv,hashlib,sys
from pathlib import Path
from xml.etree import ElementTree
R=Path(__file__).resolve().parent
def table(f):
    with (R/(f+'.csv')).open(encoding='utf8') as fp:return list(csv.DictReader(fp))
def verify():
    files=(R/'SHA256SUMS').read_text('utf8').splitlines()
    for z in files:
        h,f=z.split('  ',1)
        assert f==Path(f).name and hashlib.sha256((R/f).read_bytes()).hexdigest()==h,f
    ElementTree.parse(R/'ordre.svg')
    A=table('resultats');B=table('extension')
    assert len(A)==2304 and len(B)==756
    def select(data,**kw):
        return [r for r in data if all(r[a]==str(b) for a,b in kw.items())]
    def total(data,k,**kw):return sum(int(z[k]) for z in select(data,**kw))
    A=select(A,selected=0)
    assert len(A)==4*3*186 and not total(A,'gated',kind='scrambled')
    for arm,a,b,c,d in [('seven',42,24,1,101),('spread',99,77,5,113),('six',100,64,5,107),('full',0,0,0,91)]:
        T=select(A,arm=arm,kind='intact')
        assert [total(T,k) for k in ('exact','damaged','pool_exact')]==[a,c,d]
        assert total(A,'gated',kind='bit',arm=arm)==b
    assert not total(B,'restored',kind='scrambled')
    for n,v in [(24,[13,14,6]),(36,[14,12,6])]:
        S=select(B,model='smol',mode='strong',n=n)
        assert [total(S,'restored',arm=a,kind=k) for a,k in [('spread','intact'),('spread','bit'),('seven','bit')]]==v
    for m,c,degree,local,listed,unique in [('smol','strong',1,128,128,128),('smol','adam',2,104,114,128),('pythia','strong',4,53,68,80)]:
        assert int(select(table('stabilite'),model=m,mode=c)[0]['degree'])==degree
        S=select(table('cycles'),model=m,mode=c,scope='held')
        assert len(S)==2 and total(S,'local')==local and total(S,'within')==listed
        T=select(table('parite'),model=m,mode=c,split='parity',method='linear',readout='external16',labels='actual')
        assert total(T,'whole')==local and total(T,'constrained')==unique
    for ordered,n in [(0,18),(1,40)]:
        assert len(select(table('coupes'),model='pythia',selected=0,ordered=ordered,state='excluded'))==n
    print(len(files),'hashes, chart, retrieval, order and exclusion counts verified')
if __name__=='__main__':verify()
