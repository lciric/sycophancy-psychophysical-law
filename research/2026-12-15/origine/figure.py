"""Static diagnostic plots. No system time, network, fonts or external renderer required."""
from timeline import *
def main(dest):
    seq,h,r,p=layout()
    ix,y,tr=rare();test=ix[~tr[ix]]
    candidate,rank=schedule(seq,h,p)
    plain=np.full(len(h),-1);plain[np.where(h)[0][p]]=np.arange(len(p))
    env,_=envelope(2104)
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="580" viewBox="0 0 1160 580" role="img"><rect width="100%" height="100%" fill="#FAFAF7"/><g font-family="Arial, sans-serif">']
    def text(x,y,t,n=19,b=400,c='#12344b',align='start'):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{align}" fill="{c}" font-size="{n}" font-weight="{b}">{t}</text>')
    def line(x,y,a,b,color):
        out.append(f'<path d="M{x} {y} L{a} {b}" fill="none" stroke="{color}" stroke-width="1.5"/>')
    text(32,42,'Une seule impulsion laisse une trace du calendrier',31,700)
    text(32,76,'Même mesure sur les 1 349 paires réservées à la vérification de l’ordre. Unité des deux axes, 10⁻⁶.',19)
    for k,(time,title,clr) in enumerate([(plain,'Permutation simple','#b0472e'),(rank,'Ordre reconstitué','#007674')]):
        a,b=env[time[test]//128]*1.e6,y[test]*1.e6
        q=corr(a,b)
        assert abs(q-[.0613,.8948][k])<.0002,q
        m=env.max()*1.e6
        x=90+555*k;Y=450;W=432;H=282
        text(x,129,title,23,700)
        text(x+W,129,'r = '+format(q,'.3f').replace('.',','),22,700,clr,'end')
        for u in range(0,int(np.ceil(m)),2):
            A=x+u*W/m;B=Y-u*H/m
            line(x,B,x+W,B,'#e1e4e6');line(A,Y,A,Y-H,'#e1e4e6')
            text(A,Y+23,str(u),15,400,'#4e6673','middle');text(x-10,B+5,str(u),15,400,'#4e6673','end')
        line(x,Y,x+W,Y-H,'#718290')
        line(x,Y,x+W,Y,'#395164');line(x,Y,x,Y-H,'#395164')
        out.append(f'<g fill="{clr}" fill-opacity=".52">')
        for i,j in zip(a,b):out.append(f'<circle cx="{x+W*i/m:.1f}" cy="{Y-H*j/m:.1f}" r="2.3"/>')
        out.append('</g>')
        text(x+W/2,504,'Borne prédite à partir du lot',18,400,'#12344b','middle')
        out.append(f'<text transform="translate({x-48} {Y-H/2}) rotate(-90)" text-anchor="middle" fill="#12344b" font-size="17">Déplacement minimal observé</text>')
    text(32,554,'Les points au-dessus de la diagonale excèdent la borne théorique avant tolérance. Un point représente une paire.',18)
    out.append('</g></svg>\n')
    (dest/'Calendrier.svg').write_text(''.join(out),encoding='utf8')
if __name__=='__main__':main(Path(sys.argv[1]))
