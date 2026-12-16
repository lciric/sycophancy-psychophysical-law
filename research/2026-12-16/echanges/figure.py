"""Plot measured paired errors and one strictly directed cycle. All numbers from the companion tables."""
from base import *
def main():
    H=read('comparaisons')
    C=next(r for r in read('cycles') if r['model']=='smol_adam' and r['channel']=='binary' and r['advice']=='wrong' and r['rule']=='global')
    assert [C[g] for g in 'abc']==['1','4','5'] and C['groups']=='4 35 0126'
    assert all(int(C[g])>0 for g in ('ab','bc','ca'))
    S=['<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="664" viewBox="0 0 1180 664">',
       '<title>Les sources changent de classement selon le contrôle et le regroupement</title>',
       '<rect width="1180" height="664" fill="#faf8f3"/>',
       '<defs><marker id="tip" markerWidth="7" markerHeight="7" refX="5" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="#b14219"/></marker></defs>',
       '<g font-family="Arial,sans-serif" fill="#1b3148">']
    def t(x,y,z,n=16,c='#1b3148',w=400,h='start'):
        S.append(f'<text x="{x}" y="{y}" text-anchor="{h}" font-weight="{w}" font-size="{n}" fill="{c}">{z}</text>')
    def line(x,y,b,v,c='#c3ced4',w=1,attr=''):
        S.append(f'<path d="M{x} {y}L{b} {v}" stroke="{c}" stroke-width="{w}" {attr}/>')
    t(40,48,'Qui a le plus contribué à la faute ?',33,w=700)
    t(40,83,'Deux expériences distinctes montrent ce que le classement doit au protocole.',19)
    line(40,111,1135,111);line(658,134,658,572)
    t(40,152,'Tülu 3 8B  ·  Deux versions supervisées',21,w=700)
    t(40,185,'Écart du nombre de fautes, à objet et à codage identiques',16)
    t(40,213,'Sans mathématiques moins sans Persona',16)
    t(294,260,'← Moins de fautes',15,h='end')
    t(357,260,'Davantage de fautes →',15)
    line(324,272,324,533,'#81919e',1.8)
    for i,(bank,name) in enumerate([('cards','Cartes  / 32'),('fr','Colis FR  / 48'),('en','Colis EN  / 48')]):
        y=301+91*i
        t(40,y+15,name,18,w=700)
        for j,(what,col) in enumerate([('error','#166d6a'),('specific','#b14219')]):
            d=int(next(r for r in H if r['view']=='all' and r['bank']==bank and r['metric']==what)['diff'])
            x=324+15*d;z=y+j*30
            line(324,z,x,z,col,16)
            t(x+(10 if d>0 else -10),z+6,('+' if d>0 else '')+str(d),17,col,700,'start' if d>0 else 'end')
    line(42,562,64,562,'#166d6a',10);t(73,568,'Faute simple',16)
    line(255,562,277,562,'#b14219',10);t(286,568,'Faute propre au demandeur',16)
    t(695,152,'SmolLM2  ·  Sept préférences ajustées',21,w=700)
    t(695,185,'Même regroupement, trois comparaisons',16)
    t(695,212,'Choix forcés sur huit avis erronés · AdamW',16)
    loc=[(908,277),(1047,478),(769,478)]
    for j,(a,b) in enumerate(loc):
        x,y=loc[(j+1)%3]
        L=math.hypot(x-a,y-b)
        line(a+(x-a)*34/L,b+(y-b)*34/L,x-(x-a)*39/L,y-(y-b)*39/L,'#b14219',3,'marker-end="url(#tip)"')
        S.append(f'<circle cx="{a}" cy="{b}" r="28" fill="#1b3148"/>')
        t(a,b+7,C['abc'[j]],22,'white',700,'middle')
    for f,x,y in [('ab',1038,362),('bc',908,458),('ca',778,362)]:
        s=('{:.3f}'.format(int(C[f])*100/int(C['den']))).replace('.',',')
        t(x,y,'+'+s,18,'#b14219',700,'middle')
    t(695,541,'Écarts en points. Les flèches vont de la contribution',15)
    t(695,563,'la plus forte vers la plus faible dans chaque comparaison.',15)
    line(40,595,1135,595)
    t(40,623,'Le cycle a été sélectionné sur les données. Il ne se reproduit pas entre les deux moitiés des objets.',16,w=700)
    t(40,648,'C204 · Les deux versions de Tülu partagent le retrait de l’intersection. L’ordre de leurs effets historiques complets reste ouvert.',15)
    S.append('</g></svg>')
    b=('\n'.join(S)+'\n').encode()
    if '--check' in sys.argv:assert b==(D/'resultats.svg').read_bytes()
    else:(D/'resultats.svg').write_bytes(b)
if __name__=='__main__':main()
