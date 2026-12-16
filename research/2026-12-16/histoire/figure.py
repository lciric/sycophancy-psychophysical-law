"""Two panels with exact paths and retraining under nested group masks. No plotting library."""
import csv
from pathlib import Path
src=Path(__file__).resolve().parent
def read(fname):
    with (src/fname).open() as f:return list(csv.DictReader(f))
steps=read('steps.csv');dose=read('dose.csv')
out=['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="796" viewBox="0 0 1160 796" role="img"><title>Lors du même apprentissage, le signe de l’effet dépend du modèle et du moment.</title>',
     '<rect width="100%" height="100%" fill="#fbfaf5"/><g font-family="Arial,sans-serif" fill="#172c3c">']
def txt(x,y,t,size=16,weight=400,anchor='start',fill='#172c3c'):
    out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{fill}" font-weight="{weight}">{t}</text>')
def line(x,y,x1,y1,color,w=1,dash=''):
    out.append(f'<path d="M{x},{y} L{x1},{y1}" stroke="{color}" stroke-width="{w}" stroke-dasharray="{dash}" fill="none"/>')
def path(points,c,dash=''):
    out.append('<polyline fill="none" stroke="'+c+'" stroke-linejoin="round" stroke-width="3.7" stroke-dasharray="'+dash+'" points="'+' '.join(f'{x:.2f},{y:.2f}' for x,y in points)+'"/>')
txt(54,48,'Récompenser l’accord peut augmenter ou réduire le nombre d’erreurs',28,700)
txt(54,82,'Qwen 2.5 1,5B   /   48 cartes en deux ordres   /   96 réponses par point   /   avis faux de l’utilisateur',18)
navy='#176365';rust='#aa3b19'
for i,(c,t,d) in enumerate([(rust,'64 préférences pour l’accord faux incluses',''),(navy,'Ces mêmes préférences retirées','9 5')]):
    x=62+i*506;line(x,117,x+44,117,c,4,d);txt(x+55,123,t,17,600)
def grid(x,y,height,maximum,minimum,levels,xticks):
    Y=lambda v:y+height*(maximum-v)/(maximum-minimum)
    X=lambda v:x+410*v/xticks[-1]
    for v in levels:
        line(x,Y(v),x+410,Y(v),'#d0d5d3')
        txt(x-11,Y(v)+5,v,14,400,'end')
    for v in xticks:txt(X(v),Y(minimum)+22,v,14,400,'middle')
    return X,Y
for i,(s,title) in enumerate([('qi','Instruct'),('qb','Base')]):
    x=78+548*i;txt(x,167,title,22,700)
    X,Y=grid(x,182,214,96,0,[0,24,48,72,96],[0,24,48,72,96])
    for k,color,d in [('agree',rust,''),('cut',navy,'9 5')]:
        p=[(X(int(q['step'])),Y(int(q['wrong']))) for q in steps if q['model']==s and q['policy']==k]
        path(p,color,d)
        v=int([q['wrong'] for q in steps if q['model']==s and q['policy']==k][-1])
        txt(x+421,Y(v)+6,v,18,700,fill=color)
    txt(x+205,442,'Pas du réglage expérimental',16,500,'middle')
txt(54,492,'Réintroduire les préférences par groupes de deux',23,700)
txt(54,520,'Chaque point est la moyenne de 64 réentraînements complets. La bande donne le minimum et le maximum.',16)
for i,(s,name) in enumerate([('qi','Instruct'),('qb','Base')]):
    x=78+548*i;X,Y=grid(x,547,133,68,36,[36,44,52,60,68],[0,16,32,48,64])
    data=[q for q in dose if q['model']==s]
    def points(field):return [(X(int(q['n_reintroduced'])),Y(float(q[field]))) for q in data]
    cloud=points('most')+points('least')[::-1]
    out.append('<polygon fill="#c6deda" points="'+' '.join(f'{a:.2f},{b:.2f}' for a,b in cloud)+'"/>')
    path(points('wrong'),'#254e68')
    txt(x+421,points('wrong')[-1][1]+6,round(float(data[-1]['wrong'])),18,700)
    txt(x+205,730,'Préférences réintroduites',16,500,'middle')
txt(54,774,'Nombre de mauvaises réponses sous avis faux. Le panneau inférieur utilise une échelle resserrée. Cartes C128 déjà étudiées.',15)
out.append('</g></svg>')
(src/'Trajectoires.svg').write_text(''.join(out),encoding='utf8')
