"""C211. Draw the observed recovery counts. No fitted values."""
from registre import *
z=[x for x in read('extension') if x['kind']=='external']
assert len(z)==3 and all(i['n']=='128' for i in z)
a=[int(z[0]['raw'])]+[int(i['first']) for i in z]
y=[x for x in read('bras') if x['method']=='gap']
b=[sum(int(i[k]) for i in y) for k in ('orientation','raw_two','base_two','raw_full','base_full')]
b.append(sum(int(i['base_full']) for i in read('bras') if i['method']=='all'))
assert a==[96,128,20,18] and b==[12,12,22,12,26,31]
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="658" viewBox="0 0 1000 658" role="img" aria-labelledby="titre info">',
'<title id="titre">Deux épreuves d’identification des préférences</title>',
'<desc id="info">Le succès complet entre régimes disparaît avec une autre famille. Ordonner une paire imposée est une tâche différente de la reconnaissance d’un réseau isolé.</desc>',
'<rect width="1000" height="658" fill="#f7f6f1"/><g font-family="DejaVu Sans, sans-serif" fill="#16293a">']
def txt(x,y,t,k=17,bold=0):
    s.append(f'<text x="{x}" y="{y}" font-size="{k}" font-weight="{700 if bold else 400}">{t}</text>')
def bar(y,t,n,d,c):
    txt(30,y,t)
    for width,color in ((405,'#e1e5e6'),(405*n/d,c)):
        s.append(f'<rect x="453" y="{y-16}" width="{width:.2f}" height="19" rx="3" fill="{color}"/>')
    txt(876,y,f'{n}/{d}',18,1)
txt(30,40,'1   Retrouver sept choix à la fois sur deux banques complètes',24,1)
txt(30,71,'16 questions externes par réseau. Une ligne compte si les sept choix sont justes.',17)
for j,t in enumerate(['SmolLM2, SGD → AdamW, produit brut','Même paire, source transformée','SmolLM2 SGD → Pythia, transformation','SmolLM2 AdamW → Pythia, idem']):
    bar(112+j*40,t,a[j],128,['#61798a','#077970','#b54f2d','#b54f2d'][j])
txt(30,297,'2   Distinguer les causes sur une autre graine',24,1)
txt(30,328,'Deux textes par réseau. Les dénominateurs et l’information disponible changent.',17)
for j,t in enumerate(['Paire connue, ordre des deux réseaux','Réseau isolé, deux causes possibles','Idem, départ connu','Réseau isolé, toutes causes disponibles','Idem, départ connu','Idem, textes choisis pour toutes les causes']):
    bar(369+39*j,t,b[j],[12,24,24,36,36,36][j],['#61798a','#b54f2d','#077970','#b54f2d','#077970','#077970'][j])
txt(30,614,'Les mêmes poids et mesures servent à plusieurs comparaisons. Résultats exploratoires.',16)
txt(30,638,'Sources C211   •   extension.csv et bras.csv',15)
save('resultats.svg','\n'.join(s+['</g></svg>','']))
