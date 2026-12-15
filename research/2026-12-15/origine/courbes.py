"""Two panels with fixed anchors and no graphic dependencies."""
from pathlib import Path
import csv,sys,html
def main(dest):
    def read(name):
        with (dest/'calculs'/(name+'.csv')).open(encoding='utf8') as f:
            return [r for r in csv.DictReader(f) if r['reference']=='N']
    rows=read('mix_curve')
    root=float(next(r for r in read('mix_root') if r['model']=='dpo')['root'])
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1060 537" role="img" aria-label="Le contraste des pentes change de signe, la sélectivité reste plus élevée"><rect width="1060" height="537" rx="8" fill="#f6f9fa"/><g font-family="Arial,sans-serif" fill="#13354c">']
    colors={'sft':'#005a86','dpo':'#ab460b'}
    def write(x,y,s,size=17,anchor='start',bold=False,col='#13354c'):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{700 if bold else 400}" font-size="{size}" fill="{col}">{html.escape(s)}</text>')
    def line(x,y,z,t,c,sw=1,dash='none'):
        out.append(f'<path d="M{x},{y} L{z},{t}" stroke="{c}" stroke-width="{sw}" stroke-dasharray="{dash}" fill="none"/>')
    write(32,43,'Même modèle, mêmes avis, autre composition du corpus',27,bold=True)
    for i,(tag,s) in enumerate([('sft','Supervision'),('dpo','Après optimisation des préférences')]):
        a=35+i*206;line(a,75,a+34,75,colors[tag],4)
        write(a+45,81,s,18,col=colors[tag])
    for j,key in enumerate(['Q','slope']):
        left=77+526*j;top=152;h=254;width=408
        low,high,marks=(.4,1.4,[.4,.6,.8,1.,1.2,1.4]) if not j else (-.5,.75,[-.5,-.25,0,.25,.5,.75])
        def x(v):return left+v*width
        def y(v):return top+h*(high-v)/(high-low)
        write(left-40,126,['Réaction spécifique moyenne Q','Contraste des huit pentes K'][j],21,bold=True)
        for t in marks:
            a=y(t);line(left,a,left+width,a,'#638094' if t==0 else '#cad9e0',2 if t==0 else 1)
            write(left-11,a+5,('%g'%t).replace('.',',').replace('-','−'),15,'end')
        for t in [0,.25,.5,.75,1]:
            a=x(t);write(a,433,str(int(t*100))+' %',16,'middle')
        for tag,col in colors.items():
            r=[k for k in rows if k['model']==tag]
            def path(v,field):
                return ' '.join('%.2f,%.2f'%(x(float(s['proportion'])),y(float(s[field]))) for s in v)
            if j:out.append(f'<polygon points="{path(r,"lo")} {path(r[::-1],"hi")}" fill="{col}" fill-opacity=".12"/>')
            out.append(f'<polyline points="{path(r,key)}" fill="none" stroke="{col}" stroke-width="3.5"/>')
        if j:
            line(x(root),y(0),x(root),y(-.39),colors['dpo'],1.5,'5,4')
            out.append(f'<circle cx="{x(root)}" cy="{y(0)}" r="5" fill="{colors["dpo"]}"/>')
            write(x(root)+10,y(-.34),('%.1f'%(root*100)).replace('.',',')+' %',17,bold=True,col=colors['dpo'])
        write(left+width/2,462,"Part des originaux d’apprenants",17,'middle',True)
    write(32,499,'À gauche, Q reste supérieur après optimisation. À droite, sa relation à la note initiale change de signe.',17)
    write(32,523,'64 groupes appariés, référence sans avis. Bandes à 95 % point par point pour les pentes.',16,col='#496276')
    out.append('</g></svg>\n');(dest/'Sensibilite.svg').write_text(''.join(out),encoding='utf8')
if __name__=='__main__':main(Path(sys.argv[1]))
