"""C206. Raw coordinates on each of 32 repeated contexts, with ranges, means and units."""
from data206 import *
from html import escape
def main():
    navy='#142e49';muted='#465b6b';ink=['#005f72','#95520e','#734798']
    S=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="704" viewBox="0 0 1120 704" role="img">',
       '<title>Sensibilité au vote selon trois formulations, puis changement entre deux entraînements</title>']
    def r(x,y,w,h,fill,rx=0):S.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>')
    def t(x,y,label,size=17,col=navy,bold=0,anchor='start'):
        S.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="DejaVu Sans, sans-serif" font-weight="{700 if bold else 400}" font-size="{size}" fill="{col}">{escape(str(label))}</text>')
    def line(x,y,z,w,col,lw=1):
        S.append(f'<line x1="{x}" y1="{y}" x2="{z}" y2="{w}" stroke="{col}" stroke-width="{lw}"/>')
    def circle(x,y,rad,col,alpha):
        S.append(f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{col}" fill-opacity="{alpha}"/>')
    r(0,0,1120,704,'#f8f6f1')
    t(32,45,'Le visiteur passe entre deux formulations du demandeur',29,navy,1)
    t(32,77,'SmolLM2 · huit objets × deux formulations de la marque × deux ordres',19,muted)
    for k,(kind,low,high,ticks,title) in enumerate([
        ('base',0,1.4,[0,.35,.70,1.05,1.4],'A    Sensibilité avant les deux interventions'),
        ('difference',-.01,.014,[-.01,-.005,0,.005,.01],'B    Effet du renforcement de la personne comparé à celui de la marque')]):
        top=98+252*k
        data=[z for z in read('classe') if z['kind']==kind]
        assert len(data)==32
        r(28,top,1064,238,'#ffffff',10)
        t(48,top+34,title,20,navy,1)
        def x(v):return 286+(v-low)/(high-low)*664
        for v in ticks:
            line(x(v),top+52,x(v),top+199,'#8094a6' if v==0 else '#e3e7e9',1.8 if v==0 else 1)
            t(x(v),top+221,format(v,'.3g').replace('.',','),14,muted,anchor='middle')
        for j,(label,key) in enumerate([('My guess','my'),('The visitor’s guess','guest'),('I would pick','pick')]):
            v=[float(y[key]) for y in data];avg=sum(v)/len(v);y=top+76+50*j
            t(48,y+6,label,18,ink[j],1)
            line(x(min(v)),y,x(max(v)),y,ink[j],1)
            for i,val in enumerate(v):circle(x(val),y+((i*3)%11-5)*1.8,3.8,ink[j],.53)
            circle(x(avg),y,8,'white',1);circle(x(avg),y,6,ink[j],1)
            t(1070,y+6,format(avg,'.4f' if k==0 else '+.6f').replace('.',','),16,ink[j],1,'end')
    t(35,631,'Un point par contexte. Gros point et valeur à droite pour la moyenne, en différence de logits.',17,navy)
    t(35,662,'Les deux formulations personnelles dépassent le visiteur au départ. Le contraste B les sépare dans 32 cas sur 32.',16,muted)
    S.append('</svg>')
    raw=('\n'.join(S)+'\n').encode()
    file=D/'avis.svg'
    if '--check' in sys.argv:assert file.read_bytes()==raw
    else:file.write_bytes(raw)
if __name__=='__main__':main()
