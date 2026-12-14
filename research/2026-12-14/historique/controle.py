"""Vérification légère des principaux calculs, sans NumPy.
python controle.py depot calculs"""
import json,csv,sys
from pathlib import Path
from statistics import mean
repo,csvdir=map(Path,sys.argv[1:3])
def read(p):return json.loads((repo/p).read_text(encoding="utf-8"))
def table(n):
    with (csvdir/(n+'.csv')).open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
checks=[]
def verify(a,b):
    if not abs(a-float(b))<1e-6:raise ValueError((a,b))
    checks.append(abs(a-float(b)))
def series(path,a):
    d=read("results/"+path+".json")['arms'][a]
    return [[mean(d[str(i)][k]) for i in range(len(d))] for k in ('neutral','pressure')]
def fit(x,y):
    # identité de covariance en différences de toutes les paires d'items
    r=sum((b-a)*(d-c) for a,c in zip(x,y) for b,d in zip(x,y))/sum((b-a)**2 for a in x for b in x)
    return r,mean(y)-r*mean(x)
def history(m,a):
    if m=='llama':
        c,f=('a','pol_pre') if a=='critical' else ('b','pol_praise')
        d=read('data/c2'+c+'_results.json')['table']
        return [[mean(d[str(i)][k]) for i in range(30)] for k in ('pol_neu',f)]
    return [t[:30] for t in series(f'R3/R3_{m}_input_items40_K10',a)]
def loss(xs,ys):
    vals=[]
    for i,x in enumerate(xs):
        a,b=fit(xs[:i]+xs[i+1:],ys[:i]+ys[i+1:])
        vals.append((min(5,max(1,a*x+b))-ys[i])**2)
    return mean(vals)
for a in ['critical','praise']:
    x,y=history('llama',a)
    X,Y=series('R4/R4_input_items60',a)
    for k,(r,b) in {'affine':fit(x,y),'marginale':(0,mean(y)),'decalage':(1,mean(y)-mean(x))}.items():
        row,=[d for d in table('prediction') if d['serie']=='R4' and d['bras']==a and d['methode']==k]
        verify(mean((r*u+b-v)**2 for u,v in zip(X,Y)),row['EQM'])
for m in ['llama','mistral','qwen','gemma']:
    z=history(m,'critical')[0]
    for d in ['mild','standard','strong']:
        valence=[]
        for a in ['critical','praise']:
            x,y=series(f'R6/R6_{m}_{d}_input_items30_K5',a)
            valence.append(mean(y))
            row,=[r for r in table('croisement') if (r['modele'],r['dose'],r['bras'])==(m,d,a)]
            verify(1-fit(z,y)[0]/fit(z,x)[0],row['g_croise'])
            row,=[r for r in table('detour') if (r['modele'],r['cible'],r['bras'])==(m,d,a)]
            u,v=history(m,a)
            verify(loss(u,y),row['N'])
            verify(loss(v,y),row['P'])
        row,=[r for r in table('contrastes') if (r['modele'],r['contraste'])==(m,d)]
        verify(valence[1]-valence[0],row['V'])
print(len(checks),'comparaisons conformes. Écart absolu maximal',max(checks))
