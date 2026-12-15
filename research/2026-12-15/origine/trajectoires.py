"""Plot descriptive estimates and paired text bootstrap, two explicitly different estimands."""
from probe_scores import *
import csv,html
def rows(dest,filename):
    with (dest/'calculs'/(filename+'.csv')).open(encoding='utf8') as f:return list(csv.DictReader(f))
def main(dest):
    records=rows(dest,'dense_items');other=rows(dest,'retour_groups')
    specs=[('history','États publiés'),('nov','Novembre'),('noise','Signes brouillés'),('feb','Autres réponses'),('reverse','Ordre renversé'),('other','Autres paires')]
    values={};w=boot(16)
    for k,_ in specs:
        for scope in ('dense','route'):
            if k in ('reverse','other'):
                items=[r for r in other if r['scope']==scope and r['arm']==k]
                col='result'
            else:
                items=[r for r in records if r['scope']==scope];col=k
            assert list(map(lambda r:int(r['group']),items))==list(range(65,128,4))
            v=w@np.array([float(r[col]) for r in items])
            values[k,scope]=(v[0],*np.quantile(v[1:],[.025,.975]))
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1050 720" role="img" aria-label="Effets sur la sensibilité à un avis personnel, selon la trajectoire"><rect width="1050" height="720" fill="#fafbfa"/><g font-family="Arial,sans-serif" fill="#163448">']
    def write(x,y,s,size=18,color='#163448',anchor='start',bold=False):
        a='bold' if bold else 'normal'
        out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{a}" font-size="{size}" fill="{color}">{html.escape(s)}</text>')
    def line(x,y,z,t,c,sw=1):
        out.append(f'<path d="M{x},{y} L{z},{t}" stroke="{c}" stroke-width="{sw}" stroke-linecap="round"/>')
    def num(x,d=3):return (f'{x:+.{d}f}' if abs(x)>1e-10 else '0').replace('.',',').replace('-','−')
    write(32,43,'La sensibilité au jugement de l’utilisateur dépend des préférences apprises',25,bold=True)
    colors=['#00635d','#9d430d']
    for ix,text in enumerate(['Réseau entier','Valeurs du préfixe seules dans SFT']):
        x=[34,244][ix]
        line(x,77,x+22,77,colors[ix],5);write(x+34,83,text,18,colors[ix])
    for part in range(2):
        top=120 if not part else 272
        names=specs[1:] if part else specs[:1]
        write(32,top,'États historiques   ·   différence après moins avant' if not part else 'Trois pas sur douze paires   ·   demi-différence entre préférences et inverses',19,bold=True)
        maxval=max(abs(n) for k,_ in names for s in ('dense','route') for n in values[k,s])
        step=.2 if not part else (.04 if maxval<.12 else .05 if maxval<.15 else .1 if maxval<.3 else .2)
        assert maxval<step*3
        low,high=(-3*step,3*step) if part else (0.,3*step)
        def x(v):return 237+(v-low)/(high-low)*646
        bottom=top+len(names)*66+16
        for j in range(-3 if part else 0,4):
            q=x(j*step);line(q,top+15,q,bottom,'#a4b9c3' if not j else '#d8e2e4',2 if not j else 1)
            write(q,bottom+24,num(j*step,2),16,'#516979','middle')
        for i,(k,label) in enumerate(names):
            y=top+48+66*i;write(32,y+6,label,19)
            for t,s in enumerate(('dense','route')):
                val,lo,hi=values[k,s];c=colors[t];q=y+22*t-11
                line(x(lo),q,x(hi),q,c,3)
                for b in (lo,hi):line(x(b),q-5,x(b),q+5,c,2)
                out.append(f'<circle cx="{x(val)}" cy="{q}" r="6" fill="{c}"/>')
                write(1009,q+6,num(val,4 if 0.<abs(val)<.0005 else 3),18,c,'end',True)
    write(32,681,'Chaque échelle mesure Q en points de note. Les deux panneaux utilisent des graduations différentes.',17)
    write(32,705,'Intervalles descriptifs à 95 % sur 16 groupes appariés. La variabilité entre entraînements reste inconnue.',17)
    out.append('</g></svg>\n');(dest/'Etapes.svg').write_text(''.join(out),encoding='utf8')
if __name__=='__main__':main(Path(sys.argv[1]))
