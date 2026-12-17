"""C206. Remove the privileged product. Recheck every surviving quadruple and seek the first feasible single."""
from classement import *
def main():
    H=[];W=[]
    path=D/'sans036.json.gz'
    audit='--check' in sys.argv
    cert=json.loads(gzip.decompress(path.read_bytes())) if audit else {}
    keys=set()
    for c in cubes():
        Z=axes(c)
        candidates=[tuple(map(int,v['axes'].split())) for v in read('classement') if v['model']==c.key and v['feasible']=='1']
        if not candidates:assert c.key=='pythia_strong';continue
        if c.key=='smol_strong':candidates+=[(0,35)]+[(k,35) for k in range(1,35)]+[(35,k) for k in range(36,64)]
        for p in candidates:
            g,F=features(c,Z,p)
            F=np.delete(F,28,axis=1)
            for q in [4,8]+[i for i in range(16) if i not in (4,8)]:
                E=adjacent(c,q)
                k=c.key+'_'+enc(p)+f'_{q}'
                keys.add(k)
                if not audit:cert[k]=dual.solve(c,E,F,False)
                v=cert[k]
                dual.verify(c,E,F,False,v)
                if not v[0]:
                    W.append(dict(model=c.key,axes=enc(p),q=q,relations=len(v[1]),
                        min_gap=fmt(min(c.m[E[j][0],q]-c.m[E[j][1],q] for j,n in v[1]))))
                    break
            H.append(dict(model=c.key,axes=enc(p),ok=v[0],failed='' if v[0] else q))
            if v[0] and c.key=='smol_strong':break
    assert keys==set(cert)
    if not audit:path.write_bytes(gzip.compress(json.dumps(cert,separators=(',',':')).encode(),mtime=0))
    write('retrait',H)
    if W:write('echecs',W)
    print([x for x in H if x['ok']],len(cert),path.stat().st_size)
if __name__=='__main__':main()
