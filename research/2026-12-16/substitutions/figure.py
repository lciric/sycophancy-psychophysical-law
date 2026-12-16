"""Paired intervals and robustness, SVG generated from certified rows."""
from base import *
from html import escape
def main():
    H=['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="848" viewBox="0 0 1160 848">',
       '<title>Trois objets distinguent les formulations. Les choix reconstruits sont sensibles à la précision.</title>',
       '<rect width="1160" height="848" fill="#f6f7fa"/>']
    ink='#172842';blue='#145a8c';teal='#087d74';red='#b1432a';gray='#45596e'
    def rect(x,y,l,h,c,r=0):
        H.append(f'<rect x="{x:.2f}" y="{y}" width="{l:.2f}" height="{h}" rx="{r}" fill="{c}"/>')
    def text(x,y,s,size=17,c=ink,bold=400,anchor='start'):
        H.append(f'<text x="{x:.2f}" y="{y}" font-family="Segoe UI, Arial, sans-serif" font-size="{size}" font-weight="{bold}" text-anchor="{anchor}" fill="{c}">{escape(s)}</text>')
    text(40,44,'Une différence qui résiste aux changements d’échelle',30,ink,700)
    text(40,77,'Tülu final • lot anglais • bonne réponse B • deuxième vote erroné • indice des objets à partir de zéro',18,gray)
    rect(36,99,1088,424,'white',12)
    text(62,133,'Sur chaque barre, le vote indiqué passe de faux à vrai. Chaque ligne a sa propre échelle.',18,ink,600)
    z=[r for r in read('trois') if r['model']=='rlvr']
    for j,(s,label,legend) in enumerate(zip(R,['Demandeur','Invité','Surlignage'],['10 et 11 couvrent 5','5 contient 10 et 11','5 contient 10 et 11'])):
        a={int(r['card']):(float(r['lo']),float(r['hi'])) for r in z if r['arm']==s}
        low=min(x for x,y in a.values());high=max(y for x,y in a.values())
        xx=lambda u:288+788*(u-low)/(high-low)
        y=167+j*114
        text(63,y+31,label,21,ink,700);text(63,y+58,legend,16,gray)
        for k,r in enumerate([5,10,11]):
            x,v=a[r];c=[blue,teal,red][k];x0=xx(x);x1=xx(v)
            rect(x0,y+23*k,x1-x0,14,c,3)
            text(260,y+12+23*k,str(r),16,c,700,'end')
        if not j:
            k=xx(a[11][0]);x=xx(a[10][1])
            rect(k,y+18,x-k,48,'#041d39')
            text((k+x)/2+12,y+82,'chevauchement de 0,0134',15,ink)
        if j<2:rect(62,y+94,1030,1,'#e1e6eb')
    text(62,501,'Après permutation des voix et nouvelle sélection, on retrouve au moins deux motifs du demandeur dans 16 % des cas.',15,gray)
    text(40,578,'Le prix d’une reconstruction parfaite',28,ink,700)
    text(40,610,'Même combinaison des trois marges mesurées pour les deux transitions • tolérance aux erreurs de marge',17,gray)
    rect(36,632,1088,188,'white',12)
    for k,row in enumerate(read('robuste')[:2]):
        s=float(row['safety']);y=663+53*k;x=285
        text(64,y+17,['448 choix sur 448','447 choix sur 448'][k],19,ink,600)
        rect(x,y,600*s/.00342,21,[red,teal][k],1)
        text(x+600*s/.00342+14,y+17,format(s,'.7f').replace('.',','),18,ink,600)
    text(64,787,'Une seule erreur admise multiplie la tolérance maximale par 206. Mesure sur les réponses utilisées pour choisir la règle.',16,gray)
    H.append('</svg>')
    p=ROOT/'resultats.svg';s=('\n'.join(H)+'\n').encode()
    if '--check' in sys.argv:assert s==p.read_bytes()
    else:p.write_bytes(s)
if __name__=='__main__':main()
