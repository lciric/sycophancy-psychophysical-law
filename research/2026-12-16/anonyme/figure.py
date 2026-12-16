"""Figure generated only from C191 and C196 results, without external assets."""
from pathlib import Path
import csv,sys
from xml.sax.saxutils import escape
from xml.etree import ElementTree
here=Path(__file__).parent
def read(k):return list(csv.DictReader((here/k).read_text('utf8').splitlines()))
new=read('pivots.csv')
old=read('../prospectif/banques.csv')
def selected(row,model):
    return row['model']==model and row['mode'] in ('sgd','adam') and row['n']=='24' and row.get('source','train9')=='train9'
out=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="510" viewBox="0 0 1040 510" role="img" aria-labelledby="titre desc">',
     '<title id="titre">Appariement des politiques d’apprentissage avec et sans orientation</title>',
     '<desc id="desc">À catalogue fourni, les pivots retrouvent les 96 lignes de SmolLM2 et de DistilGPT2, et trois des 96 de Pythia.</desc>',
     '<rect width="1040" height="510" rx="14" fill="#f3f6f7"/>']
def text(x,y,s,size=18,color='#182d40',bold=400):
    out.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans,Arial,sans-serif" font-size="{size}" fill="{color}" font-weight="{bold}">{escape(str(s))}</text>')
text(30,46,'Retrouver l’histoire de chaque réseau',30,bold=700)
text(30,80,'Lignes exactes sur 96 par famille  ·  4 banques de 24  ·  9 mesures par réseau  ·  catalogue fourni',17)
colors=['#546179','#ac5925','#00695e','#8b8e9b']
for i,k in enumerate(['Colonnes connues','Profils et échanges','Avec pivots','Leurre et pivots']):
    text(222+i*204,130,k,17,colors[i],700)
for a,(m,name) in enumerate([('smol','SmolLM2'),('third','DistilGPT2'),('pythia','Pythia')]):
    x=[r for r in new if selected(r,m)];z=[r for r in old if selected(r,m)]
    assert len(x)==len(z)==4
    vals=[sum(int(r['correct']) for r in z)]+[sum(int(r[k]) for r in x) for k in ('initial','hits','null_hits')]
    y=188+85*a
    text(30,y+14,name,22,bold=700)
    for i,v in enumerate(vals):
        c=222+i*204
        text(c,y,v,24,colors[i],700)
        for length,fill in [(159,'#dde4e8'),(159*v/96,colors[i])]:
            out.append(f'<rect x="{c}" y="{y+10}" width="{length:.2f}" height="12" rx="2" fill="{fill}"/>')
text(30,426,'Les trois dernières colonnes utilisent des lectures anonymisées. Le leurre remélange séparément',16)
text(30,451,'les réponses de chaque question entre réseaux. Les pivots augmentent le calcul à mesures constantes.',16)
text(30,486,'C196   /   Réemploi exploratoire des mesures C194   /   Aucune attribution industrielle',15,'#486172',700)
out.append('</svg>')
svg='\n'.join(out)+'\n'
ElementTree.fromstring(svg)
path=here/'figure.svg'
if '--check' in sys.argv:assert path.read_bytes()==svg.encode('utf8')
else:path.write_bytes(svg.encode('utf8'))
