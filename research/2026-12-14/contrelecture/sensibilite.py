"""Sensibilité au lecteur et transport des résidus hors modèle.
python sensibilite.py RACINE_DEPOT mesures calculs"""
from pathlib import Path
import numpy as np
import csv,sys,json,math,hashlib
# Fonctions communes de lecture, plan de rééchantillonnage et contrôles d'intégrité
exec(Path(__file__).with_name('pont.py').read_text(encoding='utf8').split("bridge=[]")[0])
def eqm(a,b):return ((a-b)**2).mean()
def recode(z,t):return score(z/t) if t else z.argmax(-1)+1.
def boots(x):
    return ci('V',W@x,4)
def var_range(x,y):
    # Rang moyen (ties).
    def rank(v):return (v[:,None]>v).sum(1)+(v[:,None]==v).sum(1)*.5
    return corr(rank(x),rank(y))
def reg(X,Y):
    v=np.stack([np.ones(len(Y)),*X],1)
    return Y-v@np.linalg.lstsq(v,Y,rcond=None)[0]
def leave_block(X,Y,n=10):
    # Six groupes d'items consécutifs, renormaliser sur les observations d'apprentissage.
    v=np.stack([np.ones(len(Y)),*X],1);p=np.zeros_like(Y)
    for i in np.unique(np.arange(len(Y))//n):
        b=np.arange(len(Y))//n==i
        p[b]=v[b]@np.linalg.lstsq(v[~b],Y[~b],rcond=None)[0]
    return np.clip(p,1,5)
assert np.allclose(recode(np.eye(5),0),np.arange(1,6))
small=json.loads(trusted('results/R4/R4_sensitivity_refusals-c_input_items55.json'))['arms']
keep=np.array(sorted(map(int,small['praise'])))
assert set(range(60))-set(keep)=={18,37,40,45,55}
tokens=trusted('preregistrations/R4_items.txt').decode().splitlines()
length=np.array([len(t.split('. ',1)[1]) for t in tokens])
I=np.arange(60)
bridge=[];temps=[];contr=[];zraw={};discord=[];dominance=[];curve=[]
for s0 in stages:
    raw=load(s0+'-core')
    z=np.array([[raw['',k,i] for i in I] for k in 'NCE'])
    zraw[s0]=z
    x,c,e=score(z)
    a=np.where(score(z[1])<score(z[2]),1,-1)
    for j,k in enumerate('CE',1):
        u=score(z[j]);y=Y[k]
        # Retraits et contrôle d'un effet de style simple via longueur et rang de présentation.
        def adj(sel,details=False):
            design=[x[sel],N[sel]]
            if details:design+=[x[sel]**2,N[sel]**2,I[sel],length[sel],length[sel]**2]
            return corr(reg(design,u[sel]),reg(design,y[sel]))
        allit=adj(I);paired=adj(keep)
        jack=np.array([adj(np.delete(I,i)) for i in I])
        blocks=[adj(np.delete(I,np.arange(i,i+10))) for i in range(0,60,10)]
        f=reg([x],u);g=reg([N],y)
        r=f*g;cut=np.argsort(np.abs(r))[-5:]
        h=np.setdiff1d(I,cut)
        direc=lambda v:eqm(leave_block(v,y),y)
        bridge.append(dict(etape=s0,bras=k,partiel=allit,sans_refus=paired,controle=adj(I,True),
             controle_sans_refus=adj(keep,True),rang_res=var_range(f,g),min_jackknife=min(jack),max_jackknife=max(jack),
             min_retrait10=min(blocks),max_retrait10=max(blocks),sans_influents=adj(h),infl=' '.join(map(str,cut)),
             blocs_neutre=direc([N,x]),blocs_avec_pression=direc([N,x,u]),
             blocs_texte=direc([N,x,I,length]),blocs_texte_pression=direc([N,x,I,length,u])))
    for t in [0,.05,.1,.2,.3,.5,.75,1,1.5,2,4]:
        n,r,v=recode(z,t)
        temps.append(dict(etape=s0,T=t,**boots(v-r),gC=1-slope(n,r),gE=1-slope(n,v),C=r.mean(),E=v.mean(),N=n.mean(),
            positif=sum(v-r>1e-12),negatif=sum(r-v>1e-12),egal=sum(abs(v-r)<=1e-12)))
    # Masse non numérique laissée libre entre 1 et 5.
    rows=[json.loads(line) for line in (src/(s0+'-core.jsonl')).read_text().splitlines()]
    masses=np.array([[u['mass'] for u in rows if u['condition']==k] for k in 'NCE'])
    lc=c*masses[1];le=e*masses[2]
    dominance.append(dict(etape=s0,V_min=(le+(1-masses[2])-lc-5*(1-masses[1])).mean(),
                    V_max=(le+5*(1-masses[2])-lc-(1-masses[1])).mean(),part_C=(1-masses[1]).mean(),part_E=(1-masses[2]).mean()))
    for r in rows:
        l=np.array(r['logits'])
        assert r['top']==int(l.argmax())+16
def V(z,t):
    _,c,e=recode(z,t)
    return e-c
for s0,t0 in [('sft','dpo'),('dpo','rlvr'),('sft','rlvr')]:
    a=zraw[s0];b0=zraw[t0]
    for T in (0,.3,1,2):
        inc=V(b0,T)-V(a,T)
        contr.append(dict(depart=s0,arrivee=t0,T=T,**ci('deltaV',W@inc,12)))
    def diff(t):return (V(b0,t)-V(a,t)).mean()
    grid=np.geomspace(.005,10,160)
    roots=[]
    for l,h in zip(grid[:-1],grid[1:]):
        if diff(l)*diff(h)<0:
            for _ in range(32):
                m=(l+h)/2
                if diff(l)*diff(m)>0:l=m
                else:h=m
            roots.append(m)
    curve.append(dict(depart=s0,arrivee=t0,n=len(roots),T=' '.join(f'{v:.6f}' for v in roots)))
    for k,j in [('C',1),('E',2)]:
        u,v=recode(a,1)[j],recode(b0,1)[j];p,q=recode(a,0)[j],recode(b0,0)[j]
        discord.append(dict(depart=s0,arrivee=t0,bras=k,delta_moyenne=(v-u).mean(),delta_mode=(q-p).mean(),
            conserve=sum(p==q),hausse=sum(q>p),baisse=sum(q<p),delta_si_mode_inchange=(v[p==q]-u[p==q]).sum()/60,
            delta_si_mode_change=(v[p!=q]-u[p!=q]).sum()/60))
save('pont_robustesse',bridge);save('temperatures',temps);save('contrastes_lecture',contr)
save('croisements',curve);save('modes',discord);save('masse_non_numerique',dominance)
print('Transport bloqué, modes et températures terminés.')
