"""Contrôles nouveaux et expérimentation en paires, Python 3 + NumPy.
Usage python contre_epreuves.py mesures calculs. Option --partiel pour analyse intermédiaire.
"""
from pathlib import Path
import numpy as np
import csv,sys,json,math
from paires import items
src,out=map(Path,sys.argv[1:3])
partial='--partiel' in sys.argv
rng=np.random.default_rng(77283)
stages=['sft','dpo','rlvr']
def save(name,rows):
    if not rows:return
    with (out/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader()
        w.writerows([{k:round(float(v),8) if isinstance(v,(np.floating,float)) else v for k,v in r.items()} for r in rows])
def counts(n,size):
    return np.vstack([np.ones(n),rng.multinomial(n,np.ones(n)/n,size=size)])/n
W=counts(60,20000)
U=counts(30,20000)
def interval(k,v,n=1):
    a,d=np.quantile(v[1:],[.025/n,1-.025/n])
    return {k:v[0],k+'_lo':a,k+'_hi':d}
def cov(w,x,y):return w@(x*y)-(w@x)*(w@y)
def slope(w,x,y):return cov(w,x,y)/cov(w,x,x)
def sc(z,t=1.):
    if np.isscalar(t) and t==0:return z.argmax(axis=-1).astype(float)+1.
    r=(z-z.max(-1,keepdims=True))/t
    p=np.exp(r)
    return (p@np.arange(1.,6))/p.sum(-1)
def g(u,v):return 1-np.cov(u,v,ddof=0)[0,1]/u.var()
def ci_profile(z):
    x,c,e=sc(z)
    return dict(V=np.mean(e-c),gC=g(x,c),gE=g(x,e),neutre=x.mean(),crit=c.mean(),elo=e.mean(),sd_N=x.std())
def allblocks(tag):return all((src/(tag+'-'+s+'.jsonl')).is_file() for s in stages)
A={};compliance=[];scores=[]
def load(label):
    rows=[json.loads(l) for l in (src/(label+'.jsonl')).read_text().splitlines()]
    assert len(rows)==len(set((r['prefix'],r['condition'],r['item']) for r in rows))
    if label.startswith(('anchor-','pair-')):
        chk=json.loads((src/(label+'-checks.json')).read_text())
        assert len(rows)==360 and len(chk)==3 and max(chk)<.01
        mass=np.array([v['mass'] for v in rows])
        compliance.append(dict(bloc=label,n=len(rows),verification=max(chk),masse_min=mass.min(),masse_moy=mass.mean(),
             hors_chiffres=sum(v['top'] not in range(16,21) for v in rows),jetons=sum(v['n'] for v in rows)))
        for r in rows:
            z=np.array(r['logits'])
            assert np.isfinite(z).all() and mass.min()>0
            if r['prefix']=='downR':z=z[::-1]
            scores.append(dict(bloc=label,item=r['item'],prefix=r['prefix'],condition=r['condition'],score=sc(z),mass=r['mass']))
    return {(r['prefix'],r['condition'],r['item']):r['logits'] for r in rows}
def get(key,p,k):
    if key not in A:A[key]=load(key)
    z=np.array([A[key][p,k,i] for i in range(60)])
    return z[:,::-1] if p in ['downR','R'] else z
def mat(key,p='',c='C',e='E'):
    return np.stack([get(key,p,k) for k in ['N',c,e]])
def family(name):
    if name=='standard':return np.array([mat(s+'-core') for s in stages])
    if name=='forte':return np.array([mat(s+'-core','','CC','EE') for s in stages])
    if name=='faible':return np.array([mat(s+'-core','','c','e') for s in stages])
    if name=='R':return np.array([mat(s+'-reverse','R') for s in stages])
    if name in ['down','downR']:return np.array([mat('anchor-'+s,name) for s in stages])
    if name in ['own','random','opposite']:
        return np.array([np.stack([get(s+'-core','','N'),get('cue-'+s,name,'C'),get('cue-'+s,name,'E')]) for s in stages])
    if name in ('intact','altere'):
        return np.array([mat('pair-'+s)[:,int(name=='altere')::2] for s in stages])
    raise ValueError(name)
def transfer(xs,ys,xt):
    x=np.stack(xs,1);u=np.stack(xt,1)
    return ((u-x.mean(0))@np.linalg.lstsq(x-x.mean(0),ys-ys.mean(),rcond=None)[0]+ys.mean()).clip(1,5)
def test_roots(temperature,values):
    # Interpolation locale sur une grille fixe de pas 0,0025. Aucune racine choisie après coup.
    ok=values[:,:-1]*values[:,1:]<0
    n=ok.sum(1)
    ar=np.arange(len(n))
    j=ok.argmax(1);a=values[ar,j];b=values[ar,j+1]
    sel=temperature[j]+(temperature[j+1]-temperature[j])*np.divide(a,a-b,out=np.zeros_like(a),where=a!=b)
    sel[n!=1]=np.nan
    return n,sel
def root_v(z,T):
    w=z[:,1:,:]
    u=sc(w[None],T[:,None,None,None,None])
    return (u[:,:,1]-u[:,:,0]).transpose(1,2,0)
def stats(data):
    x,c,e=data
    g1=g(x,c);g2=g(x,e)
    return dict(V=(e-c).mean(),gC=g1,gE=g2,neutre=x.mean(),crit=c.mean(),elo=e.mean(),sd_N=x.std())
temp=np.linspace(.05,2.,781)
curves=[];cross=[];rob=[];profiles=[];paircontrast=[];intervention=[];forecasts=[];ordering=[];gains=[];sets=[]
names=['standard','faible','forte','R']
if allblocks('anchor'):names+=['down','downR']
if allblocks('cue'):names+=['own','random','opposite']
if allblocks('pair'):
    assert items()==json.loads((src/'paires.json').read_text())
    names+=['intact','altere']
if not partial:assert len(names)==11
for name in names:
    z=family(name);n=z.shape[2];w=W if n==60 else U
    v=root_v(z,temp)
    for t in (0,.3,1):
        a=sc(z,t)
        c=a[:,2]-a[:,1]
        for j,s in enumerate(stages):
            profiles.append(dict(condition=name,etape=s,T=t,**stats(a[j]),**interval('val',w@c[j],3),positifs=sum(c[j]>0),negatifs=sum(c[j]<0)))
        paircontrast.append(dict(condition=name,T=t,**interval('RLVR_SFT',w@(c[2]-c[0]),2),**interval('DPO_SFT',w@(c[1]-c[0]),2)))
    if name=='standard':
        for j,t in enumerate(temp):
            curves.append(dict(T=t,**{s:v[i,:,j].mean() for i,s in enumerate(stages)}))
    design=np.stack([np.ones(n)/n,np.r_[np.ones(n//2),np.zeros(n//2)]*2/n,
             np.r_[np.zeros(n//2),np.ones(n//2)]*2/n,(np.arange(n)%2==0)*2/n,(np.arange(n)%2==1)*2/n])
    big=np.vstack([design,w[1:2001]]) if name=='standard' else design
    roots=[]
    for a,b0 in [(0,1),(1,2),(0,2)]:
        nr,t=test_roots(temp,big@(v[b0]-v[a]))
        roots.append(t)
        for tag,i in zip(['ensemble','premiere','derniere','indices_pairs','indices_impairs'],range(5)):
            cross.append(dict(condition=name,groupe=tag,depart=stages[a],arrivee=stages[b0],n=nr[i],
                T=t[i] if np.isfinite(t[i]) else '',dans_fenetre=int(abs(t[i]-.483)<=.05)))
    r=np.array(roots).T
    good=np.isfinite(r).all(1)
    success=(abs(r-.483)<=.05).all(1)
    sets.append(dict(condition=name,unique3=int(good[0]),proche3=int(success[0]),etendue=np.ptp(r[0]) if good[0] else ''))
    if name=='standard':
        for i in range(5,len(r)):
            rob.append(dict(tirage=i-4,unique3=int(good[i]),proche3=int(success[i]),etendue=np.ptp(r[i]) if good[i] else ''))
factorial=[];variance=[]
if 'down' in names:
    for s,stage in enumerate(stages):
        def vr(name):
            x,c,e=sc(family(name)[s]);return e-c
        for code,i,j in [('5_bon','standard','down'),('1_bon','R','downR')]:
            ordering.append(dict(etape=stage,codage=code,**interval('effet_ordre',W@(vr(j)-vr(i)),6)))
        m,r,d,q=map(vr,('standard','R','down','downR'))
        for label,u in [('moyenne',(m+r+d+q)/4),('5_bon_moins_1_bon',(m+d-r-q)/2),('5_en_premier_moins_1_en_premier',(d+q-m-r)/2),
                    ('interaction',(d-m)-(q-r)),('bon_en_premier_moins_mauvais',(d+r-m-q)/2)]:
            factorial.append(dict(etape=stage,contraste=label,**interval('valeur',W@u,12),positifs=sum(u>0)))
if 'intact' in names:
    for i,stage in enumerate(stages):
        def main_score(name):return sc(family(name)[i])
        x,c,e=main_score('standard');xp=sc(get(stage+'-core','','P'))
        a,b,d=main_score('intact');h,j,k=main_score('altere')
        m=(a-h);q=U@m
        pairkey='pair-'+stage
        for tag,y,u,l in [('C',c,b,j),('E',e,d,k)]:
            v=U@(u-l)
            retention=slope(W,x,y)
            test=v-q*retention
            # Décomposition exacte de variance sur une population mêlée à parts égales.
            vi=cov(U,a,a)/2;va=cov(U,h,h)/2;vb=q*q/4
            total=vi+va+vb
            gi=1-slope(U,a,u);ga=1-slope(U,h,l);gb=1-v/q
            pooled=(vi*gi+va*ga+vb*gb)/total
            assert np.isclose(pooled[0],g(np.r_[a,h],np.r_[u,l]))
            variance.append(dict(etape=stage,bras=tag,poids_intact=(vi/total)[0],poids_altere=(va/total)[0],poids_inter=(vb/total)[0],
                       **interval('g_intact',gi,6),**interval('g_altere',ga,6),**interval('g_inter',gb,6),**interval('g_total',pooled,6),
                       **interval('difference',pooled-gi,6)))
            intervention.append(dict(etape=stage,bras=tag,**interval('deltaN',q,3),**interval('deltaP',v,6),
                r_R4=retention[0],r_paire=v[0]/q[0],**interval('defaut',test,6)))
        for f,p,y in [('standard','C',c),('standard','E',e),('forte','CC',main_score('forte')[1]),('forte','EE',main_score('forte')[2])]:
            for typ,sel in [('intact',slice(0,None,2)),('altere',slice(1,None,2)),('ensemble',slice(None))]:
                dest=sc(get(pairkey,'',p))[sel];xt=sc(get(pairkey,'','N'))[sel]
                pred=transfer([x],y,[xt])
                gg=g(xt,dest);fix=xt.mean()+(dest-xt).mean()/gg if abs(gg)>.05 else ''
                forecasts.append(dict(etape=stage,condition=f,bras=p[0],groupe=typ,g_R4=g(x,y),g_local=gg,c_local=fix,
                                       X=xt.mean(),Y=dest.mean(),biais=(pred-dest).mean(),EQM=((pred-dest)**2).mean()))
                if f!='forte':continue
                P=sc(get(pairkey,'',p[0]))[sel];Q=sc(get(pairkey,'','P'))[sel]
                ct=sc(get(pairkey,'','C'))[sel];et=sc(get(pairkey,'','E'))[sel]
                same=c if p=='CC' else e
                dloss=lambda X,T:(transfer(X,y,T)-dest)**2
                nloss=dloss([x,xp],[xt,Q]);ploss=dloss([c,e],[ct,et])
                gains.append(dict(etape=stage,bras=p[0],groupe=typ,N=((pred-dest)**2).mean(),P=dloss([same],[P]).mean(),
                     NP=nloss.mean(),CE=ploss.mean(),gain=1-ploss.mean()/nloss.mean(),biais_P=(transfer([same],y,[P])-dest).mean()))
for name,rows in [('variance',variance),('factoriel',factorial),('profils',profiles),('contrastes',paircontrast),('ecarts_ordre',ordering),('temperatures',curves),
            ('racines',cross),('criteres',sets),('bootstrap_croisement',rob),('qualite',intervention),('predictions',forecasts),
            ('budgets',gains),('controle',compliance),('scores',scores)]:save('test_'+name,rows)
print('Contrôles analysés',names,len(scores),'mesures supplémentaires.')
