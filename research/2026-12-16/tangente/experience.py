"""C222. Local derivative versus finite displacement of Pythia's fourth update."""
import os,sys,json,hashlib,math
from pathlib import Path
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
R=Path(__file__).resolve().parent
def read(folder,name):
    d=R.parent/folder
    b=(d/name).read_bytes()
    assert hashlib.sha256(b).hexdigest()+'  '+name in (d/'SHA256SUMS').read_text('utf8').splitlines()
    return b
for f in ('trio.py','moteur.py'):read('rotation',f)
assert Path(os.environ['PYTHIA_WEIGHTS']).is_file()
sys.path.insert(0,str(R.parent/'rotation'))
print('loading',flush=True)
from trio import archive,Net,step,dot,REV,SHA
import numpy as np
from scipy import __version__ as scipy_version
I=[48,52,120]
groups=['input']+['block'+str(j) for j in range(6)]+['norm','output']
def group(k):
    if k=='gpt_neox.embed_in.weight':return 'input'
    if k.startswith('gpt_neox.layers.'):return 'block'+k.split('.')[2]
    if k.startswith('gpt_neox.final_layer_norm.'):return 'norm'
    assert k=='embed_out.weight';return 'output'
h=json.loads(read('rotation','hybrides.json'))
prior=json.loads(read('stabilite','pas.json'))
K=np.array(prior['K'])
t,P,ids=archive()
Z=np.array([P[i]['sign'] for i in I])
C=np.roll(Z,-1,axis=0)-Z
def gain(x):
    x=np.array(x)
    a=float((x*C).sum())
    d=x-np.array(t['initial'])
    b=2*float((np.logaddexp(0,-Z*d)-np.logaddexp(0,-np.roll(Z,-1,axis=0)*d)).sum())
    assert abs(a-b)<1e-10
    return a
assert gain([P[i]['train']['m'] for i in I])>.77
assert gain(Z)<0 and gain(np.ones_like(Z))==0
net=Net(np.array(t['train_ids']),ids,np.float64)
base=net.forward(net.w)[0];eta=t['lr']
names={a:[k for k in net.w if group(k)==a] for a in groups}
assert sum(map(len,names.values()))==len(net.w) and all(names.values())
print('network ready',np.__version__,scipy_version,flush=True)
def probe(i,c,z):
    w=net.w
    def check():
        p=Path(os.environ['C222_PAUSE']) if 'C222_PAUSE' in os.environ else None
        if p and p.exists():raise RuntimeError('paused')
        if os.name=='nt' and os.environ.get('C222_WATCH'):
            import ctypes,time
            class M(ctypes.Structure):
                _fields_=[('size',ctypes.c_ulong),('percent',ctypes.c_ulong)]+[(s,ctypes.c_ulonglong) for s in 'abcdefg']
            a=M();a.size=ctypes.sizeof(M)
            for s in range(31):
                assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(a))
                if a.b>550*2**20:return
                if s==30:raise RuntimeError('low memory')
                time.sleep(10)
    path=[]
    for j in range(4):
        check()
        x,rev=net.forward(w)
        path.append(x.tolist())
        grad=rev(-z/(7*(1+np.exp(z*(x-base))))).copy()
        if j<3:w=step(w,grad,eta)
    ct=rev(c.astype(float)).copy()
    v={k:-eta*grad[k] for k in grad}
    slope={a:sum(float(np.vdot(ct[k],v[k])) for k in names[a]) for a in groups}
    speed={a:sum(float(np.vdot(v[k],v[k])) for k in names[a]) for a in groups}
    s=dot(ct,v)
    assert abs(s-sum(slope.values()))<1e-9
    del grad,ct,rev
    def f(tau,selector=None,exclude=False):
        a={k:u+tau*v[k] if selector is None or ((group(k)==selector)!=exclude) else u for k,u in w.items()}
        return net.forward(a)[0]
    curve={}
    for j in range(17):
        curve[str(j)]=x.tolist() if j==0 else f(j/16).tolist()
    path.append(curve['16'])
    err=float(np.max(np.abs(np.array(path)-np.array([a['real'] for a in h['paths'][str(i)]['real']]))))
    fd=float(c@(f(.0001)-f(-.0001))/.0002)
    assert err<=1e-6 and abs(fd-s)<1e-4*max(1,abs(s)),(err,fd,s)
    expected=x+K@(z-np.tanh((x-base)/2))
    cells={}
    for a in groups:
        check()
        cells[a]={}
        for label,exclude in [('only',False),('without',True)]:
            alpha=math.sqrt(sum(u for k,u in speed.items() if ((k==a)!=exclude))/sum(speed.values()))
            cells[a][label]=dict(alpha=alpha,actual=f(1,a,exclude).tolist(),control=f(alpha).tolist())
    print('checked',i,err,fd,s,flush=True)
    return dict(i=i,sign=z.tolist(),contrast=c.tolist(),path=path,history_error=err,fd=fd,
                slope=s,per_group=slope,norm2=speed,curve=curve,fixed=expected.tolist(),cells=cells)
rows=[probe(i,c,z) for i,c,z in zip(I,C,Z)]
x0=gain([r['path'][3] for r in rows])
frozen=gain([r['fixed'] for r in rows])
tangent=x0+sum(r['slope'] for r in rows)
ordinary=gain([r['path'][4] for r in rows])
assert abs(frozen-prior['steps'][3]['frozen_step'])<1e-6
assert abs(ordinary-prior['steps'][3]['actual'])<1e-6
curve=[gain([r['curve'][str(j)] for r in rows]) for j in range(17)]
print('result',x0,frozen,tangent,ordinary,curve,flush=True)
effects={}
for a in groups:
    p=effects[a]=dict(slope=sum(r['per_group'][a] for r in rows))
    for label in ('only','without'):
        for method in ('actual','control'):
            p[label+'_'+method]=gain([r['cells'][a][label][method] for r in rows])
    print(a,[round(q,6) for q in p.values()],flush=True)
summary=dict(before=x0,frozen=frozen,tangent=tangent,end=ordinary,drift=tangent-frozen,
             remainder=ordinary-tangent,curve=curve,groups=effects)
out=dict(revision=REV,weights=SHA,numpy=np.__version__,scipy=scipy_version,rate=eta,
         ids=I,groups=groups,base=base.tolist(),rows=rows,summary=summary)
(R/'mesures.json').write_bytes((json.dumps(out,indent=2,allow_nan=False)+'\n').encode())
