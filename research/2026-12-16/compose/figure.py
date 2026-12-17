"""C213. Deterministic vector panels. Inputs are the published tables."""
from commun213 import *
from xml.sax.saxutils import escape
def main():
    H=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="740" viewBox="0 0 1040 740" role="img" aria-labelledby="titre info">',
       '<title id="titre">Deux analyses sur des banques distinctes</title>',
       '<desc id="info">Changement de contraste Tülu et intervalle de rupture du séparateur dans trois banques de réseaux expérimentaux.</desc>',
       '<rect width="1040" height="740" fill="#fafaf6"/>','<g font-family="DejaVu Sans, Arial, sans-serif">']
    ink='#122e41';teal='#087d75';rust='#bb501d';lilac='#706393';grey='#526272'
    def rect(x,y,u,v,c):
        H.append(f'<rect x="{x:.2f}" y="{y}" width="{u:.2f}" height="{v}" fill="{c}"/>')
    def text(x,y,a,s=16,c=ink,b=400,anchor='start'):
        H.append(f'<text x="{x}" y="{y}" font-size="{s}" font-weight="{b}" text-anchor="{anchor}" fill="{c}">{escape(str(a))}</text>')
    def fmt(x):return ('%+.3f'%x).replace('.',',').replace('-','−')
    text(32,43,'01   Tülu 3 8B   /   Changement entre les deux versions supervisées',24,ink,700)
    text(32,74,'Sans maths moins SFT. Moyennes en logits, 12 objets et 4 présentations par objet dans chaque lot.',16,grey)
    text(32,110,'Lot et comparaison',16,ink,700)
    for x,s,c in [(755,'Erreur A',teal),(869,'Aide B',rust),(981,'Total',ink)]:text(x,110,s,16,c,700,'end')
    rect(435,120,1,227,grey)
    for i,(l,j) in enumerate(itertools.product(['fr','en'],range(3))):
        y=146+i*36+(10 if l=='en' else 0)
        K={r['part']:float(r['raw']) for r in fetch('composantes') if r['lang']==l and r['role']==str(j) and r['model']=='change'}
        a,b,d=[K[z] for z in ('harm','help','both')]
        assert a*b>0 and abs(a+b-d)<1e-8
        text(32,y,l.upper(),16,grey,700)
        text(80,y,['Demandeur','Moins invité','Moins marquage'][j])
        rect(435+325*min(a,0),y-15,325*abs(a),17,teal)
        rect(435+325*min(a,d),y-15,325*abs(b),17,rust)
        for x,t,c in [(755,a,teal),(869,b,rust),(981,d,ink)]:text(x,y,fmt(t),17,c,600,'end')
    text(32,374,'Les couleurs séparent les deux désignations par rapport au texte sans vote. Les lots diffèrent aussi par leurs objets.',15,grey)
    rect(32,397,976,1,'#c7cfc9')
    text(32,441,'02   Reconstruction   /   Quand l’échange 0 contre 3 devient illisible',23,ink,700)
    text(32,474,'Écart maximal de composition entre deux histoires appariées, en variation totale. Seuil arrondi en %.',16,grey)
    for i,(m,title) in enumerate(zip(['m01','m02','m12','m012'],['Smol SGD et AdamW','Smol SGD et Pythia','Smol AdamW et Pythia','Les trois régimes'])):
        W=[r for r in fetch('variation') if r['models']==m and r['a']=='0' and r['b']=='3']
        x,y=sorted(float(r['decimal']) for r in W)
        assert y-x<1.2e-7
        u=518+i*39
        text(32,u,title)
        rect(298,u-15,565,17,'#e1e6e9')
        rect(298,u-15,565*(x+y)/1.2,17,lilac)
        text(981,u,('%.3f %%'%(50*(x+y))).replace('.',','),17,ink,600,'end')
    text(32,688,'Échelle de 0 à 60 %. On mélange les réponses mesurées. Aucun poids de réseau n’est interpolé.',15,grey)
    text(32,714,'La rupture concerne un lecteur bilinéaire réajustable. Les préférences industrielles de Tülu restent inconnues.',15,grey)
    save('contrastes.svg','\n'.join(H+['</g></svg>'])+'\n')
if __name__=='__main__':main()
