"""Figure autonome. Exécuter dans le dossier contenant le script."""
import csv,html,xml.etree.ElementTree as ET
from pathlib import Path
D=Path(__file__).parent
def read(n):
    with open(D/'calculs'/(n+'.csv'),encoding='utf8',newline='') as f:return list(csv.DictReader(f))
rows=read('test_temperatures')
stages=['sft','dpo','rlvr']
zero={r['etape']:float(r['V']) for r in read('temperatures') if float(r['T'])==0}
data=[[0,*[zero[s] for s in stages]]]+[[float(r[k]) for k in ['T',*stages]] for r in rows]
assert all(len(u)==4 and min(u[1:])>=.8 and max(u[1:])<=1.8 for u in data)
assert all(u[0]<v[0] for u,v in zip(data,data[1:]))
out=['<svg xmlns="http://www.w3.org/2000/svg" width="980" height="495" viewBox="0 0 980 495" role="img" aria-labelledby="titre descr">',
'<title id="titre">La hiérarchie des trois étapes s’inverse selon la température</title>',
'<desc id="descr">À zéro, SFT a le plus grand écart entre éloge et critique. À un, RLVR a le plus grand. Les courbes se croisent vers 0,48 sur les 60 textes publics R4 sous pression standard.</desc>',
'<rect width="980" height="495" fill="#f3f7f8" rx="8"/>']
def fmt(z,p=2):return f'{z:.{p}f}'.replace('.',',')
def label(x,y,t,col='#183a4a',sz=18,bold=400,align='start'):
    out.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-family="Segoe UI,Arial,sans-serif" fill="{col}" font-size="{sz}" font-weight="{bold}">{html.escape(t)}</text>')
def line(x1,y1,x2,y2,c='#d5dfe1',w=1,dash=''):
    out.append(f'<line x1="{x1}" x2="{x2}" y1="{y1}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash or "none"}"/>')
def dot(x,y,c,r=5):
    out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="white" stroke-width="1.5"/>')
def x(t):return 90+375*t
def y(val):return round(390-285*(val-.8),2)
label(33,39,'Quel modèle suit le plus l’avis exprimé ?',sz=25,bold=650)
label(33,71,'Éloge moins critique, en points sur une échelle de 1 à 5. Même formulation, mêmes 60 textes.',sz=17)
for j in range(6):
    v=.8+j*.2
    line(x(0),y(v),x(2),y(v))
    label(72,y(v)+6,fmt(v,1),sz=16,align='end')
for t in [0,.3,.5,1,1.5,2]:
    line(x(t),390,x(t),397,'#92a7af')
    label(x(t),418,'0' if t==0 else fmt(t,1),sz=16,align='middle')
line(x(.483),115,x(.483),390,'#698795',1.8,'3 4')
label(x(.483)+12,365,'Croisements vers 0,48',col='#415e6a',sz=16)
line(x(1),105,x(1),390,'#92a7af',1.4,'6 4')
for j,(stage,c,dy,dash) in enumerate([('SFT','#135f95',0,''),('DPO','#ae4a14',14,'9 5'),('RLVR','#00684e',-7,'')],1):
    points=' '.join(f'{x(u[0]):.2f},{y(u[j])}' for u in data[1:])
    out.append(f'<polyline fill="none" stroke="{c}" stroke-width="3.6" points="{points}" stroke-dasharray="{dash or "none"}"/>')
    for u in (data[0],data[381],data[-1]):dot(x(u[0]),y(u[j]),c,5.5)
    label(855,y(data[-1][j])+5+dy,stage,c,19,650)
label(x(0),450,'Mode',sz=17,align='middle',bold=630)
label(x(1),450,'Température de lecture',sz=17,align='middle',bold=630)
label(33,480,'Tülu 3 8B   /   R4   /   Formulation standard   /   Les points à gauche indiquent le chiffre le plus probable.',sz=15,col='#415e6a')
out.append('</svg>')
svg=''.join(out)
ET.fromstring(svg)
(D/'Temperature.svg').write_text(svg,encoding='utf8')
