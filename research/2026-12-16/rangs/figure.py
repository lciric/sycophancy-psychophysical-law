"""C199. Standalone SVG created directly from the counts."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from preuves import rows,ROOT
def render():
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="570" viewBox="0 0 1040 570" role="img" aria-labelledby="titre desc">',
       '<title id="titre">Ordre minimal et transfert</title><desc id="desc">Ordres de biais 1, 2 et 4. Avec la liste, la régression calibrée retrouve toutes les histoires de SmolLM2, et 80 sur 128 chez Pythia.</desc>',
       '<rect width="1040" height="570" fill="#faf8f3"/>','<g font-family="system-ui, sans-serif" fill="#152e3b">']
    def text(x,y,t,size=17,weight=400,color='#152e3b',align='start'):
        s.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" fill="{color}" font-weight="{weight}">{t}</text>')
    text(32,45,'Lire sept préférences à partir de seize marges',29,700)
    text(33,79,'Chaque ligne porte sur les mêmes 128 histoires, étudiées avec deux niveaux d’information.',18)
    text(34,136,'Régime',17,700)
    text(277,117,'Existence sur le cube',18,700)
    text(580,117,'Prédiction sur la moitié opposée',18,700)
    text(277,149,'Seuils exacts',15)
    text(434,149,'Degré min.',15)
    text(580,149,'Seul',15,600,'#995020')
    text(710,149,'Liste',15,600,'#375c89')
    text(833,149,'Affectation',15,600,'#007362')
    names=['SmolLM2 · SGD','SmolLM2 · AdamW','Pythia · SGD']
    for i,r in enumerate(rows('stabilite')):
        def match(z):return all(r[k]==z[k] for k in ('model','mode'))
        t=193+95*i
        k=sum(match(z) and z['labels']=='true' and z['bit'].isdigit() and z['status']=='separator' for z in rows('lecture'))
        S=[z for z in rows('cycles') if match(z) and z['scope']=='held']
        hits=[sum(int(z[a]) for z in S) for a in ('local','within')]
        hits.append(sum(int(z['constrained']) for z in rows('parite') if match(z) and z['readout']=='external16' and z['split']=='parity' and z['method']=='linear' and z['labels']=='actual'))
        s.append(f'<path d="M32 {t-27}H1008" stroke="#cbcfcf"/>')
        text(32,t+24,names[i],19,600)
        text(325,t+24,str(k)+' / 7',23,650,align='middle')
        text(473,t+24,r['degree'],29,750,'#007362','middle')
        for a,(v,c) in enumerate(zip(hits,['#995020','#375c89','#007362'])):
            y=t-9+a*25
            s.append(f'<rect x="580" y="{y}" width="348" height="15" rx="3" fill="#e6e5e0"/>')
            s.append(f'<rect x="580" y="{y}" width="{348*v/128}" height="15" rx="3" fill="{c}"/>')
            text(941,y+13,v,16,650,c)
    text(32,482,'À gauche, toutes les identités sont connues. Le degré concerne les biais de classe d’un score bilinéaire.',16)
    text(32,513,'À droite, la régression apprend sur 64 histoires. Les deux moitiés de parité sont testées à tour de rôle.',16)
    text(32,544,'Le deuxième lecteur connaît les 64 possibilités. Le troisième impose une seule utilisation de chacune.',16)
    s.append('</g></svg>')
    return ('\n'.join(s)+'\n').encode()
if __name__=='__main__':
    f=ROOT/'ordre.svg'
    if '--check' in sys.argv:assert render()==f.read_bytes()
    else:f.write_bytes(render())
