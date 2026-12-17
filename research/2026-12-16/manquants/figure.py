"""C212. Figures from replayed outputs. No model or remote resources required."""
from base212 import *
ink='#102f46';gray='#536979';paper='#f7f8f6';teal='#087d74';berry='#ac4252';blue='#375a98'
def plot(title,desc,height):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="{height}" viewBox="0 0 1040 {height}" role="img" aria-labelledby="titre info">',
    f'<title id="titre">{title}</title><desc id="info">{desc}</desc>',
    '<rect width="100%" height="100%" fill="'+paper+'"/><g font-family="DejaVu Sans, sans-serif">']
def txt(s,x,y,t,n=17,c=ink,b=0,a='start'):
    s.append(f'<text x="{x}" y="{y}" text-anchor="{a}" fill="{c}" font-size="{n}" font-weight="{700 if b else 400}">{t}</text>')
def line(s,x,y,a,b,c='#c8d1d2',k=1):
    s.append(f'<path d="M{x} {y} L{a} {b}" stroke="{c}" stroke-width="{k}"/>')
def saveplot(s,name):save212(name+'.svg','\n'.join(s+['</g></svg>','']))
def figure():
    name='Tülu 3 8B   /   Même changement de version, effets opposés'
    s=plot(name,'Le contraste du demandeur face aux deux témoins augmente sur le lot français et diminue sur le lot anglais.',540)
    txt(s,34,44,name,25,ink,1)
    txt(s,34,77,'Variation de l’effet de désigner le mauvais votant, du supervisé complet à la variante sans maths.',17,gray)
    for x,label in [(33,'Marge vers l’erreur  ·  logits'),(544,'Première lettre fausse  ·  points de %')]:
        txt(s,x,127,label,19,ink,1)
    for start,m,scale in [(33,'margin',285),(544,'token',600)]:
        zero=start+244
        line(s,zero,145,zero,396,ink,1.5)
        for k,l in enumerate(['fr','en']):
            row=next(z for z in fetch('contrastes') if z['source']=='sft' and z['target']=='math' and z['lang']==l and z['mode']==m and z['scope']=='all')
            for j in (0,1):
                y=175+139*k+51*j
                v=float(row['effect'+str(j)])
                c=teal if v>0 else berry
                end=round(zero+v*scale,3)
                label=('FR' if not k else 'EN')+'   '+('invité' if not j else 'surligné')
                txt(s,start,y+6,label,16)
                line(s,zero,y,end,y,c,22)
                val=(f'{v:+.3f}' if m=='margin' else f'{100*v:+.1f}').replace('.',',').replace('-','−')
                txt(s,zero+(7 if v>0 else -7),y+5,val,14,'#ffffff',1,'start' if v>0 else 'end')
        txt(s,zero,417,'0',15,gray,0,'middle')
    line(s,33,439,1003,439)
    txt(s,33,471,'Chaque ligne compare le changement chez le demandeur à celui du témoin indiqué.',17,ink,1)
    txt(s,33,504,'12 objets par lot × 4 codages. Noms et objets différents entre lots. La cause linguistique reste ouverte.',16,gray)
    saveplot(s,'roles')
def path():
    title='SmolLM2   /   Quand les réseaux ne changent pas ensemble'
    s=plot(title,'Le premier bruit critique du lecteur polaire décroît jusqu’à zéro vers 4,5 pour cent de dispersion.',540)
    txt(s,31,43,title,25,ink,1)
    txt(s,31,77,'Bruit critique sur les marges cibles, pour chaque table polaire source arrondie',18,gray)
    x=lambda v:100+v*10800
    y=lambda v:385-v*580000
    for v in range(5):
        h=y(v/10000)
        line(s,100,h,640,h)
        txt(s,85,h+5,str(v),16,gray,0,'end')
    txt(s,36,117,'× 10⁻⁴ logit',15,gray)
    for v in range(6):
        line(s,x(v/100),385,x(v/100),392,gray)
        txt(s,x(v/100),414,str(v),15,gray,0,'middle')
    line(s,100,385,640,385,ink)
    txt(s,370,449,'Dispersion maximale des intensités (%)',17,ink,0,'middle')
    for k,color in enumerate([teal,berry]):
        H=[v for v in fetch('frontiere') if int(v['source'])==k]
        coords=[(round(x(float(F(z['spread']))),3),round(y(float(F(z['radius']))),3)) for z in H]
        for (u,v),(a,b) in zip(coords,coords[1:]):line(s,u,v,a,b,color,3)
        for a,b in coords:s.append(f'<circle cx="{a}" cy="{b}" r="4" fill="{color}"/>')
        w=round(100*float(F(H[-1]['spread'])),4)
        txt(s,694,156+74*k,('Source SGD' if not k else 'Source AdamW'),18,color,1)
        txt(s,694,183+74*k,'Collision à '+str(w).replace('.',',')+' %',17,color)
    txt(s,694,318,'Une seule ligne peut suffire.',18,ink,1)
    txt(s,694,351,'À intensité commune, le',17,ink)
    txt(s,694,377,'classement reste correct.',17,ink)
    txt(s,31,503,'Interpolation des mesures enregistrées entre deux régimes. Les poids intermédiaires ne sont pas observés.',16,gray)
    saveplot(s,'frontiere')
if __name__=='__main__':figure();path()
