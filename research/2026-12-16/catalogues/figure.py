"""C198. A theorem and its empirical stress test have different targets."""
import csv,sys
from pathlib import Path
from xml.sax.saxutils import escape
from xml.etree import ElementTree
R=Path(__file__).parent
rows=[z for z in csv.DictReader((R/'essai.csv').read_text('utf8').splitlines()) if z['selected']=='0']
S=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="685" viewBox="0 0 1120 685" role="img" aria-labelledby="titre exp">',
'<title id="titre">Identifier une liste de préférences, du cas affine aux réseaux ajustés</title>',
'<desc id="exp">À gauche, limite théorique entre identification et ambiguïté. À droite, récupération exacte sur des réseaux mesurés et échec de la tentative de réparation.</desc>',
'<rect width="1120" height="685" fill="#f3f6f7" rx="15"/>']
def label(x,y,s,size=17,c='#172e44',weight=400,anchor='start'):
    S.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{c}" font-weight="{weight}" font-size="{size}" font-family="DejaVu Sans,Arial,sans-serif">{escape(s)}</text>')
def line(x,y,z,w,c='#b2c2cb',width=1):
    S.append(f'<line x1="{x}" y1="{y:.2f}" x2="{z}" y2="{w:.2f}" stroke="{c}" stroke-width="{width}"/>')
teal='#076b62';tan='#ab422b'
label(34,53,'Retrouver les préférences malgré une liste inexacte',32,weight=700)
label(35,91,'Une limite d’identification et un test de reconstruction sur des réseaux ajustés',20)
line(35,117,1085,117)
label(35,158,'Modèle affine exact',23,weight=700)
label(35,189,'Proportions limites sur des catalogues optimaux',16)
label(35,232,'Lignes remplacées',16,weight=700)
S.append('<path d="M92 254 L472 254 L472 512 L92 512 Z" fill="#f4dfd6"/>')
S.append('<path d="M92 254 L472 512 L92 512 Z" fill="#c6e7dc"/>')
for j in range(6):
    x=92+76*j;y=512-51.6*j
    line(x,254,x,512,'#f3f6f7');line(92,y,472,y,'#f3f6f7')
    label(81,y+5,str(5*j)+' %',15,anchor='end')
    label(x,536,str(10*j)+' %',15,anchor='middle')
line(92,254,472,512,'#172e44',2)
label(345,290,'Ambiguïté ou',16,tan,700,'middle')
label(345,311,'perte de rang',16,tan,700,'middle')
label(206,443,'Identification',16,teal,700,'middle')
label(206,464,'possible',16,teal,700,'middle')
label(282,568,'Lignes manquantes',17,weight=700,anchor='middle')
line(525,144,525,575)
label(551,158,'Réseaux ajustés, liste intacte',23,weight=700)
label(551,189,'Banques exactes avec les pivots de C196',16)
for j,(name,m,mode) in enumerate([('SmolLM2 · descente forte','smol','strong'),('SmolLM2 · AdamW','smol','adam'),('Pythia · descente forte','pythia','strong')]):
    y=229+103*j
    label(551,y,name,17,weight=700)
    for k,n in enumerate([24,36]):
        U=[z for z in rows if z['model']==m and z['mode']==mode and int(z['n'])==n and z['kind']=='intact']
        assert len(U)==31
        hits=sum(z['hits']==z['n'] for z in U)
        label(551,y+30+27*k,f'{n} lignes',15)
        for t in range(31):
            S.append(f'<rect x="{635+12*t}" y="{y+17+27*k}" width="10" height="15" rx="2" fill="{teal if t<hits else "#cfdce1"}"/>')
        label(1019,y+30+27*k,str(hits)+'/31',16,weight=700)
label(551,554,'Les sous-listes se recouvrent. Les 16 marges sont',16)
label(551,576,'mesurées sur des textes distincts de l’entraînement.',16)
line(35,597,1085,597)
hits=sum(z['kind']=='bit' and z['repair_hits']==z['n'] for z in rows)
n=sum(z['kind']=='bit' for z in rows)
label(35,630,f'Après altération d’un bit, la réparation initiale retrouve {hits} banque entière sur {n}.',21,tan,700)
label(35,660,'C198   /   Les hypothèses affines sont essentielles. Aucun historique industriel n’est identifié.',16)
S.append('</svg>')
svg=('\n'.join(S)+'\n').encode()
ElementTree.fromstring(svg)
if '--check' in sys.argv:assert (R/'limite.svg').read_bytes()==svg
else:(R/'limite.svg').write_bytes(svg)
