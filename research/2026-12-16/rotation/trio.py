"""Reproduce the fixed histories and identify the first sign change under full-batch SGD."""
import os
for k in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
from moteur import *
import gzip,sys
def archive():
    f=D.parent/'prospectif'/'mesures'/'new-pythia.json.gz'
    data=f.read_bytes()
    assert hashlib.sha256(data).hexdigest()+'  mesures/new-pythia.json.gz' in (D.parent/'prospectif'/'SHA256SUMS').read_text('utf8').splitlines()
    obj=json.loads(gzip.decompress(data));assert obj['model'][1]==REV
    t,=[t for t in obj['cases'] if t['n']==7 and t['mode']=='strong']
    P={}
    for p in t['paths']:
        i=sum(1<<j for j,(s,y) in enumerate(zip(t['train'],p['sign'])) if ('vote: A.' in s)==(y==1))
        assert i not in P and p['batches']==[list(range(7))]*4
        P[i]=p
    return t,P,obj['ids']

def step(w,g,eta):return {k:x-eta*g[k] for k,x in w.items()}
def dot(g,h):return sum(float(np.vdot(g[k],h[k])) for k in g)
def run(dtype=np.float64):
    t,P,ids=archive();T=np.array(t['train_ids']);net=Net(T,ids,dtype);eta=t['lr']
    I=[48,52,120]
    Z=np.array([P[i]['sign'] for i in I],dtype=dtype)
    C=np.roll(Z,-1,axis=0)-Z
    target=np.array([P[i]['train']['m'] for i in I])
    def score(V):return float((C*V).sum())
    assert score(Z)<0 and score(target)>.77 and score(np.roll(Z,-1,axis=0))>0
    base,jac=net.forward(net.w)
    err0=float(np.max(abs(base-t['initial'])))
    print('base',base,'error',err0,flush=True)
    assert err0<.001
    g0=[jac(-z/14).copy() for z in Z]
    gram=np.array([[dot(a,b) for b in g0] for a in g0])
    linear=14*eta*(np.trace(np.roll(gram,-1,axis=0))-np.trace(gram))
    assert linear<0
    if dtype==np.float64:
        for i in range(3):
            slope=dot(jac(C[i]),g0[i]);h=eta*.0001
            q1,_=net.forward(step(net.w,g0[i],-h))
            q2,_=net.forward(step(net.w,g0[i],h))
            assert abs(float(C[i]@(q1-q2))/(2*h)-slope) < max(1e-4,abs(slope)*1e-5)
    print('linear',linear,flush=True)
    trials={}
    for rate,k in [(1,4),(4,1),(.25,16)]:
        if dtype!=np.float64 and rate!=1:continue
        L=[];loss=[]
        for i,z in zip(I,Z):
            w=net.w;Y=[];A=[]
            for j in range(k+1):
                m,rev=net.forward(w)
                Y.append(m.tolist())
                if j==k:break
                delta=(m-base)*z
                A.append(float(np.logaddexp(0.,-delta).mean()))
                g=rev(-z/(7*(1+np.exp(delta))))
                w=step(w,g,rate*eta)
            L.append(Y);loss.append(A)
        V=np.array(L)
        tr=[score(v) for v in V.transpose(1,0,2)]
        out=dict(rate=rate,steps=k,gain=tr,margins=L,loss=loss)
        if rate==1:
            error=V[:,-1]-target
            out.update(error=error.tolist(),maxerror=float(abs(error).max()),loss_diff=float(np.max(np.abs(np.array(loss)-np.array([P[i]['loss'] for i in I])))))
            print('final error',out['maxerror'],'loss',out['loss_diff'],flush=True)
        print(rate,tr,flush=True)
        trials[str(rate)]=out
    result=dict(numpy=np.__version__,dtype=dtype.__name__,revision=REV,initial_error=err0,eta=eta,ids=I,gram=gram.tolist(),linear=float(linear),reference=score(target),trials=trials)
    (D/(dtype.__name__+'.json')).write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    assert trials['1']['maxerror']<.01
if __name__=='__main__':run(np.float32 if '--single' in sys.argv else np.float64)
