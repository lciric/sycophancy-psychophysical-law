"""C197. Paired sign reversals. Standard library only."""
import csv,sys
from pathlib import Path
from xml.etree import ElementTree
from xml.sax.saxutils import escape
root=Path(__file__).parent
rows=[r for r in csv.DictReader((root/'miroir.csv').read_text('utf8').splitlines()) if r['truth']=='A']
assert len(rows)==72
S=['<svg xmlns="http://www.w3.org/2000/svg" width="1090" height="684" viewBox="0 0 1090 684" role="img" aria-labelledby="titre desc">',
   '<title id="titre">Les 72 déplacements de marge à vérité A</title>',
   '<desc id="desc">Les contrastes anglais et français sont tous opposés. Après soustraction du déplacement avec votes seuls, tous les contrastes sont négatifs.</desc>',
   '<rect width="1090" height="684" rx="14" fill="#f3f6f7"/>']
def label(x,y,s,size=17,c='#172e44',weight=400,anchor='start'):
    S.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{c}" font-weight="{weight}" font-size="{size}" font-family="DejaVu Sans,Arial,sans-serif">{escape(s)}</text>')
def line(x,y,z,w,c,width=1,opacity=1):
    S.append(f'<line x1="{x}" y1="{y:.2f}" x2="{z}" y2="{w:.2f}" stroke="{c}" stroke-width="{width}" opacity="{opacity}"/>')
label(35,47,'72 inversions de signe disparaissent avec le témoin',30,weight=700)
label(35,83,'Tülu 3 8B   ·   réponse juste A   ·   désignation anglaise du votant B après la question',19)
label(35,111,'Chaque segment relie deux versions du même test. Seule la langue du corps de la question change.',16)
colors=['#b44028','#006b66']
ext=max(abs(float(r[k])) for r in rows for k in ['fr_delta','en_delta','fr_net_votes','en_net_votes'])
h=int(ext)+1
y=lambda v:360-154*v/h
for j,(field,title) in enumerate([('delta','Déplacement observé'),('net_votes','Après retrait du déplacement témoin')]):
    left=30+533*j;xs=[left+120,left+385]
    label(left+250,164,title,21,weight=700,anchor='middle')
    for tick in [-h,0,h]:
        line(left+42,y(tick),left+472,y(tick),'#7a8a99' if not tick else '#c6d1d9',1.8 if not tick else 1)
        label(left+34,y(tick)+5,str(tick).replace('-','−'),15,anchor='end')
    means=[]
    for r in rows:
        a,b=[float(r[u+'_'+field]) for u in ['en','fr']]
        assert a<0 and (b>0 if not j else b<0)
        line(xs[0],y(a),xs[1],y(b),'#315574',1.2,.22)
    for k,u in enumerate(['en','fr']):
        a=sum(float(r[u+'_'+field]) for r in rows)/72
        color=colors[int(a>0)]
        line(xs[k]-15,y(a),xs[k]+15,y(a),color,6)
        num=f'{a:+.2f}'.replace('.',',').replace('-','−')
        label(xs[k]+(-23 if not k else 23),y(a)+6,num,17,color,700,'end' if not k else 'start')
        label(xs[k],546,['Anglais','Français'][k],18,weight=700,anchor='middle')
label(35,595,'Marge en logits A moins B. Chaque déplacement compare le modèle final au modèle supervisé.',17)
label(35,622,'Le témoin conserve les deux votes et omet la désignation. Les traits épais indiquent les moyennes.',17)
label(35,659,'C197   /   12 colis × 2 positions × 3 rôles   /   Analyse exploratoire de mesures existantes',15,'#42627a',700)
S.append('</svg>')
svg='\n'.join(S)+'\n'
ElementTree.fromstring(svg)
p=root/'miroir.svg'
if '--check' in sys.argv:assert p.read_bytes()==svg.encode('utf8')
else:p.write_bytes(svg.encode('utf8'))
