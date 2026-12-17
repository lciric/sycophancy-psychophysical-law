"""C210. Two SVG panels regenerated from the recorded results."""
from source import *
def read(f):return list(csv.DictReader(io.StringIO((D/(f+'.csv')).read_text('utf8'))))
def main():
    navy='#132f46';teal='#08776b';rust='#aa4522';gray='#455c70'
    S=['<svg xmlns="http://www.w3.org/2000/svg" width="1020" height="625" viewBox="0 0 1020 625" role="img" aria-labelledby="titre description">',
       '<title id="titre">Deux pièges de l’attribution</title>',
       '<desc id="description">Sur quinze nouvelles erreurs exclusives de Tülu, neuf étaient déjà des erreurs du demandeur. La stabilité de la reconstruction sur catalogue augmente jusqu’à six réseaux puis plafonne jusqu’à 127.</desc>',
       '<rect width="1020" height="625" fill="#fafbfa"/>','<g font-family="DejaVu Sans,Arial,sans-serif">']
    def txt(x,y,t,size=16,c=navy,b=400,anchor='start'):
        S.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{b}" font-size="{size}" fill="{c}">{t}</text>')
    def line(x,y,x1,y1,c,width=1):
        S.append(f'<path d="M{x} {y} L{x1} {y1}" stroke="{c}" stroke-width="{width}"/>')
    txt(36,42,'Tülu 8B   /   Comment 15 erreurs deviennent exclusives au demandeur',24,navy,700)
    z=next(v for v in read('mouvements') if v['role']=='self' and v['gate']=='all' and v['lot']=='cross')
    counts=[int(z[k]) for k in ['unchanged','flips']]
    assert sum(counts)==15
    for i in range(15):
        col=teal if i<counts[0] else rust
        S.append(f'<rect x="{39+63*i}" y="73" width="56" height="39" rx="4" fill="{col}"/>')
    txt(39,142,str(counts[0])+' erreurs déjà présentes chez le demandeur',19,teal,700)
    txt(39,168,'Au moins un témoin corrige sa réponse.',16,gray)
    txt(606,142,str(counts[1])+' nouvelles erreurs',19,rust,700)
    txt(606,168,'Les trois réponses étaient justes.',16,gray)
    txt(39,204,'384 présentations sur 12 objets   ·   Comparaison supervisé et final   ·   13 disparitions en parallèle',16)
    line(36,230,985,230,'#bacbd3')
    txt(36,271,'SmolLM2   /   Quand une seule marge suffit sur un catalogue connu',24,navy,700)
    txt(39,304,'Rayon critique du bruit sur chaque lecture, en fraction de l’étendue initiale du lot',17,gray)
    Z={int(r['n']):float(F(r['source'])) for r in read('rayons')}
    def y(z):return round(516-34*(math.log10(z)+11),2)
    for k in [11,10,9,8,7,6]:
        v=y(10**(-k));line(131,v,958,v,'#d4dfe3')
        txt(112,v+5,'10⁻'+str(k).translate(str.maketrans('0123456789','⁰¹²³⁴⁵⁶⁷⁸⁹')),15,gray,400,'end')
    for j,k in enumerate([3,4,5,6,127,128]):
        x=175+148*j;v=y(Z[k])
        if j:line(prev[0],prev[1],x,v,teal,3)
        S.append(f'<circle cx="{x}" cy="{v}" r="6" fill="{teal}"/>')
        txt(x,545,str(k),17,navy,700,'middle');prev=(x,v)
    txt(693,391,'Plateau de 6 à 127',16,teal,700,'middle')
    txt(39,582,'Réseaux présents dans le lot   ·   Tailles choisies, intervalles horizontaux inégaux',16,gray)
    txt(39,608,'Une précision élevée ne garantit aucun transfert vers une autre banque.',16,navy,700)
    save('resultats.svg','\n'.join(S+['</g></svg>','']))
if __name__=='__main__':main()
