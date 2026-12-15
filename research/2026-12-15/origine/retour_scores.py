from probe_scores import *
import gzip
def main(dest,n):
    r=['reverse','reverseinv','other','otherinv'][:n]
    names=['nov','inverse']+r
    data,ch=obtain(['probe-sft0']+[s+'-'+a for s in ['dense','route'] for a in names])
    save(dest,'retour_checks',ch)
    orig=read('dense-nov-meta')['rows'];base=[v['index'] for v in orig]
    fits=[];scores=[];cases=[]
    ids=np.frombuffer(gzip.decompress((dest/'order.i32.gz').read_bytes()),dtype='<i4')
    pool=read('matched')['records']
    expected=[]
    for src in sorted({v['source'] for v in pool}):
        rr=sorted([v for v in pool if v['source']==src],key=lambda v:(2*v['prefix']+
                     max(sum(v['lengths'][:2]),sum(v['lengths'][2:])),v['index']))
        expected.extend([a['index'] for a in rr[3:6]])
    for i,name in enumerate(names):
        m=read('dense-'+name+'-meta')
        a=[t['index'] for t in m['rows']]
        assert m['arm']==name and len(m['steps'])==3 and m['control']<1.e-7
        assert all(ids[t['rank']]==t['position'] and t['lot']==t['rank']//128+1 for t in m['rows'])
        if name.startswith('reverse'):assert a==base[8:]+base[4:8]+base[:4]
        if name.startswith('other'):
            assert not set(a)&set(base) and sorted(a)==sorted(expected)
            assert all(x['rank']<y['rank'] for x,y in zip(m['rows'],m['rows'][1:]))
        if i%2==1:assert m['rows']==read('dense-'+names[i-1]+'-meta')['rows']
        assert m['sign']==[(-1)**i]*12 and len(m['final'])==len(m['ref'])==len(a)==12
        h=(np.array(m['final'])-m['ref'])*np.array(m['sign'])
        assert all(t['n']==8030326784 for t in m['steps'])
        assert max(abs(np.array(m['steps'][0]['pre'])-m['ref'][:4]))<.001
        cost=sum(t['tokens'] for t in m['steps'])
        assert cost==sum(2*pool[j]['prefix']+sum(pool[j]['lengths'][:2]) for j in a)
        fits.append(dict(arm=name,n=len(a),improved=int(sum(h>0)),score=h.mean(),loss=np.logaddexp(0,-5*h).mean(),tokens=cost))
    w=boot(16)
    for reader in ['score','L','mode']:
        for scope in ('dense','route'):
            get=lambda k:data[scope+'-'+k][reader]['Q']
            first=(get('nov')-get('inverse'))/2
            for name in r[::2]:
                val=(get(name)-get(name+'inv'))/2
                for field,v in [('effect',val),('difference',val-first)]:
                    scores.append(dict(reader=reader,scope=scope,arm=name,term=field,positive=int((v>0).sum()),
                            **interval('value',w@v,8 if reader=='score' else 1)))
                if reader=='score':
                    for j in range(len(val)):
                        cases.append(dict(scope=scope,arm=name,group=65+4*j,base=first[j],result=val[j]))
    save(dest,'retour_fit',fits);save(dest,'retour_effects',scores);save(dest,'retour_groups',cases)
    print('Retours OK',n)
if __name__=='__main__':main(Path(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 4)
