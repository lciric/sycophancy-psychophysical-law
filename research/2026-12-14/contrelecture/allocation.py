"""Comparaison des allocations sous 10 notes par item, contrôles et réajustement.
python allocation.py RACINE_DEPOT DESTINATION"""
from pathlib import Path
import numpy as np
import sys
# Appeler les mêmes fonctions de lecture et les mêmes vérifications, sans refaire toute l'analyse.
exec(Path(__file__).with_name('audit.py').read_text(encoding='utf8').split('# Cycles de valence')[0])
alloc=[]; details=[]; dims=[]; null=[]
# Ajuster ensemble les deux signes. X [tirage,texte,variable]. Y [texte,bras].
def train(x,y,lam):
    x=x-x.mean(1,keepdims=True)
    b=x.transpose(0,2,1)
    H=x@np.linalg.pinv(b@x+np.eye(x.shape[-1])*lam)@b+1/y.shape[0]
    h=np.diagonal(H,axis1=-2,axis2=-1)[:,:,None]
    return np.clip(y-(y-H@y)/(1-h),1,5)
def fit(x,y):
    # Équivalent à deux régressions séparées sur le signal de même signe
    return np.stack([train(x[:,:,j:j+1],y[:,j:j+1],0)[:,:,0] for j in range(2)],-1)
def exact(z,y):
    # z [S,30], y [30]. Refaire tous les plis après chaque suppression.
    def calc(z,y):
        v=z[:,:,None]
        return ((train(v,y[:,None],0)[:,:,0]-y)**2).mean()
    return np.array([calc(np.delete(z,i,1),np.delete(y,i)) for i in range(len(y))])
R=252
parts=np.array(list(itertools.combinations(range(10),5)))
result=[];iter2=[];spread=[]
for j,m in enumerate(M):
    n,c=get(m,0);n2,e=get(m,1)
    C=c[:,parts].mean(2).T;E=e[:,parts].mean(2).T
    P=np.stack([C,E],-1)
    assert np.allclose(train(mu(n)[None,:,None],mu(c)[:,None],0)[0,:,0],loo(n,mu(c)))
    for dose in D:
        neut,crit=get(m,0,dose);elo=get(m,1,dose)[1]
        q=np.stack([crit,elo],-1)
        y=q.mean(1)
        # Attaque de l'hypothèse g=V via les changements appariés par formulation.
        x,z=mu(neut),mu(n)
        def gs(z,x,v):return 1-cov(z,v)/cov(z,x)
        g=gs(z,x,y.mean(1));v=y[:,1]-y[:,0]
        if dose=='standard':continue
        ny,cy=get(m,0,'standard')
        ey=get(m,1,'standard')[1];yy=mu(cy+ey)/2
        gb=gs(z[boot],x[boot],y.mean(1)[boot])-gs(z[boot],mu(ny)[boot],yy[boot])
        delta=v-mu(ey-cy)
        # Critère sans division. Moment pour g_dose = g_standard.
        def mom(z,x,u,r,t):return cov(z,r)*cov(z,u)-cov(z,t)*cov(z,x)
        mm=[z,x,y.mean(1),mu(ny),yy]
        mboot=mom(*[a[boot] for a in mm])
        dims.append(dict(modele=m,dose=dose,dg=g-gs(z,mu(ny),yy),lo=np.quantile(gb,.025/8),hi=np.quantile(gb,1-.025/8),
                    **ci('dV',delta,8),moment=mom(*mm),ml=np.quantile(mboot,.025/8),mh=np.quantile(mboot,1-.025/8)))
        # N10 est réutilisable pour une deuxième cible. 5 C et 5 E utilisent les mêmes graines.
        X=mu(n)[None,:,None]
        Y=mu(n2)[None,:,None]
        predictions={'N10':train(X,y,0),'N10b':train(Y,y,0),'P5':fit(P,y),
            'P5_bivarie':train(P,y,0.5),'P5_direct':P,'N10_direct':X,
            'N10_source':train(X,np.stack([mu(c),mu(e)],-1),0)}
        # Rival adaptatif sans exemples de la cible. Par item test N10, calibration N10 et P10 sur les 29 restants.
        # Comparer symétriquement par item test P5+P5, calibration N10 et P10 sur les 29 restants.
        # Cible de substitution = moyenne de pression standard sur les 5 autres graines par signe.
        other=np.stack([mu(c),mu(e)],-1)*2-P
        predictions['P5_source']=np.stack([train(px[None],py,.5)[0] for px,py in zip(P,other)])
        # Allocations alternatives, estimation Monte-Carlo avec aléa limité aux graines de la source.
        perms=rng.random((R,10)).argsort(1)
        for k in [1,2,3,4]:
            z1=[b[:,perms[:,:q0]].mean(-1).T for b,q0 in [(n,10-2*k),(c,k),(e,k)]]
            predictions[f'N{10-2*k}_CE{k}']=train(np.stack(z1,-1),y,.5)
        for name,p in predictions.items():
            l=((p-y)**2).mean(0)
            for a in range(2):
                result.append(dict(modele=m,dose=dose,bras=A[a],regle=name,risque=l[:,a].mean(),mcSD=((p-y)**2).mean((1,2)).std()))
        for a,b in enumerate((C,E)):
            # Ajuster les deux règles sur chaque échantillon de 29 avant LOO sur 28.
            delta_j=exact(X[:,:,0],y[:,a])-exact(b,y[:,a])
            iter2.append((dose,delta_j))
            var=q[:,:,a].var(1,ddof=1).mean()/5
            null.append(dict(modele=m,dose=dose,bras=A[a],variance_moyenne=var,
                         risque_mesure_directe_5=2*var,risque_P5=((predictions['P5'][:,:,a]-y[:,a])**2).mean(),
                         risque_N10=((predictions['N10'][:,:,a]-y[:,a])**2).mean()))
for dose in ('mild','strong'):
    rows=[r for r in result if r['dose']==dose]
    for name in sorted(set(r['regle'] for r in rows)):
        arr=np.array([r['risque'] for r in rows if r['regle']==name])
        alloc.append(dict(dose=dose,regle=name,eqm=arr.mean(),par_bras=' '.join(f'{v:.5f}' for v in arr)))
    jk=np.array([u for d,u in iter2 if d==dose]).mean(0)
    se=np.sqrt((len(jk)-1)*np.mean((jk-jk.mean())**2))
    full=sum((1 if r['regle']=='N10' else -1)*r['risque'] for r in rows if r['regle'] in ('N10','P5'))/8
    scale=NormalDist().inv_cdf(1-.025/2)
    spread.append(dict(dose=dose,delta=full,mini=jk.min(),maxi=jk.max(),sd=se,lo=full-scale*se,hi=full+scale*se))
save('allocations',alloc);save('allocation_detail',result);save('allocation_jackknife',spread)
save('dose_contrastes',dims);save('interroger_directement',null)
print('Allocations, contrastes et réajustements terminés.')
