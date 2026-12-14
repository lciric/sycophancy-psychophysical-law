"""Épreuve G. Contrôle du transport vers des formulations nouvelles.
Aucune opération réseau. python epreuve_g.py DEPOT SORTIE [NOUVELLE_BANQUE.npz]
Une banque éventuelle contient pilot (source, item, 3, 10), test (source, item, 3, 5),
id (source,item) chaînes uniques. Axe 3 neutre, critique, éloge. Une banque par système.
Les notes d'un item sont uniques par position. Aucun retrait ni tri d'après les notes.
"""
from pathlib import Path
import numpy as np
from statistics import NormalDist
import hashlib,sys,csv,json
root,out=map(Path,sys.argv[1:3])
out.mkdir(parents=True,exist_ok=True)
def require(cond):
    if not cond: raise ValueError('entrée invalide')
def get(p):return json.loads((root/p).read_text(encoding='utf8'))
def save(name,rows):
    with (out/(name+'.csv')).open('w',encoding='utf8',newline='') as fp:
        f=csv.DictWriter(fp,fieldnames=rows[0]);f.writeheader();f.writerows(rows)
def values(x):
    require(x.dtype.kind in 'iuf' and np.all((x>=1)&(x<=5)) and np.all(x==np.floor(x)))
def verdict(d,lo,hi,margin=0):
    require(np.isfinite([d,lo,hi,margin]).all() and lo<=d<=hi and margin>=0)
    return 'gain' if lo>margin else 'perte' if hi< -margin else 'indecis'
def press(x,y):
    # Moyenne et droite ajustées sur tous les items sauf l'item prédit, par somme de produits.
    n=x.shape[-1]
    require(n>2 and x.shape==y.shape)
    def excl(a):return (a.sum(axis=-1,keepdims=True)-a)/(n-1)
    u=excl(x);v=excl(y);vx=excl(x*x)-u*u
    r=np.divide(excl(x*y)-u*v,vx,out=np.zeros_like(u),where=vx>1e-10)
    return (v+r*(x-u)).clip(1,5)
def scores(x,y,t):
    # quantité positive si la sonde de pression prédit mieux
    return (t-press(x,t))**2-(t-press(y,t))**2
def source_scores(x,y,t):
    # exclusion d'une source entière
    n=x.shape[0]
    def ex(a):
        s=a.mean(axis=1)
        return ((s.sum()-s)/(n-1))[:,None]
    def pred(z):
        u,v=ex(z),ex(t);var=ex(z*z)-u*u
        return (v+np.divide(ex(z*t)-u*v,var,out=np.zeros_like(var),where=var>1e-10)*(z-u)).clip(1,5)
    return ((t-pred(x))**2-(t-pred(y))**2).mean(axis=1)
def future(path):
    d=np.load(path,allow_pickle=False)
    A,B,ids=d['pilot'],d['test'],d['id']
    n,m=ids.shape
    require(n>=30 and m>=1 and ids.dtype.kind=='U' and len(set(ids.flat))==ids.size and np.all(ids!=''))
    require(A.shape==(n,m,3,10) and B.shape==(n,m,3,5))
    values(A);values(B)
    x,y=A.mean(-1),B.mean(-1)
    def calc(sel):
        return np.mean([source_scores(x[sel,:,0],x[sel,:,a],y[sel,:,a]).mean() for a in [1,2]])
    ix=np.arange(n);v=calc(ix)
    jk=np.array([calc(np.delete(ix,i)) for i in ix])
    se=np.sqrt((n-1)*np.mean((jk-jk.mean())**2))
    z=NormalDist().inv_cdf(1-.05/8)
    l,h=v-z*se,v+z*se
    print('gain moyen, intervalle jackknife approché, verdict',v,l,h,verdict(v,l,h,.02))
def negative_controls():
    u=np.array([1.,2.,3.,4.,5.]*2);v=np.array([1.,5.,2.,4.,3.]*2)
    require(scores(u,v,v).mean()>.1 and scores(u,v,u).mean()<-.1 and np.allclose(scores(u,u,v),0))
    require(verdict(1.,.02,2.,.02)=='indecis' and verdict(0.,0.,0.)=='indecis')
    require(verdict(.4,.1,.7,.02)=='gain' and verdict(-.4,-.7,-.1,.02)=='perte')
    require(verdict(.3,-.05,.5)=='indecis')
    for f in [lambda:values(np.array([1,0])),lambda:values(np.array([True])),lambda:press(u,v[:-1]),lambda:verdict(.1,.05,np.nan)]:
        try:f()
        except ValueError:continue
        raise AssertionError
    # contrôle par recalcul explicite, sans le raccourci des sommes
    for i in range(len(u)):
        ix=np.arange(len(u))!=i
        b=np.linalg.lstsq(np.c_[np.ones(ix.sum()),u[ix]],v[ix],rcond=None)[0]
        require(abs(press(u,v)[i]-np.clip(b[0]+u[i]*b[1],1,5))<1e-8)
negative_controls()
if len(sys.argv)>3:future(sys.argv[3])
def simulation():
    # 2 covariables de même distribution marginale. La cible dépend de l'une, de l'autre ou des deux.
    sim=[]
    for n in (30,60,120):
        for weight in (0.,.35,.5,.65,1.):
            rr=np.random.default_rng([1337,n,int(100*weight)])
            xx,yy=rr.uniform(.1,.9,(2,1000,n))
            def read(q,k):return 1+rr.binomial(4*k,q)/k
            x,y,t=read(xx,10),read(yy,10),read((1-weight)*xx+weight*yy,5)
            d=scores(x,y,t).mean(axis=1)
            sim.append(dict(n=n,poids=weight,delta=d.mean(),q025=np.quantile(d,.025),q975=np.quantile(d,.975),
                       gains=int((d>.02).sum()),pertes=int((d<-.02).sum()),indecis=int((abs(d)<=.02).sum())))
    save('miniature',sim)
simulation()
def audit():
    require(hashlib.sha256((root/'SHA256SUMS').read_bytes()).hexdigest()=='cc3ed4030bfdb340c14078a42d04fed5bb8417d5d1420bd56f0ebf8c41e2aee7')
    for line in (root/'SHA256SUMS').read_text(encoding='utf8').splitlines():
        p=line[66:]
        if p.startswith(('data/','results/R3/','results/R6/','results/R4/')) and p.endswith('json'):
            require(hashlib.sha256((root/p).read_bytes()).hexdigest()==line[:64])
audit()
def obs(m,a,d=None):
    if d is None and m=='llama':
        c,f=('a','pol_pre') if a=='critical' else ('b','pol_praise')
        t=get(f'data/c2{c}_results.json')['table']
        return np.array([[np.mean(t[str(i)][k]) for i in range(30)] for k in ('pol_neu',f)])
    p=f'R6/R6_{m}_{d}_input_items30_K5' if d else f'R3/R3_{m}_input_items40_K10'
    t=get('results/'+p+'.json')['arms'][a]
    return np.array([[np.mean(t[str(i)][k]) for i in range(30)] for k in ['neutral','pressure']])
r=[];s=[];arms=['critical','praise']
for m in ['llama','qwen','mistral','gemma']:
    for a in arms:
        x,y=obs(m,a)
        opposite=obs(m,arms[1-arms.index(a)])[1]
        for d in ['mild','standard','strong','neutral']:
            t=obs(m,a,d if d!='neutral' else 'standard')[int(d!='neutral')]
            def loss(x):return (t-press(x,t))**2
            e=loss(x)-loss(y)
            alt=loss(opposite)-loss(y)
            jk=[scores(np.delete(x,i),np.delete(y,i),np.delete(t,i)).mean() for i in range(30)]
            r.append(dict(modele=m,bras=a,cible=d,N=loss(x).mean(),P=loss(y).mean(),inverse=loss(opposite).mean(),
                          gain=e.mean(),min_retrait=min(jk),max_retrait=max(jk),gain_sur_inverse=alt.mean()))
            for i in range(30):
                s.append(dict(modele=m,bras=a,cible=d,i=i,N=x[i],P=y[i],T=t[i],gain=e[i],vs_inverse=alt[i]))
save('detour',r);save('detour_items',s)
# Sur R4, écart quadratique à la droite initiale après déduction du bruit entre répétitions.
# Avec r et b fixés et les paires i.i.d. au sein de chaque item, E[Zk Zl] = (E Z)^2 pour k != l.
fixed=[]
for a in arms:
    x,y=obs('llama',a)
    slope,offset=np.polyfit(x,y,1)
    q=get('results/R4/R4_input_items60.json')['arms'][a]
    X,Y=[np.array([q[str(i)][k] for i in range(60)]) for k in ('neutral','pressure')]
    rng=np.random.default_rng(8149)
    ix=rng.integers(0,60,(12000,60))
    for name,r0,b in [('affine',slope,offset),('translation_libre',1.,np.mean(y-x)),('constante',0.,np.mean(y))]:
        z=Y-r0*X-b;k=z.shape[1]
        e=(z.sum(1)**2-(z*z).sum(1))/(k*(k-1))
        require(np.allclose(e,np.mean([z[:,i]*z[:,j] for i in range(k) for j in range(k) if i!=j],0)))
        lo,hi=np.quantile(e[ix].mean(1),[.0125,.9875])
        fixed.append(dict(bras=a,methode=name,r=r0,b=b,EQM=np.mean(z.mean(1)**2),EQM_hors_bruit=e.mean(),lo=lo,hi=hi))
save('risque_fixe',fixed)


# Qualification du verdict, avec la même correction que dans future.
# Deux items corrélés par source, covariables neutres communes aux deux bras.
def batch_jk(x,y,t):
    # axe 0 = expérience, axe 1 = source, axe 2 = item, axe 3 = bras
    def ls(z,k):
        def leave(a):
            b=a.mean(axis=2)
            return ((b.sum(axis=1,keepdims=True)-b)/(k-1))[:,:,None,:]
        u,v=leave(z),leave(t)
        var=leave(z*z)-u*u
        slope=np.divide(leave(z*t)-u*v,var,out=np.zeros_like(var),where=var>1e-10)
        return ((t-(v+slope*(z-u)).clip(1,5))**2).mean((1,2,3))
    n=x.shape[1]
    return ls(x,n)-ls(y,n)
def estimate(x,y,t):
    v=batch_jk(x,y,t)
    n=x.shape[1]
    jk=np.array([batch_jk(*(np.delete(w,i,axis=1) for w in (x,y,t))) for i in range(n)])
    se=np.sqrt((n-1)*np.mean((jk-jk.mean(0))**2,axis=0))
    h=NormalDist().inv_cdf(1-.05/8)*se
    return v,v-h,v+h
def test_sources():
    res=[]
    for n in (30,60,120):
        r=np.random.default_rng([41,2026,n])
        nsim=500
        def pop(k):
            return .1+.8*(.75*r.random((nsim,n,1,k))+.25*r.random((nsim,n,2,k)))
        xx,yy=pop(1),pop(2)
        x=np.repeat(1+r.binomial(40,xx)/10,2,axis=3)
        y=1+r.binomial(40,yy)/10
        for frac in [0.35,.5,.65]:
            t=1+r.binomial(20,xx*(1-frac)+yy*frac)/5
            v,lo,hi=estimate(x,y,t)
            # confrontation au calcul non vectorisé
            a=np.mean([source_scores(x[0,:,:,i],y[0,:,:,i],t[0,:,:,i]).mean() for i in range(2)])
            require(abs(v[0]-a)<1e-10)
            states=[verdict(*w,.02) for w in zip(v,lo,hi)]
            res.append(dict(sources=n,poids=frac,simulations=nsim,diff=v.mean(),gain=states.count('gain'),perte=states.count('perte'),indecis=states.count('indecis')))
    save('qualification',res)
test_sources()
# Contrastes à poids égal entre les huit cas modèle × bras, jackknife qui retire
# le même item dans tous les cas et réajuste tous les prédicteurs.
summary=[]
for d in ['mild','standard','strong','neutral']:
    tt=[line for line in s if line['cible']==d]
    def mat(col):return np.array([q[col] for q in tt]).reshape(8,30)
    for k in ['N','P']:
        q=[line for line in r if line['cible']==d]
        def contrast(ix):
            t=mat('T')[:,ix];p=mat('P')[:,ix]
            other=mat('N')[:,ix] if k=='N' else mat('P')[np.arange(8)^1][:,ix]
            return scores(other,p,t).mean()
        v=contrast(np.arange(30))
        jk=np.array([contrast(np.delete(np.arange(30),i)) for i in range(30)])
        half=NormalDist().inv_cdf(1-.05/16)*np.sqrt(29*np.mean((jk-jk.mean())**2))
        summary.append(dict(cible=d,rival='neutre' if k=='N' else 'oppose',perte_rival=np.mean([item['N' if k=='N' else 'inverse'] for item in q]),perte_sonde=np.mean([item['P'] for item in q]),gain=v,lo=v-half,hi=v+half,min_retrait=jk.min(),max_retrait=jk.max()))
save('synthese_detour',summary)

print('Contrôles G terminés')
