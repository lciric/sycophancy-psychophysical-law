"""C201. Portable manifest and numerical checks."""
import hashlib,csv,xml.etree.ElementTree as ET
from pathlib import Path
D=Path(__file__).resolve().parent
def table(f,**L):
    with open(D/(f+'.csv'),encoding='utf8') as fp:
        return [r for r in csv.DictReader(fp) if all(r[k]==str(v) for k,v in L.items())]
def total(L,k):return sum(int(t[k]) for t in L)
def main():
    H=(D/'SHA256SUMS').read_text('utf8').splitlines()
    for z in H:
        s,f=z.split('  ',1)
        assert f==Path(f).name and hashlib.sha256((D/f).read_bytes()).hexdigest()==s,f
    ET.parse(D/'exemples.svg')
    R=table('resume');V=table('transposition')
    assert len(R)==10 and len(V)==7
    assert total(R,'good')==1564 and total(V,'good')==701
    assert total(table('resume',language='en'),'single')==0
    assert total(table('lecteurs',rule='m_plane5'),'hits')==1920 and total(V,'plane5')==896
    assert total(table('transposition'),'out')==72
    assert len(table('affines',strict=1))==2 and len(table('affines',strict=0))==160
    assert len(table('saturation',group='all',K='inf'))==352 and len(table('saturation',K='inf'))==1050
    assert len(table('stabilite',group='all',K='inf'))==338
    assert [int(r['hits']) for r in table('choix_bilan')]==[1920,1920,1844]
    assert int(table('permanentes',study='C176',model='joint',language='both')[0]['all_four'])==268656964
    G=table('tours',base='sft',target='rlvr',scope='all')
    assert total(G,'loses')==total(G,'linked')==56 and total(G,'not_positive')==0
    G=table('tours',base='sft',target='rlvr',scope='mask')
    assert total(G,'loses')==23 and total(G,'larger')==13
    assert total(table('tours',base='sft',target='dpo',scope='mask'),'not_positive')==1
    assert total(table('greffes',scope='single',base='sft',feature='self_track'),'lower')==4
    assert total(table('greffes',scope='single',base='sft',feature='strict'),'lower')==3
    assert total(table('lettres',pair='sft-dpo',scope='self',start='aa',end='bb'),'errors')==2
    P=table('previsions')
    assert len(P)==4032
    for z in table('pertes'):
        A=[r for r in P if all(r[k]==z[k] for k in ('model','language','arm','target'))]
        assert len(A)==48 and total(A,'truth')==int(z['events'])
        for k in ('stratum','base','choice','m4','m8'):
            assert abs(float(z[k])-sum((float(r[k])-int(r['truth']))**2 for r in A)/48)<1.e-10
    print(len(H),'files verified, XML, cubes, decisions, transfers, trajectories and Brier losses OK')
if __name__=='__main__':main()
