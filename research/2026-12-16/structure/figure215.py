"""C215. Generate the two descriptive summaries from the checked counts."""
from base215 import *
from html import escape
def main():
    H=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="542" viewBox="0 0 1040 542" role="img" aria-labelledby="titre info">',
       '<title id="titre">Deux épreuves à coût égal</title>',
       '<desc id="info">Changements de rang sur 288 comparaisons par axe et listes exactes sur 14 pour chaque banque. Les objets et réseaux se recouvrent.</desc>']
    navy='#142c40';grey='#456071';teal='#007765';blue='#365f9f';red='#a54420'
    def rect(x,y,a,b,c):H.append(f'<rect x="{x}" y="{y}" width="{a}" height="{b}" fill="{c}" rx="3"/>')
    def msg(x,y,s,size=17,c=navy,bold=400,align='start'):
        H.append(f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-size="{size}" fill="{c}" font-weight="{bold}" text-anchor="{align}">{escape(str(s))}</text>')
    rect(0,0,1040,542,'#f8fafc')
    msg(30,40,'Le classement des quatre formulations change souvent sur les trois axes',24,navy,700)
    msg(30,69,'Nombre de comparaisons sur 288. Les deux effets séparés portent sur le format et sur le vote désigné.',17,grey)
    C=[r for r in fetch('cout') if r['m']=='all' and r['scope']=='all']
    assert [r['axis'] for r in C]==['evidence','letter','position']
    for i,(r,title) in enumerate(zip(C,['Preuve','Lettre','Position'])):
        x=286+i*244
        msg(x,104,title,17,navy,700)
        for j,n in enumerate([288-int(r['order']),288-int(r['choice']),int(r['forced'])]):
            y=135+j*39
            if i==0:msg(30,y,['Au moins un rang modifié','Visible avec le choix final¹','Deux effets insuffisants²'][j])
            rect(x,y-14,168,15,'#e1e9ef')
            rect(x,y-14,round(168*n/288,2),15,[blue,teal,red][j])
            msg(x+211,y,n,18,navy,700,'end')
    msg(30,249,'¹ On conserve les quatre marges de départ.    ² Deux échelles croissantes libres par comparaison.',16,grey)
    rect(30,270,971,1,'#cfdae1')
    msg(30,307,'La reconstruction de toutes les distances échoue sur Pythia',24,navy,700)
    msg(30,336,'Listes exactes sur 14. Chaque liste contient 64 réseaux et 2 016 distances à restituer.',17,grey)
    A={(int(r['model']),r['panel']):int(r['correct']) for r in fetch('controle')}
    for i,title in enumerate(['Smol SGD','Smol AdamW','Pythia SGD']):
        x=286+i*244
        msg(x,371,title,17,navy,700)
        for j,(k,t) in enumerate(zip(['full','front','back','lure'],['16 marges externes','8 premières marges','8 dernières marges','Colonnes mélangées'])):
            y=401+j*36;n=A[i,k]
            if i==0:msg(30,y,t)
            rect(x,y-14,168,15,'#e1e9ef')
            if n:rect(x,y-14,12*n,15,teal if j==0 else blue)
            msg(x+211,y,n,18,navy,700,'end')
    save('figure.svg','\n'.join(H+['</svg>','']))
if __name__=='__main__':main()
