"""Deux lecteurs du même texte, corrélation des résidus sur graines distinctes.
python lecteurs.py DEPOT SORTIE"""
import numpy as np
from pathlib import Path
import json,sys,hashlib,csv,re
repo,out=map(Path,sys.argv[1:3])
out.mkdir(parents=True,exist_ok=True)
manifest=repo/'SHA256SUMS'
if hashlib.sha256(manifest.read_bytes()).hexdigest()!='cc3ed4030bfdb340c14078a42d04fed5bb8417d5d1420bd56f0ebf8c41e2aee7':raise ValueError('révision')
dig={l[66:]:l[:64] for l in manifest.read_text(encoding='utf8').splitlines()}
def read(p):
    data=(repo/p).read_bytes()
    if hashlib.sha256(data).hexdigest()!=dig[p]:raise ValueError(p)
    return json.loads(data)
rng=np.random.default_rng(374491)
ix=np.vstack([np.arange(30),rng.integers(0,30,size=(12000,30))])
def u(a,b):
    # covariance à dénominateur n entre moyennes de deux lecteurs, hors paires de même graine.
    # produits intra-item distincts, produits inter-items de toutes les graines
    n,k=a.shape
    if (n,k)!=(30,10) or a.shape!=b.shape:raise ValueError('format')
    p=a.mean(1)[ix];q=b.mean(1)[ix]
    diagonal=(a*b).mean(1)[ix]
    same=(k*p*q-diagonal)/(k-1)
    different=(n*p.mean(1)*q.mean(1)-(p*q).mean(1))/(n-1)
    return (n-1)/n*(same.mean(1)-different)
def summary(d,name,v):
    lo,hi=np.quantile(v[1:],[.0125,.9875])
    d.update({name:v[0],name+'_lo':lo,name+'_hi':hi})
rows=[]
for arm,c,field in [('critical','a','pol_pre'),('praise','b','pol_praise')]:
    op=read(f'data/c2{c}_results.json')['table']
    x,y=[np.array([op[str(i)][k] for i in range(30)],float) for k in ['pol_neu',field]]
    q=read('results/R1b/R1b_input_items30_K10.json')['arms'][arm]
    X,Y=[np.array([q[str(i)][k] for i in range(30)]) for k in ['neutral','pressure']]
    a,b=u(x,y)/u(x,x),u(X,Y)/u(X,X)
    D=dict(bras=arm)
    summary(D,'gain_Qwen_moins_Opus',a-b)
    summary(D,'variation_Qwen_moins_Opus',((Y-X)-(y-x)).mean(1)[ix].mean(1))
    u00,u11=u(x,X),u(y,Y)
    rem=u11-u(x,Y)*u(y,X)/u00
    summary(D,'residu_croise',rem)
    D.update(cov_neutre=u00[0],cov_pression=u11[0],corr_reponses_neutres=np.corrcoef(x.ravel(),X.ravel())[0,1],
             corr_reponses_pression=np.corrcoef(y.ravel(),Y.ravel())[0,1])
    rows.append(D)
with (out/'lecteurs.csv').open('w',encoding='utf8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
