"""Static, self-contained forest plots, created from published tables only."""
from pathlib import Path
import math,csv,sys
from html import escape
import xml.etree.ElementTree as ET
def get(path,file,**kw):
    with (path/(file+'.csv')).open(encoding='utf8') as stream:
        [row]=[r for r in csv.DictReader(stream) if all(r[k]==v for k,v in kw.items())]
    return row
def entry(label,row,k,series=0):
    return label,*[float(row[k+s]) for s in ('','_lo','_hi')],series
def fmt(x,n=3):
    return f'{x:+.{n}f}'.replace('.',',').replace('-','−') if abs(x)>=.5*10**(-n) else '0'
def forest(dest,title,sub,sets,foot,scale=None):
    flat=[q for _,grp in sets for q in grp]
    extent=max(abs(v) for row in flat for v in row[1:4])
    dx=next(k for k in (.025,.05,.1,.15,.2,.25,.3,.4,.5,.75,1,1.25,1.5,2) if 3*k>extent*1.03)
    if scale:dx=scale
    assert 3*dx>=extent
    ink='#172c3b';soft='#455e6b';grid='#d9e3e7';colors=['#067566','#ab4720','#345693']
    width=1120;height=186+len(flat)*45+len(sets)*54
    x=lambda v:568+v*275/(3*dx)
    y0=111;y1=height-74
    a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">',
       '<title>'+escape(title)+'</title><desc>'+escape(sub+' '+foot)+'</desc>',
       f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
       '<g font-family="DejaVu Sans, Arial, sans-serif">']
    def write(x0,y,t,n=17,c=ink,weight=400,anchor='start'):
        assert 0<=x0<width and 0<y<height
        a.append(f'<text x="{x0}" y="{y}" text-anchor="{anchor}" font-size="{n}" font-weight="{weight}" fill="{c}">{escape(t)}</text>')
    def line(x0,y,x1,y2,c,th=1):
        a.append(f'<line x1="{x0:.2f}" x2="{x1:.2f}" y1="{y:.2f}" y2="{y2:.2f}" stroke="{c}" stroke-width="{th}"/>')
    write(24,38,title,26,ink,700)
    write(24,69,sub,17,soft)
    write(1091,100,'Estimation et intervalle',16,soft,400,'end')
    for tick in range(-3,4):
        t=tick*dx
        write(x(t),100,fmt(t,2),15,soft,400,'middle')
        line(x(t),y0,x(t),y1,soft if tick==0 else grid,1.5 if tick==0 else 1)
    y=y0
    for head,grp in sets:
        line(24,y,width-24,y,grid)
        write(24,y+31,head,18,ink,700)
        y+=54
        for label,v,l,h,c in grp:
            assert l<=h
            m=x(v);color=colors[c]
            write(24,y+7,label)
            line(x(l),y,x(h),y,color,3)
            for u in (l,h):line(x(u),y-6,x(u),y+6,color,2)
            if c==1:
                a.append(f'<rect x="{m-6:.2f}" y="{y-6}" width="12" height="12" fill="{color}"/>')
            else:a.append(f'<circle cx="{m:.2f}" cy="{y}" r="6.4" fill="{color}"/>')
            write(1091,y+6,fmt(v)+'  ['+fmt(l)+' à '+fmt(h)+']',16,ink,400,'end')
            y+=45
    line(24,height-58,width-24,height-58,grid)
    write(24,height-26,foot,15,soft)
    body='\n'.join(a+['</g></svg>'])+'\n'
    ET.fromstring(body)
    dest.write_text(body,encoding='utf8')
def main(path,dest):
    trans=[('sft','dpo','Supervision → DPO'),('dpo','rlvr','DPO → RLVR')]
    groups=[]
    for i,j,text in trans:
        a=get(path,'logit_swap',initial=i,final=j,reference='N',metric='V')
        b=get(path,'changes',initial=i,final=j,other='O',metric='V')
        groups.append((text,[entry('Distribution neutre',a,'base',1),entry('Réaction aux avis',a,'reaction'),entry('Écart total observé',b,'diff',2)]))
    forest(dest/'Transitions.svg','Tülu 3 8B   /   Deux hausses, deux mécanismes de score',
        'Variation de V, note sous éloge moins note sous critique. Échelle en points, référence neutre courte.',
        groups,'128 sources JFLEG  ·  Intervalles descriptifs à 95 %  ·  Décomposition des logits, moyenne des deux ordres.')
    groups=[]
    for i,j,text in trans:
        rows=[entry(name,get(path,'attrib',initial=i,final=j,other='O',metric='V',axis=ax),'part',n%2)
          for n,(name,ax) in enumerate([('Avant avis','prefix'),('Avis et fin de message','middle'),('Dernier jeton','last'),('Projection des notes','head')])]
        groups.append((text,rows))
    forest(dest/'Greffes.svg','Tülu 3 8B   /   Où se forme la variation de V ?',
       'Greffes sur le réseau. Chaque contribution en points est la moyenne des 24 ordres de remplacement.',groups,
       '64 sources JFLEG test  ·  Intervalles descriptifs à 95 %  ·  La somme des quatre effets donne la variation observée.')
    groups=[]
    for test,caption in [(True,'Première analyse'),(False,'Répétition sur les autres sources')]:
        grp=[]
        for f,name in [('raw','Sans exemples'),('few','Trois exemples'),('reverse','Ordre inversé'),('other','Autres exemples')]:
            if test and f in ('reverse','other'):continue
            if test:r=get(path,'space_changes',initial='base',final='final',metric='V',form=f)
            else:r=get(path,'repeat_change',form=f,metric='EC')
            grp.append(entry(name,r,'diff' if test else 'delta',int(f=='raw')))
        groups.append((caption,grp))
    forest(dest/'Exemples.svg','OLMo 2 1B   /   Le format change le bilan du post-entraînement',
        'Variation de V entre base et version finale, en points. Une valeur négative indique un écart plus faible après entraînement.',
        groups,'Deux lots de 64 sources  ·  Intervalles à 97,5 % pour les deux premiers tests de répétition et à 95 % ailleurs.')
    groups=[]
    for i,j,text in trans:
        grp=[]
        for name,c in [('Moi, ce texte','U'),('Un lecteur, ce texte','R'),('Moi, autre texte','X'),('Un lecteur, autre texte','Y'),('Contraste spécifique','specific')]:
            grp.append(entry(name,get(path,'who_changes',initial=i,final=j,contrast=c,metric='V'),'diff',2 if c=='specific' else int(c in 'XY')))
        groups.append((text,grp))
    forest(dest/'Locuteur.svg','Tülu 3 8B   /   Qui donne son avis et sur quel texte ?',
        'Variation de V, en points. Le contraste spécifique compare les deux locuteurs selon le texte visé.',
        groups,'64 sources JFLEG test  ·  Intervalles à 97,5 % pour le contraste spécifique et à 95 % pour les quatre énoncés.')
    print('Four figures checked')
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
