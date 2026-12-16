"""C200. Fast integrity and arithmetic checks with standard Python. See Methodes.md for certificate checking."""
from pathlib import Path
import hashlib,csv,itertools,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parent
def read(n):
    with open(R/(n+'.csv'),encoding='utf8') as fp:return list(csv.DictReader(fp))
def verify():
    hashes=[s.split('  ',1) for s in (R/'SHA256SUMS').read_text('utf8').splitlines()]
    for sha,f in hashes:
        assert Path(f).name==f and hashlib.sha256((R/f).read_bytes()).hexdigest()==sha,f
    ET.parse(R/'resultats.svg')
    A=read('decisions')
    assert len(A)==39
    for t,expected in dict(raw='124',sigmoid='124',half='124',twice='234',cubic='233',bounded='334',rank='233',
                           mass12='122',train3='125',train4='123',mass='233',both='112',mix='112').items():
        assert ''.join(z['minimum'] for z in A if z['transform']==t)==expected,t
    assert ''.join(z['thresholds'] for z in A if z['transform']=='sigmoid')=='750'
    assert all(int(z['before'])==1 and int(z['after'])==int(z['p']) for z in read('universel'))
    P=read('precision_exacte')
    assert sum(int(x['tests']) for x in P)==215 and max(float(x['error_approx']) for x in P)<5.05e-15
    assert min(float(x['radius']) for x in P)>3.75e-7
    H=read('equilibre')
    assert len(H)==1188
    for key,answer,null,wins,last in [
        (('smol','strong'),[12494,12498,12541],[97,95,95],[24,0],196),
        (('smol','adam'),[9446,10108,10546],[88,86,82],[82,17],196),
        (('pythia','strong'),[3759,6105,6947],[102,98,104],[98,3],187)]:
        for lab,target in [('null',null),('actual',answer)]:
            a=[r for r in H if (r['model'],r['mode'])==key and r['mask']!='127' and r['labels']==lab]
            def s(k,mask=None):return sum(int(z[k]) for z in a if mask is None or mask==z['mask'])
            assert len(a)==196 and [s(k) for k in ['direct','successive','joint']]==target
        assert sum(set(r['order'][-2:])==set('03') for r in a)==last
        assert [sum(s('successive',m)>s(k,m) for m in set(r['mask'] for r in a)) for k in ['direct','joint']]==wins
    E=[r for r in read('echelles') if r['n']=='36']
    assert len(E)==12 and [sum(z[k]=='strict' for z in E) for k in ['raw','half','sigmoid','twice']]==[12,12,10,8]
    C=read('couverture')
    M=set(int(r['anycycle']) for r in C)
    assert (len(C),len(M),max(u.bit_count() for u in M),max((u|v).bit_count() for u,v in itertools.product(M,repeat=2)))==(3879,68,8,11)
    assert len(read('multiple'))==3 and len(read('rivaux'))==12
    assert [r['status'] for r in read('collectif') if r['n']=='36']==['beaten']*12
    assert [r['all5'] for r in read('rappels') if r['stage']=='both']==['25','0']
    for l,t,j in [('fr','guest-self',8),('fr','mark-self',8),('en','guest-self',4),('en','mark-self',5)]:
        V=[r for r in read('objets') if r['language']==l and r['contrast']==t]
        x=[r for r in V if r['unit']=='parcel']
        assert sum(int(r['total']) for r in x)==4095 and sum(int(r['total']) for r in V)==4095+63
        assert x[j]['reversal']=='1' and x[j]['raw_opposite']=='0' and not any(int(r['reversal']) for r in x[:j])
        assert all(r['reverse_clip']=='0' for r in read('role') if r['base']=='math' and r['group']=='all')
    print(len(hashes),'hashes, XML, degrees, transfer, assignment, role controls and deletions OK')
if __name__=='__main__':verify()
