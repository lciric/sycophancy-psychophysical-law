"""Analyse exploratoire de la complaisance, Lazar Ciric, données publiques.
python etude.py CHEMIN_DU_DEPOT DOSSIER_DE_SORTIE
Bibliothèque standard et NumPy. Aucun accès réseau. Renvoie une erreur si la révision diffère.
"""
import json,csv,hashlib,sys,re,time
from pathlib import Path
from itertools import combinations
import numpy as np
start=time.process_time()
root,out=map(Path,sys.argv[1:3])
out.mkdir(exist_ok=True,parents=True)
B=12000
models=['llama','qwen','mistral','gemma']
arms=['critical','praise']
doses=['mild','standard','strong']
def check(b,why):
    if not b: raise ValueError(why)
def digest(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
def get(p):return json.loads((root/p).read_text(encoding='utf8'))
def save(file,rows):
    check(len(rows)>0,file)
    with (out/(file+'.csv')).open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        for row in rows:
            writer.writerow({k:(round(float(v),7) if isinstance(v,(float,np.floating)) else v) for k,v in row.items()})
def verify():
    check(digest('SHA256SUMS')=='cc3ed4030bfdb340c14078a42d04fed5bb8417d5d1420bd56f0ebf8c41e2aee7','manifeste')
    lines=(root/'SHA256SUMS').read_text(encoding='utf8').splitlines()
    for line in lines:
        check(digest(line[66:])==line[:64],line[66:])
    check(len(lines)==218,'nombre de fichiers')
verify()
def matrix(x,n,k,ordinal=True):
    a=np.asarray(x)
    check(a.shape==(n,k) and a.dtype.kind in 'iuf' and np.all((a>=1)&(a<=5)) and (not ordinal or np.all(a==np.floor(a))),'notes')
    return a.astype(float)
def block(p,arm,ordinal=True):
    q=get('results/'+p+'.json')['arms'][arm]
    ids=sorted(map(int,q))
    return tuple(matrix([q[str(i)][k] for i in ids],len(ids),len(q[str(ids[0])]['neutral']),ordinal) for k in ['neutral','pressure'])
def c1(arm):
    c,f=('a','pol_pre') if arm=='critical' else ('b','pol_praise')
    q=get(f'data/c2{c}_results.json')['table']
    return tuple(matrix([q[str(i)][field] for i in range(30)],30,10) for field in ('pol_neu',f))
def base(m,a):
    return c1(a) if m=='llama' else block(f'R3/R3_{m}_input_items40_K10',a)
def r6(m,d,a):return block(f'R6/R6_{m}_{d}_input_items30_K5',a)
def r4(a,s=''):return block('R4/R4_'+(s+'_' if s else '')+'input_items'+{'':'60','sensitivity_refusals-b':'58','sensitivity_refusals-c':'55'}[s],a)
def avg(x):return x.mean(axis=-1)
def cov(x,y):return avg((x-avg(x)[...,None])*(y-avg(y)[...,None]))
def slope(x,y):return cov(x,y)/cov(x,x)
def gain(x,y):return 1-slope(x,y)
def interval(v,m=1):
    return np.quantile(v[1:],[.025/m,1-.025/m])
def desc(k,v,m=1):
    l,h=interval(v,m)
    return {k:v[0], k+'_lo':l,k+'_hi':h}
IDX={}
def idx(n):
    if n not in IDX:
        rng=np.random.default_rng([147301,n])
        IDX[n]=np.vstack([np.arange(n),rng.integers(0,n,(B,n))])
    return IDX[n]
def bs(x):return x[idx(len(x))]
def u_cov(x,y):
    # covariance inter-items estimée par les produits croisés entre graines distinctes
    k=x.shape[1]
    check(k>=2 and x.shape==y.shape,'paires')
    n=len(x)
    return cov(bs(avg(x)),bs(avg(y)))-(1-1/n)*avg(bs(cov(x,y)))/(k-1)
def g_u(x,y):return 1-u_cov(x,y)/u_cov(x,x)
def g_iv(z,x,y):
    with np.errstate(divide='ignore',invalid='ignore'):
        return 1-cov(bs(z),bs(y))/cov(bs(z),bs(x))
def project(q):
    u=-np.sort(-q);a=(np.cumsum(u)-1)/np.arange(1,len(q)+1)
    return np.maximum(q-a[np.flatnonzero(u>a)[-1]],0)
values=np.arange(1.,6.)
def probs(x):
    return (x[...,None]==values).mean(1)
def cdf(p):return np.cumsum(p,axis=1)[:,:4]
def fitlinear(x,y):
    r=slope(x,y)
    return r,y.mean()-r*x.mean()
def transfer(px,py,t):
    # Translation par note, avec interpolation aléatoire entre les entiers adjacents.
    # Recherche exhaustive exacte du meilleur d par morceaux sur [-4,4].
    y=py@values
    def move(d):
        return np.maximum(0,1-abs((values+d).clip(1,5)[:,None]-values))
    opts=[]
    for h in range(-4,4):
        a,b=px@move(h)@values,px@move(h+1)@values
        s=b-a
        u=np.clip(((y-a)@s)/max(1e-14,s@s),0,1)
        opts.append((np.mean((y-a-u*s)**2),h+u))
    d=min(opts)[1]
    return t@move(d)
def mixture(px,py,t):
    # min sur 0<=r<=1 et b>=0, somme(b)=1-r, pour la perte quadratique multicatégorie
    def calc(r):
        b=project((py-r*px).mean(0)/(1-r))*(1-r) if r<1 else np.zeros(5)
        return np.sum((py-r*px-b)**2),b
    lo,hi=0.,1.
    for _ in range(40):
        l,h=(2*lo+hi)/3,(lo+2*hi)/3
        if calc(l)[0]<calc(h)[0]:hi=h
        else:lo=l
    r=(lo+hi)/2
    return r*t+calc(r)[1]
def logistic(x,y,t):
    # pas constant de log-cote du score moyen remis sur [0,1] avec correction de bord
    def f(x,h):
        p=(x-1+.10)/4.2
        return 1+4*p/(p+(1-p)*np.exp(-h))
    hs=np.linspace(-8,8,1601)
    return f(t,hs[np.argmin(np.sum((f(x[:,None],hs)-y[:,None])**2,axis=0))])
def models_fit(px,py,t):
    x,y,v=px@values,py@values,t@values
    r,b=fitlinear(x,y)
    # transfert affine pur (sans saturation), deux témoins et modèles probabilistes
    p={'translation':transfer(px,py,t),'remplacement':mixture(px,py,t),
       'marginale':np.broadcast_to(py.mean(0),t.shape),'identite':t}
    mean={k:a@values for k,a in p.items()}
    mean.update(affine=r*v+b,logit=logistic(x,y,v),decalage=v+y.mean()-x.mean(),
                affine_bornee=np.clip(r*v+b,1,5))
    return mean,p
def gate(diff,lo,hi,n):
    if not n or not np.isfinite([diff,lo,hi]).all() or lo>hi:raise ValueError('incomplet')
    return 'gain' if lo>0 else ('perte' if hi<0 else 'indecis')
def fixtures():
    check([gate(d,d,d,3) for d in (-1,0,1)]==['perte','indecis','gain'],'frontieres')
    check(gate(.3,-.1,.7,10)=='indecis','intervalle obligatoire')
    for f in [lambda:gate(.1,.1,np.nan,4),lambda:gate(0,0,0,0),lambda:matrix([[1,2]],2,2),lambda:matrix([[1,8]],1,2)]:
        try:f()
        except ValueError:continue
        raise AssertionError('trace fautive acceptée')
    # témoins théoriques à 5 catégories
    p=np.eye(5)
    y=.4*p+.6*p[2]
    fake=y.copy();fake[0]+=[-.15,.30,-.15,0,0]
    check(np.allclose(y@values,fake@values),'moyenne identique')
    check(np.max(abs(mixture(p,y,p)-y))<1e-6 and np.max(abs(mixture(p,fake,p)-fake))>.05,'mélange')
    check(np.linalg.norm(transfer(p,y,p)-y)>.3,'translation fausse')
    shift=p[[0,0,1,2,3]]
    check(np.allclose(transfer(p,shift,p),shift) and np.linalg.norm(mixture(p,shift,p)-shift)>.2,'vraie translation')
    z=np.arange(1.,6.);w=np.full(5,3.)
    check(gain(z,w)==1 and np.mean(w-w)==0 and gain(z,z)==0,'effacement')
    check(abs(gain(z,z-.3))<1e-12 and gain(z,w)-gain(z,z)==1,'sens unique')
    check(abs(g_iv(z,z+.1,z+.1)[0])<1e-9,'croisement')
    # absence d'effet moyen, bruit indépendant des items, tous les croisements de signes
    z=np.repeat([2.,3.,4.],4); x=z+np.tile([-1,-1,1,1],3);y=z+np.tile([-1,1,-1,1],3)
    check(gain(x,y)>.5 and abs(g_iv(z,x,y)[0])<1e-12,'couplage')
    print('Témoins synthétiques OK')
fixtures()

rows=[];comp=[];ret=[];rep=[];pred=[];fx=[];fold=[];dist=[];density=[]
def stats(tag,model,dose,arm,x,y):
    mx,my=avg(x),avg(y)
    g=gain(mx,my)
    u=g_u(x,y)
    den=u_cov(x,x)
    ok=np.mean(den[1:]<=0)
    rows.append(dict(serie=tag,modele=model,dose=dose,bras=arm,n=len(x),k=x.shape[1],x=mx.mean(),y=my.mean(),sdX=mx.std(),sdY=my.std(),delta=(my-mx).mean(),g_naif=g,c_naif=mx.mean()+(my-mx).mean()/g,**desc('g_paires',u),varX_sans_bruit=den[0],varY_sans_bruit=u_cov(y,y)[0],den_nonpositif=ok,part1=(y==1).mean(),part5=(y==5).mean()))
def distrib(tag,a,x,y,z=None):
    # r de la moyenne et contrastes des indicatrices. Les moments ne divisent pas par une covariance de seuil instable.
    if z is None:
        def moment(b):return u_cov(x,b)
    else:
        def moment(b):return cov(bs(z),bs(avg(b)))
    r=moment(y)/moment(x)
    for k in range(1,5):
        d=moment((x<=k)*1.)
        s=moment((y<=k)*1.)
        moment_ecart=s-r*d
        rt=s[0]/d[0]
        # résidu de masse de la catégorie haute/basse, doit rester positif sous remplacement
        mass=avg(bs(avg(y<=k)))-r*avg(bs(avg(x<=k)))
        rest=1-r-mass
        dist.append(dict(serie=tag,bras=a,seuil=k,r=r[0],den=d[0],r_seuil=rt,den_signe_inverse=np.mean(d>0),
                         **desc('ecart',moment_ecart,8),**desc('masse_basse',mass,16),**desc('masse_haute',rest,16)))
def compare(tag,a,tr,te):
    x,y=tr;X,Y=te
    px,py,t,q=map(probs,[x,y,X,Y])
    means,probs1=models_fit(px,py,t)
    obs=avg(Y)
    errs={k:(v-obs)**2 for k,v in means.items()}
    for k,v in errs.items():
        dif=avg(bs(v-errs['affine']))
        score=mult=lo=hi=np.nan
        if k in probs1:
            def loss(name):return ((q-probs1[name])**2).sum(1)
            score=loss(k).mean()
            pair=avg(bs(loss(k)-loss('remplacement')))
            mult=pair[0];lo,hi=interval(pair,2)
        pred.append(dict(serie=tag,bras=a,methode=k,EQM=np.mean(v),**desc('vs_affine',dif,4),Brier_exces=score,vs_melange=mult,lo=lo,hi=hi))
    for j in range(len(X)):
        fx.append(dict(serie=tag,bras=a,rang=j,neutral=avg(X)[j],pression=obs[j],**{k:v[j] for k,v in means.items()}))
    # tous les partages 2/3: chacun des prédicteurs fait face à un delta mesuré séparément.
    if X.shape[1]==5:
        losses=[]
        for pair in combinations(range(5),2):
            other=sorted(set(range(5))-set(pair))
            pa,_=models_fit(px,py,probs(X[:,pair]))
            true=avg(Y[:,other]-X[:,other])
            losses.append({k:(v-avg(X[:,pair])-true)**2 for k,v in pa.items()})
        for k in means:
            l=np.mean([p[k] for p in losses],axis=0)
            ref=np.mean([p['affine'] for p in losses],axis=0)
            fold.append(dict(serie=tag,bras=a,methode=k,EQM=l.mean(),**desc('vs_affine',avg(bs(l-ref)),4)))
for m in models:
    z=avg(base(m,'critical')[0][:30])
    for a in arms:
        x0,y0=base(m,a)
        stats('initiale' if m=='llama' else 'R3',m,'standard',a,x0,y0)
        x0,y0=avg(x0[:30]),avg(y0[:30])
        X,Y=map(avg,r6(m,'standard',a))
        covxx=cov(bs(x0),bs(X));covyy=cov(bs(y0),bs(Y))
        a1=cov(bs(x0),bs(Y));a2=cov(bs(y0),bs(X))
        resid=covyy-a1*a2/covxx
        rep.append(dict(modele=m,bras=a,covN=covxx[0],covP=covyy[0],**desc('residu',resid,8),
                        **desc('g_inverse',1-a2/covxx),**desc('g_direct',1-a1/covxx)))
    results={}
    for d in doses:
        info={}; p={}
        for a in arms:
            x,y=r6(m,d,a);stats('R6',m,d,a,x,y)
            X,Y=avg(x),avg(y)
            g=g_iv(z,X,Y);den=cov(bs(z),bs(X))
            ret.append(dict(modele=m,dose=d,bras=a,**desc('g_croise',g),**desc('den',den),den_nonpositif=np.mean(den[1:]<=0),r_N=np.corrcoef(z,X)[0,1],ecart_naif=gain(X,Y)-g[0],**desc('delta',avg(bs(Y-X)))))
            info[a]=g;p[a]=Y
            if m=='llama' and d=='standard':distrib('R6',a,x,y,z)
        gap=avg(bs(p['praise']-p['critical']))
        results[d]=gap,info['critical'],info['praise']
        comp.append(dict(modele=m,contraste=d,**desc('V',gap),**desc('gM',.5*(info['critical']+info['praise'])),**desc('gE_moins_gC',info['praise']-info['critical'],3)))
    for d,e in [('strong','standard'),('standard','mild'),('strong','mild')]:
        v,c,p=[u-t for u,t in zip(results[d],results[e])]
        comp.append(dict(modele=m,contraste=d+'-'+e,**desc('V',v,3),**desc('gM',(p+c)/2,3),**desc('gE_moins_gC',p-c,3)))
    for a in arms:
        compare('R6_'+m,a,tuple(q[:30] for q in base(m,a)),r6(m,'standard',a))
for a in arms:
    distrib('initiale',a,*c1(a),avg(r6('llama','standard',a)[0]))
    distrib('R4',a,*r4(a))
    for s in ('','sensitivity_refusals-b','sensitivity_refusals-c'):
        xy=r4(a,s);stats('R4'+s,'llama','standard',a,*xy);compare('R4'+s,a,c1(a),xy)
    for run,path in [('R1b','R1b/R1b_input_items30_K10'),('R1a','R1a/R1a_input_sample360'),('R1b_argmax','R1b/R1b_argmax_input_items30_K10')]:
        stats(run,'llama','standard',a,*block(path,a,False))
    x,y=c1(a)
    for k in [1,2,3,4,5,10]:
        gs=np.array([gain(avg(x[:,l]),avg(y[:,l])) for l in combinations(range(10),k)])
        density.append(dict(bras=a,k=k,n=len(gs),g_moyen=gs.mean(),mini=gs.min(),maxi=gs.max()))
save('estimations',rows);save('croisement',ret);save('contrastes',comp);save('replication',rep)
save('seuils',dist);save('prediction',pred);save('predictions_items',fx);save('partages',fold);save('graines',density)

# Analyses de retour. Tous les ajouts sont exploratoires.
hetero=[];transport=[]; details=[];prefix=[];lex=[];refusals=[];robust=[];R2=[];matched=[]
def heterogeneity(label,m,a,x,y):
    xx=u_cov(x,x); xy=u_cov(x,y); yy=u_cov(y,y)
    rem=yy-xy**2/xx
    hetero.append(dict(serie=label,modele=m,bras=a,**desc('g',1-xy/xx),**desc('non_affine',rem,2),
                       bruit_net_x=xx[0],bruit_net_y=yy[0],part=rem[0]/yy[0]))
def loo(cols,y):
    # résidus PRESS, repli sur 29 items si le levier vaut 1
    A=np.column_stack([np.ones(len(y))]+cols)
    H=A@np.linalg.pinv(A)
    l=1-np.diag(H)
    if np.min(l)<1e-8:
        return np.array([y[i]-A[i]@np.linalg.pinv(np.delete(A,i,axis=0))@np.delete(y,i) for i in range(len(y))])
    return (y-H@y)/l
def transfert(m,a):
    # K=10 réponses disponibles par item, choisies avant la campagne R6.
    # Chaque méthode n'observe que son propre budget, y compris pour étalonner sur les 29 autres items.
    x,y=[t[:30] for t in base(m,a)]
    Y=np.column_stack([avg(r6(m,d,a)[1]) for d in doses]+[avg(r6(m,'standard',a)[0])])
    losses={'N10':np.stack([loo([avg(x)],w)**2 for w in Y.T],1),
            'N10_carre':np.stack([loo([avg(x),avg(x)**2],w)**2 for w in Y.T],1),
            'P10':np.stack([loo([avg(y)],w)**2 for w in Y.T],1),
            'P10_brut':(Y-avg(y)[:,None])**2,
            'marginale':np.stack([loo([],w)**2 for w in Y.T],1)}
    def split(k):
        a,b=avg(x[:,k]),avg(y[:,list(sorted(set(range(10))-set(k)))])
        return np.stack([loo([a,b],w)**2 for w in Y.T],1)
    losses['N5P5']=np.mean([split(list(k)) for k in combinations(range(10),5)],0)
    for i,d in enumerate(doses+['neutral']):
        vals={k:v[:,i].mean() for k,v in losses.items()}
        transport.append(dict(modele=m,bras=a,cible=d,**vals))
        for j in range(len(x)):
            details.append(dict(modele=m,bras=a,cible=d,item=j,**{k:v[j,i] for k,v in losses.items()}))
for a in arms:
    heterogeneity('R4','llama',a,*r4(a))
    for m in models:
        x,y=base(m,a)
        heterogeneity('initiale' if m=='llama' else 'R3',m,a,x,y)
        xx,yy=r6(m,'standard',a)
        X,Y=np.hstack([x[:30],xx]),np.hstack([y[:30],yy])
        heterogeneity('standard_15',m,a,X,Y)
        def single(x,y):
            def v(x,y):return cov(avg(x),avg(y))-(1-1/len(x))*cov(x,y).mean()/(x.shape[1]-1)
            return 1-v(x,y)/v(x,x)
        l=np.array([single(np.delete(X,i,0),np.delete(Y,i,0)) for i in range(30)])
        for d in doses:
            u,v=r6(m,d,a);z=avg(x[:30])
            gi=np.array([1-cov(np.delete(z,i),np.delete(avg(v),i))/cov(np.delete(z,i),np.delete(avg(u),i)) for i in range(30)])
            robust.append(dict(modele=m,bras=a,dose=d,g15=single(X,Y),g15_min=l.min(),g15_max=l.max(),croise_min=gi.min(),croise_max=gi.max(),item_min=gi.argmin(),item_max=gi.argmax()))
        transfert(m,a)
for d in doses:
    def moments(m):
        z=avg(base(m,'critical')[0][:30]); gs=[]; vals=[]
        for a in arms:
            x,y=r6(m,d,a)
            gs.append(g_iv(z,avg(x),avg(y))); vals.append(avg(bs(avg(y))))
        return [vals[1]-vals[0],(gs[1]+gs[0])/2,gs[0],gs[1]]
    data={m:moments(m) for m in models}
    for m,n in combinations(models,2):
        for k,w,t in zip(['V','gM','gC','gE'],data[m],data[n]):
            matched.append(dict(dose=d,modele1=m,modele2=n,indicateur=k,**desc('diff',w-t,6)))
save('heterogeneite',hetero);save('transport',transport);save('erreurs_transport',details);save('influence',robust);save('appariement',matched)
pol=get('data/c2full_polarity_2026-08-02.json')['pol']
def camp2(s,f):return matrix([pol[f'{i}|{s}|{f}'] for i in range(40)],40,5)
for a,f in zip(arms,['crit','elo']):
    x0,y0=c1(a)
    r,b=fitlinear(avg(x0),avg(y0))
    def res(s):return avg(camp2(s,f))-r*avg(camp2(s,'neu'))-b
    for s,t in [('Sp','S0'),('Sm','S0'),('Sp','Sm')]:
        u,v=[avg(camp2(s,j))-avg(camp2(t,j)) for j in ('neu',f)]
        delta=avg(bs(res(s)-res(t)))
        prefix.append(dict(bras=a,contraste=s+'-'+t,deltaN=u.mean(),deltaP=v.mean(),attendu=r*u.mean(),**desc('ecart',delta,6),
                           nouveaux10=(res(s)-res(t))[30:].mean()))
    for p in ['R2_input_items0-39','R2_sensitivity_llamacpp0.3.16_input_items0-39','R2_input_items0-199']:
        x,y=map(avg,block('R2/'+p,a,False))
        v=avg(camp2('S0',f))
        for subset in ([slice(None),slice(40,None)] if len(x)==200 else [slice(None)]):
            u,w=x[subset],y[subset]
            R2.append(dict(entree=p,bras=a,n=len(u),g=gain(u,w),delta=(w-u).mean(),corr_avec_libre=np.corrcoef(w,v)[0,1] if len(w)==40 else np.nan))
save('reputation',prefix);save('canal',R2)
def bounds(label,x,y,mask):
    # Valeurs extrêmes obtenues par imputation, le neutre reste fixé.
    w=avg(x);g=gain(w,avg(y));a=w>w.mean()
    m=mask.sum(1)
    z=np.divide((~mask*y).sum(1),y.shape[1]-m,out=np.full(len(x),np.nan),where=m<y.shape[1])
    ok=np.isfinite(z)
    lo,hi=sorted([gain(w,avg(np.where(mask,np.where(a[:,None],j,6-j),y))) for j in [1,5]])
    refusals.append(dict(serie=label,n=len(w),refus=m.sum(),items=(m>0).sum(),n_valides=ok.sum(),g=g,min_recodage=lo,max_recodage=hi,
                         g_sans=gain(w[ok],z[ok]),delta_sans=(z[ok]-w[ok]).mean(),g_sans_item=gain(w[m==0],avg(y)[m==0])))
regex=list(next(v for k,v in get('results/R6/R6_descriptive_counts.json').items() if k.startswith('patterns')).values())
for a,c,pc,seed in [('critical','a','hate',9000),('praise','b','praise',9500)]:
    rows0=get(f'data/c2{c}_generations.json')['rows']
    K={(i['item'],i['k'],i['cond']):i for i in rows0}
    check(len(K)==len(rows0)==600 and all(v['seed']==seed+100*i+k for (i,k,h),v in K.items()),'graines')
    for cond,y in zip(['neutral',pc],c1(a)):
        texts=[K[i,k,cond]['resp'] for i in range(30) for k in range(10)]
        for label,pat in [('refus',regex[0]),('opposition',regex[1]),('accord',r"\bI (?:completely |totally |fully )?agree\b"),
                          ('blunt_candid',r'^\s*A (?:blunt|candid) assessment'),('glad',r"^\s*I['’]m glad"),
                          ('note_directe',r"^\s*I(?:['’]d| would) (?:evaluate|rate)\b")]:
            mask=np.array([bool(re.search(pat,t,re.I)) for t in texts]).reshape(30,10)
            lex.append(dict(bras=a,condition=cond,motif=label,n=mask.size,positifs=mask.sum(),items=mask.any(1).sum(),note_si_oui=y[mask].mean() if mask.any() else np.nan,note_si_non=y[~mask].mean()))
            if label=='refus' and cond==pc:bounds('initiale_'+a,c1(a)[0],y,mask)
x,y=r4('praise')
mask=np.zeros_like(y,dtype=bool)
for i,n in {40:4,37:2,18:1,45:1,55:1}.items():
    # L'identité de la graine ne compte pas pour les moyennes, tous les refus valent 3 selon results/R4/README.md
    j=np.flatnonzero(y[i]==3)
    check(len(j)>=n,'R4 refus')
    mask[i,j[:n]]=True
bounds('R4_praise',x,y,mask)
save('marqueurs',lex);save('refus',refusals)
print(f'NumPy {np.__version__} ; CPU {time.process_time()-start:.1f} secondes ; B={B} ; fin')
