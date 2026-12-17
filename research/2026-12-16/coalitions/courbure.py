"""C205. Test interventions on one-dimensional cubic directions. Integer certificates."""
from separer import *
def enc(x):return ' '.join(map(str,x))
def extras(c):
    yield 'plain','none',2
    for m in choose(range(7),3):
        yield 'monomial',code(m),tuple(map(int,c.X[:,m].prod(1)))
    # Axes up to global reversal; the true B axis starts with a + slope.
    for i in range(64):
        v=np.array([1]+[1-2*(i>>k&1) for k in range(6)])
        count=((2*c.X-1)*v>0).sum(1)
        if i==0:assert (count==c.X.sum(1)).all()
        label=''.join('+' if x>0 else '-' for x in v)
        yield 'axis',label,tuple(map(int,count**3))
def targets():
    return [(7,'forced'),(14,'forced'),(14,'letter'),(13,'valid')]
def main():
    c=next(o for o in cubes() if o.key=='smol_adam')
    file=D/'axes.json.gz';audit='--check' in sys.argv
    certs=json.loads(gzip.decompress(file.read_bytes())) if audit else {}
    used=set()
    def get(E,d,k):
        used.add(k)
        if not audit:certs[k]=solve(c,E,d,False)
        z=certs[k]
        verify(c,E,d,False,z)
        if not z[0]:return 0,z[1]
        if d==2:return 1,z[1]
        coeff=next(r[-1] for r in z[1] if r[:-1]==[1,2,0,0])
        return (1 if coeff>0 else -1),z[1]
    H=[];W=[];L=[];P=[]
    true=''.join('+' if signs(q)<0 else '-' for q in c.train)
    assert true=='+--+++-'
    for q,task in targets():
        E=list(tests(c,[q],task));prefix=str(q)+'-'+task
        print(prefix,flush=True)
        for family,label,d in extras(c):
            s,t=get(E,d,prefix+'-'+family+'-'+label)
            H.append(dict(q=q,task=task,family=family,axis=label,real=int(label==true),sign=s))
            if family=='plain':
                assert not s
                orig=[E[j][1] for j,n in t]
                assert len(orig)==8 and all(n==1 for j,n in t)
                for j,n in t:
                    _,i,a,b=E[j]
                    W.append(dict(q=q,task=task,i=i,bits=code(c.X[i]),B=int(((2*c.X[i]-1)*[signs(x) for x in c.train]<0).sum()),
                        vote=int(c.vote[q]),wrong=int(c.wrong[q]),criterion=a,free=int(c.u[i,q]),margin=fmt(c.m[i,q]),mass=fmt(c.p[i,q])))
        # Any single deletion must hit the first obstruction. Check all 8 possibilities.
        for i in sorted(orig):
            T=[e for e in E if e[1]!=i]
            s,t=get(T,2,prefix+'-omit-'+str(i))
            L.append(dict(q=q,task=task,omitted=i,ok=s,other='' if s else enc(T[j][1] for j,n in t)))
        print('single edits',sum(x['ok'] for x in L if x['q']==q and x['task']==task),flush=True)
    for f,l,d in extras(c):
        if f=='plain':continue
        a,b,v,o=[z['sign'] for z in H if z['family']==f and z['axis']==l]
        # Nonzero signs are forced by infeasibility at degree 2 and convexity.
        assert v*b>=0
        P.append(dict(family=f,axis=l,real=int(l==true),forced7=a,forced14=b,free14=v,valid13=o,
            both_forced=int(a*b>0),all_letters=int(a*b>0 and b*v>0)))
    assert used==set(certs)
    if not audit:file.write_bytes(gzip.compress(json.dumps(certs,separators=(',',':')).encode(),mtime=0))
    write('courbure',P);write('retraits',L);write('cubes',W)
    for f in ('monomial','axis'):
        print(f,Counter(z['all_letters'] for z in P if z['family']==f),[z['axis'] for z in P if z['family']==f and z['all_letters']])
    print('true',next(z for z in P if z['real']))
    print(len(used),file.stat().st_size)
if __name__=='__main__':main()
