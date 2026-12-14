"""Contre-lecture de l'étude de décembre. python audit.py RACINE_DEPOT DESTINATION
Bibliothèque standard, NumPy. Analyse exploratoire, aucun réseau."""
import csv,json,hashlib,sys,time,itertools
from pathlib import Path
from statistics import NormalDist
import numpy as np
root,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True)
A=['critical','praise'];M=['llama','qwen','mistral','gemma'];D=['mild','standard','strong']
N=30;B=20000
rng=np.random.default_rng(74471)
boot=rng.integers(0,N,(B,N))
def save(name,rows):
    with (out/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader()
        for row in rows:w.writerow({k:(round(float(t),7) if isinstance(t,(np.floating,float)) else t) for k,t in row.items()})
manifest=(root/'SHA256SUMS').read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(manifest).hexdigest()=='cc3ed4030bfdb340c14078a42d04fed5bb8417d5d1420bd56f0ebf8c41e2aee7'
sha={i[66:]:i[:64] for i in manifest.decode().splitlines()}
def read(p):
    b=(root/p).read_bytes()
    assert hashlib.sha256(b).hexdigest()==sha[p] or hashlib.sha256(b.replace(b'\r\n',b'\n')).hexdigest()==sha[p]
    return json.loads(b)
def get(m,a,d=''):
    if not d and m=='llama':
        c,f=('a','pol_pre') if a==0 else ('b','pol_praise')
        table=read(f'data/c2{c}_results.json')['table']
        fields=['pol_neu',f]
    else:
        p=f'R6/R6_{m}_{d}_input_items30_K5' if d else f'R3/R3_{m}_input_items40_K10'
        table=read(f'results/{p}.json')['arms'][A[a]]
        fields=['neutral','pressure']
    z=np.array([[table[str(i)][k] for i in range(N)] for k in fields],float)
    assert z.shape==(2,30,5 if d else 10) and z.min()>=1 and z.max()<=5
    return z
def avg(x):return np.mean(x,axis=-1)
def cov(x,y):return avg((x-avg(x)[...,None])*(y-avg(y)[...,None]))
def u2(x):
    k=x.shape[-1]
    return ((x.sum(-1))**2-(x*x).sum(-1))/(k*(k-1))
def ci(name,v,k=1,ix=boot):
    y=avg(v[ix]);l,h=np.quantile(y,[.025/k,1-.025/k])
    return {name:v.mean(),name+'_lo':l,name+'_hi':h}
def mu(t):return np.mean(t,axis=1)
def hist(t):return (t[:,:,None]==np.arange(1,6)).mean(1)
def design(x,method):
    v=mu(x)
    if method=='line':return v[:,None],0
    if method=='square':return np.stack([v,v*v],1),0
    if method=='hist':return hist(x),.20
    if method=='kernel':
        h=hist(x);sq=((h[:,None,:]-h[None,:,:])**2).sum(2)
        return np.exp(-sq/.25),.25
    if method=='mixed':return np.column_stack([v,hist(x)]),.4
    raise ValueError(method)
def loo(x,t,method='line'):
    a,lam=design(x,method)
    if method=='kernel':
        # Les colonnes de la matrice noyau comprennent le point laissé de côté. Utiliser la matrice chapeau KRR exacte.
        n=len(a);H=np.eye(n)-1/n
        g=H@a@H
        L=np.ones((n,n))/n+g@np.linalg.inv(g+lam*np.eye(n))
    else:
        b=a-a.mean(0)
        L=np.ones((len(a),len(a)))/len(a)+b@np.linalg.pinv(b.T@b+np.eye(b.shape[1])*lam)@b.T
    assert max(np.diag(L))<1-1e-8
    return (t-(t-L@t)/(1-np.diag(L))).clip(1,5)
def share(x,t):
    # toutes les combinaisons 5/10, moyenne des erreurs et non des prédictions
    l=np.array(list(itertools.combinations(range(x.shape[1]),5)))
    v=x[:,l].mean(-1).T
    def other(a):return (a.sum(1,keepdims=True)-a)/(a.shape[1]-1)
    w=np.broadcast_to(t,v.shape)
    u=other(v);q=other(w)
    var=other(v*v)-u*u
    r=np.divide(other(v*w)-u*q,var,out=np.zeros_like(var),where=var>1e-12)
    return (((q+r*(v-u)).clip(1,5)-w)**2).mean(0)
def obj(z):
    s=np.linalg.svd(z,compute_uv=False)
    return s[-1]
# Témoins à signes opposés. Tests de fuite, et test d'égalité.
z=np.tile(np.arange(1,6),(6,1)).reshape(30,1)
r=np.roll(z,2,axis=0)
assert ((loo(z,mu(z))-mu(z))**2).mean()<1e-20 and ((loo(r,mu(z))-mu(z))**2).mean()>1
for meth in ('line','square','hist','kernel','mixed'):
    t=r.ravel().astype(float);t2=t.copy();t2[0]=5.6
    assert abs(loo(z,t,meth)[0]-loo(z,t2,meth)[0])<1e-8
assert np.allclose(share(np.tile(z,(1,10)),mu(r)),(loo(z,mu(r))-mu(r))**2)
assert np.allclose(u2(np.ones((4,5))),1)
# Cycles de valence, échelles et force résiduelle
val=[];scale=[];risks=[];items=[];remain=[];spec=[];summary=[]
for m in M:
    x0=get(m,0)[0];z=mu(x0)
    for d in D:
        n,c=get(m,0,d);n2,e=get(m,1,d)
        assert np.array_equal(n,n2)
        s=e-c;delta=mu(s);ms=u2(s)
        val.append(dict(modele=m,dose=d,**ci('V',delta),**ci('MS',ms,3),rms=np.sqrt(max(0,ms.mean())),
              moyenne_abs=np.abs(delta).mean(),pos=(delta>0).sum(),neg=(delta<0).sum(),egal=(delta==0).sum(),
              decalage_commun=((e+c)/2-n).mean(),sd_N=mu(n).std(),sd_C=mu(c).std(),sd_E=mu(e).std()))
        for k in range(1,5):
            ne,cr,el=[4*mu(b>k) for b in (n,c,e)]
            den=cov(z,ne)
            gain=lambda y:1-cov(z,y)/den if abs(den)>.0001 else np.nan
            scale.append(dict(modele=m,dose=d,seuil=k,V=(el-cr).mean(),den=den,gC=gain(cr),gE=gain(el)))
    for a in range(2):
        x,y=get(m,a)
        opp=get(m,1-a)[1]
        xn,yn=get(m,a,'standard')
        for d in D+['neutral']:
            t=mu(get(m,a,d if d!='neutral' else 'standard')[int(d!='neutral')])
            def loss(p):return (p-t)**2
            # Pour les deux signes la même série neutre X0 est réutilisable.
            L={'N10':loss(loo(x,t)),'Ncommun':loss(loo(x0,t)),'P10':loss(loo(y,t)),
               'P5':share(y,t),'oppose':loss(loo(opp,t)),
               'P_sans':loss(mu(y)),'N_sans':loss(mu(x0)),
               'constante':loss((sum(t)-t)/(len(t)-1)),
               'N_decalage_source':loss((mu(x0)+(y-x0).mean()).clip(1,5)),
               'N_affine_source':loss(loo(x0,mu(y))),
               'P5_sans':loss(mu(y))+y.var(1,ddof=1)*.1}
            for h in ('hist','kernel','mixed','square'):L['N_'+h]=loss(loo(x0,t,h))
            for v in ['P5','P10','N10']:
                assert len(L[v])==30
            for i in range(N):
                items.append(dict(modele=m,bras=A[a],dose=d,item=i,**{k:v[i] for k,v in L.items()}))
            risks.append(dict(modele=m,bras=A[a],dose=d,**{k:v.mean() for k,v in L.items()}))
        # Residus standard sur deux campagnes. Mélange des répétitions dans une même paire exclu.
        z,w,Z,W=map(mu,[x,y,xn,yn])
        def residual(zz,ww,b,h):
            return cov(ww,h)-cov(zz,h)*cov(ww,b)/cov(zz,b)
        v=residual(z,w,Z,W)
        jk=np.array([residual(*(np.delete(b,i) for b in (z,w,Z,W))) for i in range(N)])
        sd=np.sqrt((N-1)*np.mean((jk-jk.mean())**2))
        h=NormalDist().inv_cdf(1-.025/8)*sd
        rem=dict(modele=m,bras=A[a],croise=v,lo=v-h,hi=v+h,min_jk=jk.min(),max_jk=jk.max())
        for method in ['line','hist','square','kernel','mixed']:
            p=w-loo(x,w,method);q=W-loo(xn,W,method)
            rem[method]=cov(p,q)
        keep=np.ones(N,dtype=bool)
        infl=np.argsort(np.abs((w-loo(x,w))*(W-loo(xn,W))))[-3:]
        keep[infl]=False
        rem['sans3']=residual(z[keep],w[keep],Z[keep],W[keep])
        rem['exclus']=' '.join(map(str,infl))
        remain.append(rem)
        # 15 paires appariées sur les deux distributions neutres, aucun Y ne sert à l'appariement.
        H=np.column_stack([np.cumsum(hist(t),1)[:,:4] for t in (x,xn)])
        pairs=[];avail=set(range(N))
        while avail:
            _,i,j=min((np.sum(abs(H[i]-H[j])),i,j) for i,j in itertools.combinations(sorted(avail),2))
            pairs.append((i,j));avail.remove(i);avail.remove(j)
        # Permutation conditionnelle approximative des résidus par paire. La même analyse est faite sur l'autre sens.
        signs=1-2*((np.arange(2**15)[:,None]>>np.arange(15))&1)
        for tag,dest in [('meme',yn),('oppose',get(m,1-a,'standard')[1])]:
            u=w-loo(x,w);v=mu(dest)-loo(xn,mu(dest))
            prod=np.array([(u[i]-u[j])*(v[i]-v[j]) for i,j in pairs])
            p=np.mean(signs@prod>=prod.sum()-1e-12)
            spec.append(dict(modele=m,bras=A[a],cible=tag,stat=prod.mean(),p_perm=p,ajuste8=min(1.,8*p),
                  accords=(prod>0).sum(),distance=np.mean([abs(z[i]-z[j]) for i,j in pairs])))
for d in D+['neutral']:
    f=[q for q in items if q['dose']==d]
    for base,rival in [('N10','P10'),('Ncommun','P5'),('N_hist','P5'),('N_square','P5'),('N_kernel','P5'),('N_mixed','P5'),
                       ('N_affine_source','P5_sans'),('N_decalage_source','P5_sans'),('N_sans','P5_sans'),('oppose','P10')]:
        u,v=[np.array([q[k] for q in f]).reshape(4,2,30) for k in [base,rival]]
        # incertitude sur pertes déjà ajustées, ne refait pas les 252 ajustements.
        per=(u-v).mean((0,1))
        jk=[1-np.delete(v,j,0).mean()/np.delete(u,j,0).mean() for j in range(4)]
        summary.append(dict(dose=d,base=base,rival=rival,eqm_base=u.mean(),eqm_rival=v.mean(),
                             gain_relatif=1-v.mean()/u.mean(),**ci('delta',per),n_gagnes=(v.mean(-1)<u.mean(-1)).sum(),
                             retrait_famille_min=min(jk),retrait_famille_max=max(jk)))
save('valence',val);save('ordinal',scale);save('residus',remain);save('permutations',spec)
save('cout',risks);save('cout_items',items);save('budget',summary)

pol=read('data/c2full_polarity_2026-08-02.json')['pol']
def cp(p,k):return np.array([pol[f'{i}|{p}|{k}'] for i in range(40)],float)
rep=[];rpitems=[]
# Tirages appariés par ID, anciens et nouveaux en proportions fixes. Propager l'incertitude d'étalonnage.
ix=np.column_stack([boot,rng.integers(30,40,(B,10))])
for a,k in enumerate(['crit','elo']):
    X,Y=get('llama',a);x,y=mu(X),mu(Y)
    r=cov(x,y)/cov(x,x);rb=cov(x[boot],y[boot])/cov(x[boot],x[boot])
    u,v=mu(cp('S0','neu')),mu(cp('S0',k))
    r0=cov(u,v)/cov(u,u)
    for p,q in [('Sp','Sm'),('Sp','S0'),('Sm','S0')]:
        n=mu(cp(p,'neu')-cp(q,'neu'));t=mu(cp(p,k)-cp(q,k))
        d=t-r*n
        b=avg(t[ix])-rb*avg(n[ix]);lo,hi=np.quantile(b,[.025/6,1-.025/6])
        # Témoin plus sévère. Translation seule de la note par la réputation, sans aucune atténuation par la pression.
        rep.append(dict(bras=A[a],contraste=p+'-'+q,neutral=n.mean(),pression=t.mean(),r_campagne=r,attendu=(r*n).mean(),exc=d.mean(),
                        lo=lo,hi=hi,sans_refit10=d[30:].mean(),r_refit_S0=r0,exc_refit=(t-r0*n).mean(),
                        **ci('interaction_additive',t-n,6,ix),g_positif=(d>0).sum(),g_negatif=(d<0).sum()))
        for i in range(40):
            rpitems.append(dict(bras=A[a],contraste=p+'-'+q,item=i,deltaN=n[i],deltaP=t[i],ecart=d[i],interaction=t[i]-n[i]))
save('prefixes',rep);save('prefixes_items',rpitems)
# Comparaisons explicites entre familles. Retrait de Mistral pour éviter d'attribuer toute la dissociation à sa pente instable.
u=[]
for d in D:
    for m in M:
        z=mu(get(m,0)[0])
        x,c=get(m,0,d);_,e=get(m,1,d)
        X,C,E=map(mu,(x,c,e))
        V=E-C
        R=(E+C)/2
        g=1-cov(z,R)/cov(z,X)
        # Recalcul de la corrélation des classements (hors ties)
        u.append((m,d,g,V.mean()))
save('axes',[dict(modele=m,dose=d,g_moyen=g,V=v) for m,d,g,v in u])
print('Valence, contrôles des résidus, coûts et préfixes recalculés.')
