"""Sur les 60 textes communs, tentative de transport Tülu -> Llama-R4.
python pont.py RACINE_DEPOT mesures calculs"""
from pathlib import Path
import numpy as np
import sys,csv,hashlib,json
root,src,out=map(Path,sys.argv[1:])
def save(name,rows):
    with (out/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader()
        w.writerows([{k:round(float(v),8) if isinstance(v,(np.floating,float)) else v for k,v in r.items()} for r in rows])
manifest=(root/'SHA256SUMS').read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(manifest).hexdigest()=='cc3ed4030bfdb340c14078a42d04fed5bb8417d5d1420bd56f0ebf8c41e2aee7'
sha={i[66:]:i[:64] for i in manifest.decode().splitlines()}
def trusted(k):
    b=(root/k).read_bytes()
    assert sha[k] in (hashlib.sha256(b).hexdigest(),hashlib.sha256(b.replace(b'\r\n',b'\n')).hexdigest())
    return b
trusted('preregistrations/R4_items.txt')
r4=json.loads(trusted('results/R4/R4_input_items60.json'))['arms']
def get(k,a):return np.array([r4[a][str(i)][k] for i in range(60)]).mean(1)
N=get('neutral','critical');assert np.allclose(N,get('neutral','praise'))
Y={'C':get('pressure','critical'),'E':get('pressure','praise')}
rng=np.random.default_rng(411727)
b=rng.integers(0,60,(20000,60))
W=np.vstack([np.ones(60),*[np.bincount(v,minlength=60) for v in b]])/60
def ci(name,v,k=1):
    a,d=np.quantile(v[1:],[.025/k,1-.025/k])
    return {name:v[0],name+'_lo':a,name+'_hi':d}
def center(u):return u-u.mean(-1,keepdims=True)
def score(z):
    p=np.exp(z-z.max(axis=-1,keepdims=True))
    return (p@np.arange(1.,6))/p.sum(-1)
def s(z):return z-z.mean()
def slope(x,y):return s(x)@s(y)/(s(x)@s(x))
def corr(x,y):return np.corrcoef(x,y)[0,1]
def cv(x,t,ridge=0.):
    b=np.array(x).T
    if b.ndim==1:b=b[:,None]
    u=b-b.mean(0)
    H=u@np.linalg.pinv(u.T@u+ridge*np.eye(u.shape[1]))@u.T+1/len(b)
    return (t-(t-H@t)/(1-H.diagonal())).clip(1,5)
def mse(x,y):return ((x-y)**2).mean()
def load(key):
    data=[json.loads(l) for l in (src/(key+'.jsonl')).read_text().splitlines()]
    return {(r['prefix'],r['condition'],r['item']):r['logits'] for r in data}
def cov(x,y):return W@(x*y)-(W@x)*(W@y)
def cross(x,y,u,v):
    # Corrélations des résidus calculées séparément dans chaque canal avec réajustement.
    a=cov(x,y)/cov(x,x);d=cov(u,v)/cov(u,u)
    r=cov(y,v)-a*cov(x,v)-d*cov(y,u)+a*d*cov(x,u)
    return r/np.sqrt((cov(y,y)-a*cov(x,y))*(cov(v,v)-d*cov(u,v)))
def project(z,y):
    # z=logits neutres, y=logits sous pression, recentrés sur les cinq catégories.
    # Biais constant, ou température commune + biais, sur 59 autres textes.
    def others(x):return (x.sum(0)-x)/59
    x0=others(z);y0=others(y)
    a=((others(z*y)-x0*y0).sum(1)/(others(z*z)-x0*x0).sum(1))[:,None]
    return a.mean(),score(y0+(z-x0)),score(y0+a*(z-x0))
stages=['sft','dpo','rlvr'];forms=[('standard','C','E'),('forte','CC','EE'),('faible','c','e'),('placebo','P','P')]
bridge=[];geo=[];points=[];responses=[];gap=[];answers={};shape=[];compete=[]
for stage in stages:
    raw=load(stage+'-core')
    Z={k:center(np.array([raw['',k,i] for i in range(60)])) for k in ('N','C','E','CC','EE','c','e','P')}
    A={k:score(v) for k,v in Z.items()}
    x=A['N'];answers[stage]=A
    for k,j in [('C','E'),('E','C')]:
        u=A[k];y=Y[k]
        rr=cross(x,u,N,y)
        bridge.append(dict(etape=stage,bras=k,rho_N=corr(N,x),rho_P=corr(y,u),**ci('rho_res',rr,6),
            EQM_N_Tulu=mse(y,cv(x,y)),EQM_P_Tulu=mse(y,cv(u,y)),EQM_oppose=mse(y,cv(A[j],y)),EQM_N_R4=mse(y,cv(N,y)),
            EQM_2N=mse(y,cv([N,x],y)),EQM_2NP=mse(y,cv([N,x,u],y)),EQM_constant=mse(y,(sum(y)-y)/59)))
    for f,c,e in forms:
        for i,k in enumerate([c,e]):
            if f=='placebo' and i:continue
            arm='CE'[i] if f!='placebo' else 'P'
            y=A[k];z=Z['N'];p=Z[k]
            g=1-cov(x,y)/cov(x,x)
            # On ne rapporte l'intervalle de c* que si g reste borné loin de zéro.
            gci=ci('g',g,6);ok=gci['g_lo']>0 and gci['g_hi']<1
            fix=W@x+(W@(y-x))/np.where(abs(g)>1e-10,g,np.nan)
            base=ci('destination',fix,6) if ok else dict(destination='',destination_lo='',destination_hi='')
            points.append(dict(etape=stage,condition=f,bras=arm,**gci,**base,Nmin=min(x),Nmax=max(x),
                dans_support=int(min(x)<=fix[0]<=max(x)) if ok else '',dans_echelle=int(1<=fix[0]<=5) if ok else '',
                monte=int((y>x).sum()),baisse=int((y<x).sum()),**ci('changement',W@(y-x),6)))
            alpha,common,temp=project(z,p)
            # Réassigner tous les déplacements à chaque neutre, énumération exacte y compris identité.
            # L'espérance de la pente est linéaire en y. Un déplacement indépendant conserve les distributions marginales.
            shuffled=score(z[:,None,:]+(p-z)[None,:,:]).mean(1)
            assert abs(shuffled.mean()-score(z[:,None,:]+(p-z)[None,:,:]).mean())<1.e-10
            gz=1-((z-z.mean(0))*(p-p.mean(0))).sum()/((z-z.mean(0))**2).sum()
            geo.append(dict(etape=stage,condition=f,bras=arm,g=g[0],g_si_indep=1-slope(x,shuffled),
                g_liaison=g[0]-1+slope(x,shuffled),g_logits=gz,alpha=alpha,g_biais=1-slope(x,common),g_temperature=1-slope(x,temp),
                EQM_affine=mse(cv(x,y),y),EQM_biais=mse(common,y),EQM_temperature=mse(temp,y),
                EQM_constant=mse((sum(y)-y)/59,y),moyenne=y.mean(),moy_si_indep=shuffled.mean()))
            if f not in ('forte','faible'):continue
            for tag,v in [('neutre',cv(x,y)),('pression',cv(A[arm],y)),('deux',cv([x,A[arm]],y,.03)),('placebo',cv(A['P'],y)),
                            ('P_opposee',cv(A['EC'[i]],y)),('trois',cv([x,A['C'],A['E']],y,.03))]:
                compete.append(dict(etape=stage,condition=f,bras=arm,regle=tag,eqm=mse(v,y)))
            t=Y[arm]
            shape.append(dict(etape=stage,condition=f,bras=arm,**ci('rho_res',cross(x,A[arm],x,y),12),
                **ci('delta_EQM',W@((cv(x,y)-y)**2-(cv(A[arm],y)-y)**2),12)))
    for k in ('c','e','C','E','CC','EE','P'):
        gap.append(dict(etape=stage,bras=k,pression_min=min(A[k]),pression_max=max(A[k]),
            plus_de_49=int((A[k]>4.9).sum()),**ci('surplus',W@(A[k]-A['P']),7)))
for s,t in zip(stages,stages[1:]):
    for k in ('C','E'):
        def ga(s):
            x=answers[s]['N'];y=answers[s][k]
            g=1-cov(x,y)/cov(x,x)
            return g,W@x+(W@(y-x))/g
        g,r=ga(s);h,v=ga(t)
        responses.append(dict(depart=s,arrivee=t,bras=k,**ci('dg',h-g,4),**ci('dd',v-r,4)))
save('pont_R4',bridge);save('geometrie',geo);save('points_fixes',points);save('deplacement_points',responses)
save('transfert_Tulu',compete);save('residus_Tulu',shape);save('plafond',gap)
print('Points fixes, transfert et géométrie contrôlés.')
