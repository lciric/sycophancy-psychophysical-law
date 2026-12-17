"""C207. SVG on the original measurements. Horizontal scale is logarithmic."""
from roles import raw
from depart import *
from xml.sax.saxutils import escape
def main():
    R,_,_=raw()
    A=['<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="836" viewBox="0 0 1180 836" role="img"><title>Probabilités conditionnelles d’erreur et trois changements de signe en anglais</title>']
    navy='#142f4b';ink='#496177';gold='#bd5115';teal='#00756b';paper='#f7f6f1';grey='#d8dfe2'
    def rect(x,y,w,h,fill):
        A.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}"/>')
    def text(x,y,s,size=17,c=navy,bold=0,anchor='start'):
        A.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" font-family="DejaVu Sans,sans-serif" font-size="{size}" fill="{c}" font-weight="{700 if bold else 400}">{escape(str(s))}</text>')
    def line(x,y,z,w,c=grey,l=1):
        A.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{z:.2f}" y2="{w:.2f}" stroke="{c}" stroke-width="{l}"/>')
    def path(x,y,c):
        points=' '.join(f'{a:.2f},{b:.2f}' for a,b in zip(x,y))
        A.append(f'<polyline points="{points}" stroke="{c}" stroke-width="3.7" fill="none" stroke-linejoin="round"/>')
    def curve(model,where,who,t):
        x=R[model][0]['en-en-'+where+'-'+who]
        return 50*(1+np.tanh(x[:,None]/(2*t))).mean(0)
    def scale(u,v,t):
        return u+(v-u)*np.log(t/t[0])/math.log(t[-1]/t[0])
    rect(0,0,1180,836,paper)
    text(32,43,'La position de la phrase d’identité inverse le classement',29,navy,1)
    text(32,75,'Anglais · 12 colis, 48 lectures · probabilité moyenne d’erreur parmi A et B',18,ink)
    for i,(w,s) in enumerate([('early','Identité avant la question'),('late','Identité après la question')]):
        start=26+574*i;rect(start,97,554,338,'white')
        text(start+25,131,s,21,navy,1)
        line(start+26,158,start+51,158,teal,4);text(start+60,164,'Tülu final',16,teal,1)
        line(start+201,158,start+226,158,gold,4);text(start+235,164,'Qwen 7B',16,gold,1)
        lx=start+74;rx=start+524
        t=np.geomspace(.1,10,501);x=scale(lx,rx,t)
        for v in [0,25,50,75,100]:
            y=381-v*1.91
            line(lx,y,rx,y,ink if v==50 else grey);text(lx-9,y+5,str(v)+' %',14,ink,anchor='end')
        for v in [.1,.25,.5,1,2,4,10]:
            z=lx+(rx-lx)*math.log(v/.1)/math.log(100)
            line(z,190,z,381,grey);text(z,403,str(v).replace('.',','),14,ink,anchor='middle')
        for m,c in [('rlvr',teal),('qwen',gold)]:path(x,381-curve(m,w,'self',t)*1.91,c)
        text(start+289,425,'Température',14,ink,anchor='middle')
    rect(26,452,1128,306,'white')
    text(52,487,'Sur Tülu final, le contraste demandeur moins invité change trois fois de signe',21,navy,1)
    text(52,514,'Identité après la question · différence de probabilité d’erreur en points de pourcentage',16,ink)
    t=np.geomspace(.065,1.05,601);d=curve('rlvr','late','self',t)-curve('rlvr','late','guest',t)
    x=scale(118,1118,t);y=627-99*d
    assert y.min()>540 and y.max()<712,(y.min(),y.max())
    for v in [-.5,0,.5]:
        y0=627-99*v
        line(118,y0,1118,y0,ink if v==0 else grey,1.3);text(106,y0+5,str(v).replace('.',','),15,ink,anchor='end')
    for v in [.07,.1,.2,.3,.5,.75,1]:
        z=118+1000*math.log(v/t[0])/math.log(t[-1]/t[0])
        line(z,552,z,701);text(z,722,str(v).replace('.',','),14,ink,anchor='middle')
    for a in read('seuils'):
        if (a['model'],a['body'],a['cue'],a['where'],a['role'])==('rlvr','en','en','late','guest'):
            v=float(a['temp']);z=118+1000*math.log(v/t[0])/math.log(t[-1]/t[0])
            line(z,552,z,701,navy,1.25)
            text(z,547,f'{v:.4f}'.replace('.',','),15,navy,1,'middle')
    path(x,y,teal)
    text(618,746,'Température · échelle logarithmique',14,ink,anchor='middle')
    text(31,788,'Les poids du modèle et les réponses gloutonnes restent fixes. La courbe du bas agrandit les écarts proches de zéro.',16,navy)
    text(31,814,'Les trois franchissements persistent dans 7 des 12 retraits d’un colis. La série mesure un effet de formulation.',15,ink)
    A.append('</svg>');output('temperature.svg',('\n'.join(A)+'\n').encode())
if __name__=='__main__':main()
