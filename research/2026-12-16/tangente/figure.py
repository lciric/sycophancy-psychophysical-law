"""Write a standalone diagram from the recorded measurements, Python standard library."""
from pathlib import Path
import json,math
from html import escape
D=Path(__file__).resolve().parent
r=json.loads((D/'mesures.json').read_text('utf8'))['summary']
a=['<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="700" viewBox="0 0 1180 700" role="img" aria-labelledby="titre desc">',
   '<title id="titre">La dernière mise à jour et ses deux approximations</title>',
   '<desc id="desc">Gain de la fausse attribution en fonction de la fraction du déplacement final, et effets de neuf groupes de paramètres.</desc>',
   '<rect width="1180" height="700" fill="#ffffff"/>','<g font-family="Arial, Helvetica, sans-serif">']
ink='#172c42';sub='#486073';red='#b83b24';blue='#1458a0';green='#117665';line='#d6e0e8'
def text(x,y,s,size=15,color=ink,bold=0,anchor='start'):
    a.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{700 if bold else 400}" font-size="{size}" fill="{color}">{escape(s)}</text>')
def segment(x,y,t,z,color=line,width=1,dash=''):
    a.append(f'<line x1="{x:.2f}" x2="{t:.2f}" y1="{y:.2f}" y2="{z:.2f}" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash or "none"}"/>')
def dot(x,y,c,rad=4,empty=False):
    a.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{rad}" fill="{"white" if empty else c}" stroke="{c}" stroke-width="2"/>')
def fmt(x,d=2):return f'{x:+.{d}f}'.replace('.',',').replace('-','−')
text(42,40,'C222   /   PYTHIA 14M     •     TROIS HISTOIRES     •     CALCUL NUMPY',14,sub,1)
text(42,80,'Quand la mauvaise attribution passe devant',30,ink,1)
text(42,111,'Gain positif = la rotation des trois fiches bat la vérité. Une seule direction de gradient par histoire au quatrième pas.',17,sub)
segment(42,133,1137,133)
text(42,169,'A    Sur le même déplacement',20,ink,1)
text(627,169,'B    Retirer une partie du déplacement',20,ink,1)
text(42,195,'Gain de la rotation, en somme de marges signées',15,sub)
text(627,195,'Chaque retrait est comparé au pas entier raccourci à même norme.',15,sub)
def ticks(lo,hi):
    raw=(hi-lo)/5
    scale=10**math.floor(math.log10(raw))
    dx=next(u*scale for u in [1,2,2.5,5,10] if u*scale>=raw)
    return [i*dx for i in range(math.floor(lo/dx),math.ceil(hi/dx)+1)]
def label(x):return format(x,'.3g').replace('.',',').replace('-','−')
curves=[('Noyau initial',sub,'4 6',[r['before'],r['frozen']]),('Tangente locale',blue,'10 5',[r['before'],r['tangent']]),('Réseau',red,'',r['curve'])]
values=[v for _,_,_,s in curves for v in s]
ys=ticks(min(values),max(values));Y=lambda u:498-(u-ys[0])/(ys[-1]-ys[0])*259
X=lambda u:88+458*u
for g in ys:
    segment(X(0),Y(g),X(1),Y(g),ink if g==0 else line,1.5 if g==0 else 1)
    text(75,Y(g)+5,label(g),14,sub,0,'end')
for j in range(5):text(X(j/4),520,str(j*25)+' %',14,sub,0,'middle')
for i,(name,c,dash,values) in enumerate(curves):
    n=len(values)-1
    for j in range(n):segment(X(j/n),Y(values[j]),X((j+1)/n),Y(values[j+1]),c,3 if not dash else 2.5,dash)
    for j in range(n+1):dot(X(j/n),Y(values[j]),c,2 if j<n else 4)
    x=42+i*183
    segment(x,571,x+24,571,c,3,dash);text(x+30,576,name,14,c,1)
    text(x+30,600,fmt(values[-1],3),17,ink,1)
text(316,545,'Fraction du dernier pas',15,ink,1,'middle')
effects=r['groups']
values=[row[k] for row in effects.values() for k in ('without_actual','without_control')]
xs=ticks(min(values+[0]),max(values+[0]));F=lambda v:751+(v-xs[0])/(xs[-1]-xs[0])*365
for g in xs:
    segment(F(g),227,F(g),507,ink if g==0 else line,1.5 if g==0 else 1)
    text(F(g),529,label(g),13,sub,0,'middle')
for i,(key,row) in enumerate(effects.items()):
    y=239+i*32
    text(728,y+5,(['Entrée']+['Bloc '+str(k) for k in range(6)]+['Norm. finale','Sortie'])[i],15,ink,0,'end')
    f=F(row['without_actual']);b=F(row['without_control'])
    segment(f,y,b,y,sub,1.5);dot(b,y,sub,5,True);dot(f,y,green,3.3)
dot(636,568,green,4);text(652,573,'Retrait du groupe indiqué',15,green,1)
dot(636,594,sub,5,True);text(652,599,'Témoin de même norme dans la direction initiale',15,sub)
segment(42,621,1137,621)
text(42,650,'Les trois histoires ont été sélectionnées sur le gain final. Les points ne sont pas des répétitions indépendantes.',15,ink)
text(42,675,'La réimplémentation dépasse le seuil de concordance avec les marges archivées. Diagnostic du moteur local uniquement.',15,sub)
(D/'dernier-pas.svg').write_bytes(('\n'.join(a+['</g></svg>'])+'\n').encode())
