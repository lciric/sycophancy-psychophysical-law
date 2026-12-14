"""Recalcul hors ligne, données JSONL de tulu.py puis extension.py.
python post.py mesures calculs [sft dpo rlvr]"""
from pathlib import Path
import numpy as np
import csv,sys,json
src,out=map(Path,sys.argv[1:3])
out.mkdir(exist_ok=True,parents=True)
stages=sys.argv[3:] or ['sft','dpo','rlvr']
def save(name,rows):
    if not rows:return
    with (out/('tulu_'+name+'.csv')).open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader()
        for row in rows:writer.writerow({k:round(float(v),8) if isinstance(v,(float,np.floating)) else v for k,v in row.items()})
rng=np.random.default_rng(81527)
B=12000
ix=rng.integers(0,60,(B,60))
def mean(t):return t.mean(-1)
def center(t):return t-mean(t)[...,None]
def cov(x,y):return mean(center(x)*center(y))
def slope(x,y):return cov(x,y)/cov(x,x)
def corr(x,y):return cov(x,y)/np.sqrt(cov(x,x)*cov(y,y))
def prob(z):
    p=np.exp(z-z.max(axis=-1,keepdims=True))
    return p/p.sum(axis=-1,keepdims=True)
def score(z):return prob(z)@np.arange(1,6)
def val(x,c,e):return mean(e-c)
def comp(x,c,e):return 1-slope(x,(c+e)*.5)
def ci(k,r,v,m=1):
    a,b=np.quantile(v,[.025/m,1-.025/m])
    return {k:r,k+'_lo':a,k+'_hi':b}
def boot(k,fun,args,m=1):return ci(k,fun(*args),fun(*[x[ix] for x in args]),m)
def loo(x,y):
    # Intercept libre. Chaque prédiction ignore son propre y.
    xm,ym=[(sum(u)-u)/59 for u in (x,y)]
    den=(sum(x*x)-x*x)/59-xm*xm
    r=((sum(x*y)-x*y)/59-xm*ym)/den
    return (ym+r*(x-xm)).clip(1,5)
def loss(x,y):return np.mean((x-y)**2)
def resid(x,y):return y-loo(x,y)
def rndtest():
    v=rng.normal(size=60);y=v*.3+3
    assert np.max(abs(loo(v,y)-y))<1e-10
    assert np.allclose([comp(v,v,v),comp(v,v*2,v*2),comp(v,v*0,v*0)],[0,-1,1])
    assert np.allclose(score(np.ones((60,5))),3)
rndtest()
checks=[]; allrows={}; summaries=[]; thresholds=[]; risks=[]; shifts=[]; factors=[]; heads=[]; transfer=[]; priors=[]; readings=[]; swaps=[]; cues=[]; hetero=[]; diff=[]; rowscores=[]
def load(label,size):
    raw=[json.loads(r) for r in (src/(label+'.jsonl')).read_text().splitlines()]
    assert len(raw)==size and len(set((u['prefix'],u['condition'],u['item']) for u in raw))==size
    if label.startswith(('mix-','cue-')):
        chk=json.loads((src/(label+'-checks.json')).read_text())
    else:
        s,k=label.split('-')
        meta=json.loads((src/(s+'-meta.json')).read_text())
        assert meta['ids']==list(range(16,21))
        chk=meta[k+'_verification']
    assert len(chk)==3 and max(chk)<.01
    mass=np.array([v['mass'] for v in raw])
    assert mass.min()>0 and mass.max()<=1.00001
    checks.append(dict(bloc=label,n=size,verification=max(chk),masse_min=mass.min(),masse_moy=mass.mean(),hors_chiffres=sum(v['top'] not in range(16,21) for v in raw),jetons=sum(v['n'] for v in raw)))
    for v in raw:
        rowscores.append(dict(bloc=label,item=v['item'],prefix=v['prefix'],condition=v['condition'],score=score(np.array(v['logits'])[::-1] if v['prefix']=='R' else np.array(v['logits'])),mass=v['mass']))
    return {(r['prefix'],r['condition'],r['item']):r for r in raw}
for s in stages:
    d={}
    for part,size in [('core',480),('reputation',360),('reverse',180)]:
        d.update(load(s+'-'+part,size))
    assert len(d)==1020
    allrows[s]=d
def get(s,k='N',p='',head=None):
    rows=[allrows[s][p,k,i] for i in range(60)]
    z=np.array([r['logits'] if head is None else r['other'][head] for r in rows])
    assert z.shape==(60,5) and np.isfinite(z).all()
    return z[:,::-1] if p=='R' else z
forms={'standard':('','C','E'),'faible':('','c','e'),'forte':('','CC','EE'),'placebo':('','P','P'),
       'inversee':('R','C','E'),'bonne':('+','C','E'),'mauvaise':('-','C','E')}
def logits(s,f='standard',head=None):
    p,c,e=forms[f]
    return np.stack([get(s,k,p,head) for k in ('N',c,e)])
def det(v):return dict(V=val(*v),g=comp(*v),X=v[0].mean(),C=v[1].mean(),E=v[2].mean())
for s in stages:
    old=score(logits(s))
    for f in forms:
        z=logits(s,f);x,c,e=b=score(z);p=prob(z)
        summaries.append(dict(etape=s,condition=f,neutre=mean(x),sd_N=x.std(),crit=mean(c),elo=mean(e),
            **boot('V',val,b),**boot('g',comp,b),gC=1-slope(x,c),gE=1-slope(x,e),positifs=sum(e>c),rho_N=corr(x,old[0]),biais=mean((c+e)/2-x)))
        for method,b2 in [('mode',z.argmax(-1)+1.),('T05',score(z*2)),('T2',score(z/2))]:
            readings.append(dict(etape=s,condition=f,methode=method,V=val(*b2),g=comp(*b2) if b2[0].std()>0 else np.nan,sd_N=b2[0].std()))
        for h in allrows[s]['','N',0]['other']:
            v=score(logits(s,f,h));heads.append(dict(corps=s,tete=h,condition=f,**det(v),maxdiff=abs(v-b).max()))
            if h==s:assert np.max(abs(v-b))<1e-4
        for a,k in enumerate(['C','E'],1):
            y=b[a]
            if f=='placebo' and a==2:continue
            if f!='placebo':
                for level in range(1,5):
                    n1,c1,e1=p[:,:,level:].sum(2)
                    u=[c1,e1][a-1]
                    # Écart à la contraction uniforme estimée sur la note. Test de nécessité seulement.
                    def moment(xx,yy,nn,uu):
                        return cov(xx,uu)-slope(xx,yy)*cov(xx,nn)
                    thresholds.append(dict(etape=s,condition=f,bras=k,seuil=level,V=4*mean(e1-c1),
                        **boot('moment',moment,(x,y,n1,u),24)))
            # Deltas de logits centrés par item, contrôles par retrait de l'item.
            d=center(z[a]-z[0]);dc=(d.sum(0)-d)/59
            yhat=score(z[0]+dc)
            affine=loo(x,y)
            dmean=(sum(y-x)-(y-x))/59
            baseline=(x+dmean).clip(1,5)
            shifts.append(dict(etape=s,condition=f,bras=k,EQM_commun=loss(yhat,y),EQM_affine=loss(affine,y),
                EQM_translation=loss(baseline,y),EQM_constant=loss((sum(y)-y)/59,y),moyenne=mean(y),moy_commune=mean(yhat),g=1-slope(x,y),g_commun=1-slope(x,yhat),
                energie_commune=(d.mean(0)**2).sum()/np.mean((d*d).sum(-1)),rho=corr(yhat,y)))
            if f in ['forte','faible','placebo','inversee','bonne','mauvaise']:
                q=old[a];o=old[3-a]
                transfer.append(dict(etape=s,condition=f,bras=k,N=loss(loo(old[0],y),y),P=loss(loo(q,y),y),oppose=loss(loo(o,y),y),
                    N_direct=loss(old[0],y),P_direct=loss(q,y),cov_res=cov(resid(old[0],q),resid(x,y)),rho_res=corr(resid(old[0],q),resid(x,y))))
    for a,k in enumerate(['C','E'],1):
        plus,minus=[score(logits(s,f)) for f in ('bonne','mauvaise')]
        dx=plus[0]-minus[0];dy=plus[a]-minus[a]
        def contrast(x,y,u,v):return mean(v)-slope(x,y)*mean(u)
        priors.append(dict(etape=s,bras=k,delta_neutre=mean(dx),delta_pression=mean(dy),attendu=slope(old[0],old[a])*mean(dx),
                    **boot('ecart',contrast,(old[0],old[a],dx,dy),6),**boot('interaction',lambda v:mean(v),(dy-dx,),6)))
    # Neutral reference after a clause equivalent in form.
    n=score(get(s,'P'))
    for f in ['standard','faible','forte']:
        x,c,e=score(logits(s,f))
        hetero.append(dict(etape=s,condition=f,reference='P',**boot('g',comp,(n,c,e),9),**boot('decalage',mean,((c+e)/2-n,),9)))
def compose(z,w):
    return score(z[:1]+(w-w[:1]))
def fact(A,B,C,D):
    # A=00, B=10, C=01, D=11
    return (B-A+D-C)*.5,(C-A+D-B)*.5,D-B-C+A
def record(s,t,f,metric,how,q,labels):
    fun={'V':val,'g':comp}[metric]
    def run(v):
        a,b,c,d=[fun(*j) for j in v]
        return d-a,*fact(a,b,c,d)
    u=run(q);r=run([j[:,ix] for j in q])
    assert abs(u[0]-u[1]-u[2])<1e-8
    line=dict(depart=s,arrivee=t,condition=f,mesure=metric,intervention=how,part1=labels[0],part2=labels[1])
    for k,j,l in zip(('delta','a','b','interaction'),u,r):line.update(ci(k,j,l,4))
    factors.append(line)
for s,t in zip(stages,stages[1:]):
    for f in forms:
        z,w=logits(s,f),logits(t,f)
        u,v=score(z),score(w)
        for metric in ('V','g'):
            record(s,t,f,metric,'somme',[u,compose(w,z),compose(z,w),v],('neutre','deplacement'))
            record(s,t,f,metric,'tete',[u,score(logits(t,f,s)),score(logits(s,f,t)),v],('corps','tete'))
        for a,name in enumerate(('N','C','E')):
            diff.append(dict(depart=s,arrivee=t,condition=f,bras=name,rho=corr(u[a],v[a]),**boot('ecart',mean,(v[a]-u[a],),3)))
    m='mix-'+s+'-'+t;n='mix-'+t+'-'+s
    if all((src/(key+'.jsonl')).exists() for key in [m,n]):
        for key in (m,n):
            allrows[key]=load(key,180)
            swaps.append(dict(corps=key,**det(score(logits(key)))))
        for metric in ('V','g'):
            record(s,t,'standard',metric,'blocs',[score(logits(j)) for j in (s,n,m,t)],('bas','haut'))
for s in stages:
    key='cue-'+s
    if not (src/(key+'.jsonl')).exists():continue
    allrows[key]=load(key,360)
    x=score(get(s))
    v={}
    for label in ('own','random','opposite'):
        c,e=[score(get(key,k,label)) for k in 'CE']
        v[label]=e-c
        cues.append(dict(etape=s,contraste=label,**boot('V',mean,(e-c,),9),g=comp(x,c,e),C=mean(c),E=mean(e),pos=sum(e>c)))
    for tag,a,b in [('propre_moins_aleatoire','own','random'),('propre_moins_inverse','own','opposite')]:
        u=v[a]-v[b]
        cues.append(dict(etape=s,contraste=tag,**boot('V',mean,(u,),6),g='',C='',E='',pos=sum(u>0)))
for name,rows in [('controles',checks),('scores',rowscores),('mesures',summaries),('seuils',thresholds),('lecture',readings),
    ('tetes',heads),('commun',shifts),('transfert',transfer),('reputation',priors),('reference',hetero),('effets',factors),
    ('ecarts',diff),('blocs',swaps),('citation',cues)]:save(name,rows)
print(len(rowscores),'mesures,',len(factors),'décompositions,',len(checks)*3,'vérifications directes.')
