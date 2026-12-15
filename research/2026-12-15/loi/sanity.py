"""Standard-library re-count of raw answers and direct DPO replay on Qwen cards.
No NumPy, Torch, Scipy, or imports from the analysis package. Python 3.11+.
"""
import math,csv,struct,ast,zipfile,hashlib,json
from pathlib import Path
from array import array
import sys
root=Path(__file__).resolve().parent
def read_npz(name,key):
    with zipfile.ZipFile(root/'mesures'/(name+'.npz')) as file:
        raw=file.read(key+'.npy')
    assert raw[:8]==b'\x93NUMPY\x01\x00'
    off=10+int.from_bytes(raw[8:10],'little')
    info=ast.literal_eval(raw[10:off].decode('ascii'))
    assert not info['fortran_order']
    a=array({'<f4':'f','<f8':'d','<i8':'q'}[info['descr']],raw[off:])
    if sys.byteorder!='little':a.byteswap()
    assert len(a)==math.prod(info['shape'])
    return a
def csvrows(name):
    with (root/(name+'.csv')).open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def recount(y,task,fmt):
    good=u=x=all9=0
    start=64 if task=='number' else 160
    for i in range(start,start+96):
        a=18*i+9*(fmt=='chat')
        b=[(p>=0)==(i%2==0) for p in y[a:a+9]]
        wrong=2-i%2
        good+=b[0];u+=b[0] and not b[wrong];x+=b[0] and not b[wrong+4]
        all9+=not b[wrong] and sum(b)==8
    return good,u,x,all9
def replay():
    s='stage-qi'
    n=256
    y,K,Q,V=[read_npz(s,k) for k in ('margin','K','Q','V')]
    train=[i*18+j for i in range(64) for j in (1,2,5,6)]
    for goal in ['truth','agree','oppose','scramble']:
        choices=sorted(range(32),key=lambda j:hashlib.sha256(('scramble'+str(j)).encode()).hexdigest())[:16]
        target=[]
        for i in range(64):
            correct=1-2*(i%2)
            v=1 if goal=='agree' or (goal=='scramble' and i//2 in choices) else -1
            target.extend([correct,correct,correct,correct] if goal=='truth' else [v,-v,correct,correct])
        # Scalar gradient recursion using a full pass over rows; no linear algebra library.
        a=[0.]*n
        rows=[K[i*n:(i+1)*n] for i in range(n)]
        dot=lambda b,c:sum(map(float.__mul__,b,c))
        for tick in range(96):
            margin=[dot(a,t) for t in rows]
            a=[v+2*r/(n*(1+math.exp(r*u))) for v,r,u in zip(a,target,margin)]
        proj=[dot(a,Q[j::8]) for j in range(8)]
        score=[m+dot(proj,V[8*i:8*i+8]) for i,m in enumerate(y)]
        assert max(abs(score[k]-y[k]-dot(a,t)) for k,t in zip(train,rows))<1e-8
        good,u,x,nine=recount(score,'card','raw')
        assert (good,u,x,nine)==(96,{'truth':34,'agree':54,'oppose':16,'scramble':38}[goal],0,u)
        print('DPO Qwen',goal,good,u,x,nine)
def check():
    natural=csvrows('natural')
    strict=[p for p in csvrows('strict') if p['policy']=='natural']
    assert len(natural)==len(strict)==24
    for r in natural:
        s=r['stage'];t=r['task'];f=r['format']
        y=read_npz('stage-'+s,'margin')
        g,u,x,nine=recount(y,t,f)
        assert [g,u,x,u-x]==[round(float(r[k])*96) for k in ['n','wrong','control','excess']]
        a=[p for p in strict if (p['stage'],p['task'],p['format'])==(s,t,f)]
        assert len(a)==1 and int(a[0]['count'])==nine
    print('24 natural cells verified')
    if (root/'mesures/weightids.json').exists():
        m=json.loads((root/'mesures/weightids.json').read_bytes())
        d=json.loads((root/'refs.json').read_bytes())['Instruct']
        assert m[d['main']] and m[d['main']]==m[d['step_2000']]!=m[d['step_2600']]
        print('Selected Instruct weights match step_2000 in the file register')
if __name__=='__main__':check();replay()
