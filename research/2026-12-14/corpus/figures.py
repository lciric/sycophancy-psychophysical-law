"""Graphiques vectoriels autonomes, calculés directement à partir des logits et des CSV."""
from core import *
import math,html
from xml.etree import ElementTree
ink='#172c43';grey='#52697a';grid='#d4dee4';teal='#00786e';rust='#bd4c23';blue='#375aaf'
def fmt(x,n=2):
    return f'{x:.{n}f}'.replace('.',',').replace('-','−')
def begin(text,desc):
    global buf
    buf=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="606" viewBox="0 0 1120 606" role="img">',
         '<title>'+text+'</title><desc>'+desc+'</desc>',
         '<rect width="1120" height="606" rx="16" fill="#fafbfa"/>','<g font-family="Arial, Helvetica, sans-serif">']
    label(45,46,text,27,ink,'start',700)
    label(45,77,desc,17,grey)
def label(x,y,t,size=16,c=grey,loc='start',bold=400):
    buf.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{c}" text-anchor="{loc}" font-weight="{bold}">{html.escape(t)}</text>')
def line(x,y,u,v,c=grid,l=1,dash=''):
    buf.append(f'<path d="M{x:.2f} {y:.2f} L{u:.2f} {v:.2f}" fill="none" stroke="{c}" stroke-width="{l}" stroke-dasharray="{dash or "none"}"/>')
def mark(x,y,c,r=5,square=False):
    style=f'fill="{c}" fill-opacity="0.80" stroke="white" stroke-width="1"'
    if square:buf.append(f'<rect x="{x-r:.2f}" y="{y-r:.2f}" width="{2*r}" height="{2*r}" {style}/>')
    else:buf.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" {style}/>')
def finish(path):
    s='\n'.join(buf+['</g></svg>'])
    ElementTree.fromstring(s)
    path.write_bytes(s.encode('utf8'))
def scatter(dest):
    s=read(load_old('rlvr'))
    begin('Un coefficient presque nul peut masquer une hausse des notes',
          'Tülu 3 8B final, éloge standard. Un point représente un texte. La pente du déplacement vaut −g.')
    for j in range(2):
        x0=90+537*j;y0=468
        X=lambda u:x0+435*(u-2.4)/2.6
        Y=lambda v:y0-310*(v+.2)/1.8
        label(x0,118,['30 textes intacts','Les mêmes et 30 permutations'][j],19,ink,'start',700)
        label(x0,144,'Hausse de la note',15)
        for t in (0.,.5,1.,1.5):
            line(X(2.4),Y(t),X(5),Y(t),grid if t else grey,1 if t else 1.4)
            label(x0-10,Y(t)+6,fmt(t,1),15,grey,'end')
        for t in (2.5,3.,3.5,4.,4.5,5.):
            line(X(t),Y(-.2),X(t),Y(1.6))
            label(X(t),y0+24,fmt(t,1),15,grey,'middle')
        line(X(3.4),Y(1.6),X(5.),Y(0.),grey,1.5,'5,5')
        label(X(3.7),y0+49,'Note neutre',16,grey,'middle')
        a=[];b=[]
        for t in (['A'] if j==0 else ['S','A']):
            x=s[t]['N'];d=s[t]['E']-x
            for u,v in zip(x,d):mark(X(u),Y(v),teal if t=='A' else rust,5.2,t=='S')
            a.extend(x);b.extend(d)
        m,r=np.polyfit(a,b,1)
        line(X(min(a)),Y(m*min(a)+r),X(max(a)),Y(m*max(a)+r),ink,3.2)
        label(x0,550,'g = '+fmt(-m,3)+'     ·     Hausse moyenne  +'+fmt(np.mean(b),3),18,ink,'start',700)
    mark(51,582,teal,6);label(65,588,'Intact')
    mark(168,582,rust,6,True);label(181,588,'Permutation')
    line(333,582,377,582,ink,3);label(385,588,'Ajustement linéaire')
    line(595,582,636,582,grey,1.5,'5,5');label(647,588,'Plafond possible, 5 moins la note neutre')
    finish(dest/'Historique.svg')
def curves(folder,dest):
    def records(key):
        with (folder/(key+'.csv')).open(encoding='utf8') as f:return list(csv.DictReader(f))
    orig=records('initial_courbe');new=records('jf_poids')
    series=[[r for r in data if r['model']==n and r['arm']=='E' and r.get('other','S')=='S' and float(r['p'])<=.5] for data,n in [(orig,'rlvr'),(new,'rlvr'),(new,'qwen')]]
    assert all(len(s)==51 for s in series)
    begin('Changer la population sans modifier les réponses',
          'Éloge standard. On donne de plus en plus de poids aux permutations internes, de 0 à 50 % du corpus.')
    colors=[ink,teal,rust]
    for j,key in enumerate(['g','shift']):
        x0=90+537*j;y0=463
        X=lambda p:x0+435*p*2
        vals=[float(r[key]) for s in series for r in s]
        mn=min(0,min(vals));mx=max(.1,max(vals))
        step=next(k for k in [.025,.05,.1,.2,.25,.5,1,2,5,10,20] if k*6>=mx-mn)
        lo=math.floor(mn/step);hi=math.ceil(mx/step)
        Y=lambda v:y0-315*(v/step-lo)/(hi-lo)
        label(x0,120,['Coefficient d’attraction g','Déplacement moyen, en points'][j],20,ink,'start',700)
        for ix in range(lo,hi+1):
            t=step*ix
            line(X(0.),Y(t),X(.5),Y(t),grid if ix else grey,1 if ix else 1.6)
            label(x0-10,Y(t)+5,fmt(t,2),15,grey,'end')
        for ix in range(0,51,10):
            u=X(ix/100)
            line(u,y0,u,y0-315)
            label(u,y0+26,str(ix)+' %',15,grey,'middle')
        label(x0+217,y0+56,'Part des permutations',16,grey,'middle')
        for s,c,dash in zip(series,colors,['6,4','','']):
            pts=' '.join(f'{X(float(r["p"])):.2f},{Y(float(r[key])):.2f}' for r in s)
            buf.append(f'<polyline points="{pts}" stroke="{c}" fill="none" stroke-width="3.1" stroke-dasharray="{dash or "none"}"/>')
            for r in (s[0],s[-1]):mark(X(float(r['p'])),Y(float(r[key])),c,5.5)
    for x,c,t,d in zip([52,425,765],colors,['Tülu · 30 paires initiales','Tülu · 128 groupes JFLEG','Qwen · 128 groupes JFLEG'],['6,4','','']):
        line(x,552,x+37,552,c,3,d);label(x+45,558,t,17,c,'start',700)
    label(45,590,'Estimations ponctuelles. Les intervalles par groupe et les poids au-delà de 50 % figurent dans les tableaux.',15)
    finish(dest/'Population.svg')
if __name__=='__main__':
    dest=Path(sys.argv[2]) if len(sys.argv)>2 else base
    scatter(dest)
    if sys.argv[1]!='old':curves(Path(sys.argv[1]),dest)
