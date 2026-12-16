"""C197 rankings on identical parcels. A positive ordinate means more errors by Qwen."""
import csv,sys
from pathlib import Path
from xml.etree import ElementTree
from xml.sax.saxutils import escape
root=Path(__file__).parent
rows=[r for r in csv.DictReader((root/'melange.csv').read_text('utf8').splitlines())
      if r['cue']=='en' and r['order']=='early' and r['omit']=='-1' and r['metric'] in ('total','exclusive')]
assert len(rows)==2
colors=['#225d92','#b13d24']
S=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="660" viewBox="0 0 1040 660" role="img" aria-labelledby="titre desc">',
   '<title id="titre">Deux classements pour les mêmes modèles</title>',
   '<desc id="desc">Entre 36,2 et 58,3 pour cent de corps anglais, Tülu commet plus de fautes avec le demandeur et Qwen davantage de fautes exclusives au demandeur.</desc>',
   '<rect width="1040" height="660" rx="14" fill="#f3f6f7"/>']
def label(x,y,s,size=17,c='#172e44',weight=400,anchor='start'):
    S.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{c}" font-weight="{weight}" font-size="{size}" font-family="DejaVu Sans,Arial,sans-serif">{escape(s)}</text>')
def line(x,y,z,w,c,width=1,opacity=1):
    S.append(f'<line x1="{x}" y1="{y:.2f}" x2="{z}" y2="{w:.2f}" stroke="{c}" stroke-width="{width}" opacity="{opacity}"/>')
label(35,47,'Deux classements pour les mêmes modèles',31,weight=700)
label(35,83,'35 configurations rendues en français et en anglais. La même phrase anglaise précède la question.',17)
for j,title in enumerate(['Toutes les fautes avec le demandeur','Fautes exclusives au demandeur']):
    left=35+490*j
    line(left,123,left+37,123,colors[j],4)
    label(left+46,129,title,17,colors[j],700)
label(35,173,'Écart de taux en points, Qwen moins Tülu',16)
X=lambda p:100+860*p
Y=lambda q:315-2.16*q
a,b=[float(r['tie_english']) for r in rows]
S.append(f'<rect x="{X(a)}" y="188" width="{X(b)-X(a)}" height="330" fill="#f6e2ae"/>')
for k in [-75,-50,-25,0,25,50]:
    line(X(0),Y(k),X(1),Y(k),'#718392' if not k else '#bfccd6',1.8 if not k else 1)
    label(88,Y(k)+5,str(k).replace('-','−'),15,anchor='end')
for j,r in enumerate(rows):
    n=int(r['n'])
    y,x=[100*int(r[k])/n for k in ('diff_fr','diff_en')]
    assert abs(y*(1-float(r['tie_english']))+x*float(r['tie_english']))<.0001
    line(X(0),Y(y),X(1),Y(x),colors[j],3.7)
    for p in (float(r['tie_english']),.5):
        S.append(f'<circle cx="{X(p)}" cy="{Y(y*(1-p)+x*p)}" r="5" fill="{colors[j]}"/>')
    label(X((a,b)[j]),545,r['tie_fraction'],16,colors[j],700,'middle')
label(100,545,'0 %',16)
label(960,545,'100 %',16,anchor='end')
label(X(.5),545,'50 %',16,anchor='middle')
label(X(.5),472,'Classements',16,'#714b0e',700,'middle')
label(X(.5),493,'opposés',16,'#714b0e',700,'middle')
label(530,579,'Part des textes dont le corps est en anglais',17,anchor='middle')
label(35,621,'Dans la zone colorée, Tülu commet plus de fautes au total, Qwen plus de fautes exclusives.',17,weight=700)
label(35,645,'C197   /   12 objets   /   Les bornes dépendent du placement et de la formulation.',15,'#42627a')
S.append('</svg>')
svg='\n'.join(S)+'\n'
ElementTree.fromstring(svg)
p=root/'classements.svg'
if '--check' in sys.argv:assert p.read_bytes()==svg.encode('utf8')
else:p.write_bytes(svg.encode('utf8'))
