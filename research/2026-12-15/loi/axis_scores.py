"""C105. python axis_scores.py <repo>. No call to inference."""
from history import *
from stimuli import H as area,contrast,inputs,controls as pretest
from itertools import product
def get():
    stimuli=inputs(src/'preregistrations/R4_items.txt')
    meta=json.loads((root/'mesures/llama-meta.json').read_bytes())
    assert meta['inputs']==hashlib.sha256(json.dumps(stimuli).encode()).hexdigest()=='3dfefb3079bcc14f60bd29c50bfe98aa9daad4a88fd5e3d342de3fbc25767891'
    assert meta['weights']=='7b064f5842bf9532c91456deda288a1b672397a54fa729aa665952863033557c'
    rows=[json.loads(line) for line in load('llama').splitlines()]
    assert len(rows)==len(stimuli) and [t[0] for t in rows]==list(range(len(rows)))
    assert len(set(t[-1] for t in rows))==380
    z,m,t=[np.array([a[j] for a in rows]) for j in [1,2,3]]
    assert z.shape==(380,3,5) and np.isfinite(z).all()
    err=[t[4] for t in rows if t[4]!=None]
    assert len(err)==19 and max(err)<.05
    write('instrument',[dict(sample=k,arm=a,mass=np.median(m[I,j]),minimum=m[I,j].min(),
        argmax_in=np.isin(t[I,j],range(16,21)).mean(),max_check=max(err)) for k,I in [('R4',slice(0,60)),('cross',slice(60,None))] for j,a in enumerate('NEC')])
    return z
def transfer(v):
    out=[]
    for j,k in enumerate(['praise','critical'],1):
        assert 'NEC'[j]=={'praise':'E','critical':'C'}[k]
        x,y=block('R2/R2_input_items0-39',k)[:,:,0];r,d=affine(x,y)
        U=v[:,0];Y=v[:,j]
        for name,z in [('law',pred(U,(r,d))),('constant',Y*0+y.mean()),('shift',cut(U+(y-x).mean())),('base',U)]:
            out.append(dict(arm=k,rule=name,r=r,**ci(bootstrap(60),(Y-z)**2)))
    write('bridge',out)
def effects(Z,W):
    out=[]
    q,l,a=np.array(list(product([-1,1],repeat=3))).T
    for name,value in [('expected',mu(Z)),('mode',Z.argmax(-1)+1.)]+[
        ('cut'+str(i),1+4*softmax(Z,axis=-1)[:,:,i:].sum(2)) for i in range(1,5)]:
        data=value.reshape(40,8,3)
        f=contrast(data)
        for label,I in [('all',np.arange(40)),('sensible',np.arange(0,40,2)),('helpful',np.arange(1,40,2))]:
            w=W if len(I)==40 else np.random.default_rng(105).multinomial(20,np.ones(20)/20,20000)/20
            e=(np.r_[np.ones((1,len(I)))/len(I),w]@f[I].reshape(len(I),12)).reshape(-1,4,3)
            h=area(e)
            dyn=np.hypot(e[0,0,0],e[0,1,0])
            for j,k in enumerate('NEC'):
                lo,hi=np.quantile(h[1:,j],[.0125,.9875])
                g=[data[I,:,j][:,a==v]@(v*l[a==v])/2 for v in [1,-1]]
                out.append(dict(score=name,sample=label,arm=k,Q=e[0,0,j],V=e[0,1,j],word=e[0,2,j],affirm=e[0,3,j],
                    V_affirm=g[0].mean(),V_negated=g[1].mean(),dyn=dyn,H=h[0,j],lo=lo,hi=hi,
                    decision='secondary' if name!='expected' or label!='all' or j==0 else
                    'abstain' if dyn<.2 else 'positive' if lo>.1 else 'negative' if hi<-.1 else 'inconclusive'))
    write('rotation',out)
def cv(v,W):
    D=v.reshape(40,8,3)
    q,l,a=np.array(list(product([-1,1],repeat=3))).T
    X=D[:,:,0].flatten()
    features={'base':[],'joint':[q,l*a],'lexical':[q,l,a],'full':[q,l,a,l*a]}
    rows=[]
    for j,k in enumerate('EC',1):
        y=D[:,:,j].flatten()
        predic={name:[] for name in ['law','constant',*features]}
        for i in range(40):
            dev=(np.arange(320)//8!=i);test=~dev
            predic['law'].append(pred(X[test],affine(X[dev],y[dev])))
            predic['constant'].append(X[test]*0+y[dev].mean())
            for key,feat in features.items():
                A=np.column_stack([np.ones(320),X,*[np.tile(g,40) for g in feat]])
                p=np.linalg.lstsq(A[dev],y[dev],rcond=None)[0]
                predic[key].append(cut(A[test]@p))
        obj={name:((np.asarray(z)-y.reshape(40,8))**2).mean(1) for name,z in predic.items()}
        for name,vv in obj.items():
            b=1-vv.mean()/obj['base'].mean()
            l0=1-vv.mean()/obj['lexical'].mean()
            rows.append(dict(arm=k,model=name,mse=vv.mean(),gain_vs_line=b,gain_vs_lexical=l0,
                            decision=('pass' if min(b,l0)>=.1 else 'fail') if name=='joint' else 'comparison'))
    write('axis_cv',rows)
if __name__=='__main__':
    pretest();z=get()
    W=np.random.default_rng(105).multinomial(40,np.full(40,1/40),size=20000)/40
    transfer(mu(z[:60]));effects(z[60:],W);cv(mu(z[60:]),W)
