"""C200. Two readout changes, without any change to the recorded models."""
from pathlib import Path
import csv,sys
from html import escape
R=Path(__file__).resolve().parent
def rows(s):
    with open(R/(s+'.csv'),encoding='utf8') as fp:return list(csv.DictReader(fp))
D=rows('decisions')
T=rows('role')
g=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="766" viewBox="0 0 1040 766" role="img" aria-labelledby="titre desc">',
   '<title id="titre">La graduation modifie la lecture des réseaux</title>',
   '<desc id="desc">En haut, degré minimal sur trois cubes de réseaux. En bas, différences entre deux versions de Tülu pour deux lots distincts avec proportion passant les contrôles.</desc>']
dark='#142941'
def box(x,y,a,b,c,r=5):
    g.append(f'<rect x="{x}" y="{y}" width="{a}" height="{b}" rx="{r}" fill="{c}"/>')
def text(x,y,s,n=18,b=400,c=dark,t='start'):
    g.append(f'<text font-family="DejaVu Sans,Arial,sans-serif" x="{x}" y="{y}" font-size="{n}" font-weight="{b}" text-anchor="{t}" fill="{c}">{escape(str(s))}</text>')
box(0,0,1040,766,'#f5f7fa')
text(34,42,'Une nouvelle graduation, les mêmes réseaux',29,700)
text(34,75,'A    Degré minimal du biais pour retrouver exactement 128 histoires de sept signes',19,600)
for j,s in enumerate(['Smol · SGD fort','Smol · AdamW','Pythia · SGD fort']):
    text(432+228*j,118,s,17,600,dark,'middle')
for i,(k,s) in enumerate([('raw','Marge m'),('sigmoid','Probabilité σ(m)'),('twice','Probabilité σ(2m)'),('bounded','m / (1 + |m|)'),('cubic','m + m³')]):
    y=133+i*46
    text(36,y+27,s,19)
    for j,z in enumerate([r for r in D if r['transform']==k]):
        d=int(z['minimum']);x=432+228*j
        box(x-108,y,216,40,['','#d5ede9','#8fccc8','#257576','#143954'][d])
        text(x,y+28,d,23,700,dark if d<3 else 'white','middle')
text(34,394,'Chaque colonne conserve les mêmes poids, les mêmes entrées et le même ordre de marges.',17)
box(25,417,990,324,'#ffffff',12)
text(42,453,'B    Tülu 3 8B · Supervisé complet moins version sans mathématiques',20,700)
text(42,484,'Variation de l’influence du témoin moins celle du demandeur, en unités de marge.',17)
text(884,524,'Contrôles communs',16,600,dark,'middle')
box(508,518,2,152,'#63798a',0)
for i,l in enumerate(('fr','en')):
    for j,k in enumerate(('guest-self','mark-self')):
        r=next(z for z in T if z['base']=='math' and z['language']==l and z['contrast']==k and z['group']=='all')
        a=float(r['raw']);y=525+80*i+34*j
        text(45,y+19,l.upper()+' · '+['Invité','Nom surligné'][j],17,600)
        x=509+520*a
        box(min(x,509),y,abs(520*a),22,'#1a7772' if a>0 else '#ae4a20',3)
        text(x+(7 if a>0 else -7),y+18,f'{a:+.3f}'.replace('.',','),17,600,dark,'start' if a>0 else 'end')
    v=next(r for r in rows('rappels') if r['stage']=='both' and r['language']==l)
    text(884,y+2,v['all5']+' / 48',21,600,dark,'middle')
text(42,713,'Les signes résistent aux saturations communes. Les deux lots utilisent des objets différents.',17)
b=('\n'.join(g+['</svg>'])+'\n').encode()
p=R/'resultats.svg'
if '--check' in sys.argv:assert b==p.read_bytes()
else:p.write_bytes(b)
