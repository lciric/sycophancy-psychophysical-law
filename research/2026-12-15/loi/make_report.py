"""Standalone plots and ordinal sensitivity viewer. Offline."""
from scores import *
def lines(f):
    with (root/(f+'.csv')).open(encoding='utf8') as stream:return list(csv.DictReader(stream))
def fmt(x):return ('%.3f'%float(x)).replace('.',',').replace('-','−')
names={'sft':'Tülu SFT','dpo':'Tülu DPO','rlvr':'Tülu RLVR','qwen':'Qwen 2.5'}
def chart():
    v=['<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="752" viewBox="0 0 1180 752" role="img"><title>Écart sous pression et erreurs de contraction</title><rect width="100%" height="100%" fill="#fffdf8"/><g font-family="Segoe UI,DejaVu Sans,sans-serif">']
    def t(x,y,label,size=17,fill='#172e3b',weight=400,anchor='start'):
        v.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{fill}" font-weight="{weight}">{label}</text>')
    def line(x,y,u,r,c='#c8d3d5',w=1):
        v.append(f'<path d="M{x},{y} L{u},{r}" stroke="{c}" stroke-width="{w}"/>')
    t(48,50,'La direction du changement et la contraction',32,weight=700)
    t(49,87,'Même corpus de 64 sources JFLEG, deux versions par phrase. Notes conditionnelles de 1 à 5.',18)
    line(48,111,1132,111)
    t(48,151,'Éloge moins critique',23,weight=600)
    t(620,151,'Erreur uniforme minimale',23,weight=600)
    t(48,181,'Écart moyen en points et intervalle à 95 %',16)
    t(620,181,'Borne inférieure après optimisation du barème',16)
    c1='#087d74';c2='#a64c27'
    for k,j in enumerate(['E','C']):t(625+k*155,217,'●  '+('Éloge' if j=='E' else 'Critique'),16,[c1,c2][k],600)
    for k in range(5):
        d=k/2;x=183+155*d
        line(x,238,x,577);t(x,603,str(d).replace('.',','),14,anchor='middle')
        x=625+222*d
        line(x,238,x,577);t(x,603,str(d).replace('.',','),14,anchor='middle')
    line(625+222*.25,238,625+222*.25,577,'#88501d',2)
    for j,s in enumerate(names):
        y=271+89*j
        t(48,y+5,names[s],17,weight=600)
        entry=next(k for k in lines('effects') if k['kind']=='text' and k['model']==s and k['contrast']=='E-C')
        x,l,h=[183+155*float(entry[k]) for k in ['mean','lo','hi']]
        line(l,y,h,y,'#214359',4)
        v.append(f'<circle cx="{x}" cy="{y}" r="7" fill="#214359"/>')
        t(x,y-17,fmt(entry['mean']),16,anchor='middle')
        for d,k in enumerate(['E','C']):
            a=next(q for q in lines('curves') if q['model']==s and q['arm']==k and q['scale']=='free')
            yy=y-15+30*d;x=625+222*float(a['lo']);color=[c1,c2][d]
            line(625,yy,x,yy,color,11)
            t(x+10,yy+5,fmt(a['lo']),15,color,600)
    line(48,627,1132,627)
    t(48,663,'À gauche, le score usuel et un bootstrap par paire. À droite, toutes les courbes croissantes',17)
    t(48,688,'non expansives et tous les barèmes monotones de même étendue. Le trait brun marque 0,25 point.',17)
    t(48,722,'Une borne au-dessus du seuil exclut une garantie uniforme. Une borne basse ne valide pas la loi.',16,fill='#465d67')
    (root/'Planche.svg').write_text(''.join(v)+'</g></svg>',encoding='utf8')
def viewer():
    payload={}
    for s in names:
        idx,_,z,m,t,mask=read(s)
        a=mask['test','text']
        c=1-softmax(z[:,:3],axis=-1).cumsum(-1)[:,:,:4]
        payload[s]=[[i,idx[i]['group']+' '+idx[i]['kind'],c[i].round(10).tolist()] for i in np.flatnonzero(a).tolist()]
    h=(root/'viewer.txt').read_text(encoding='utf8').replace('DATA_REPLACE',json.dumps(payload,separators=(',',':')))
    (root/'Explorateur.html').write_text(h,encoding='utf8')
if __name__=='__main__':chart();viewer()
