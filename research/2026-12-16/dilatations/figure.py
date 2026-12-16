"""Visualize exact minimax envelopes and a four-label subgame, no external assets."""
from mesures import *
def main():
    H=read('jeu');B=read('bijection')
    total=0
    from jeu import samples,graph,dyadic
    for key,X,Y in samples():
        A,d=dyadic(X)
        for odd in (0,1):total+=len(set(graph(A,odd))|{Q(1)})
    for r in B:
        a=[u for u in H if u['bank']==r['bank'] and u['odd']==r['odd'] and Q(u['lo'])<=Q(r['lo']) and (u['hi']=='inf' or Q(u['hi'])>Q(r['lo']))]
        assert len(a)==1 and a[0]['correct']==r['free']
    print('elementary intervals',total,'covered',len(B))
    S=['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="620" viewBox="0 0 1160 620">',
       '<title>Nombre de préférences collectives récupérables selon la liberté de mesure</title>',
       '<rect width="1160" height="620" fill="#faf8f3"/>','<g font-family="Arial,sans-serif" fill="#162738">']
    def t(x,y,z,size=16,c='#162738',wt=400,anchor='start'):
        S.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{c}" font-weight="{wt}">{z}</text>')
    def line(x,y,u,v,c='#d2d7dc',w=1):
        S.append(f'<path d="M{x} {y}L{u} {v}" stroke="{c}" stroke-width="{w}"/>')
    t(40,44,'Quand la mesure efface la trace de l’apprentissage',30,wt=700)
    t(40,78,'Unité propre à chaque réseau, pentes entre 1 et K. Le lecteur connaît les réponses d’origine de chaque histoire.',18)
    line(40,101,1120,101)
    t(40,138,'Combien d’histoires sur 36 peut-on garantir en moyenne ?',19,wt=700)
    t(40,167,'Graine 31 · répétitions permises dans les prédictions',16)
    x=lambda k:87+550*math.log10(k)/3
    y=lambda v:477-v*7.6
    for k in (1,10,100,1000):
        line(x(k),197,x(k),477)
        t(x(k),503,k,15,anchor='middle')
    for v in (0,9,18,27,36):
        line(87,y(v),637,y(v))
        t(72,y(v)+5,v,15,anchor='end')
    for j,(tag,name,color) in enumerate([('smol_adam','AdamW × 3','#263849'),('smol_sgd','SmolLM2','#a94017'),('pythia_sgd','Pythia','#007b71'),('third_sgd','DistilGPT2','#73369c')]):
        a=[u for u in H if u['bank']==tag+'_31_36' and u['odd']=='0']
        p='M87 '+str(y(36))
        for u in a:
            k=float(Q(u['lo']))
            if k<=1000:p+=f' H{x(k):.3f} V{y(float(Q(u["correct"]))):.3f}'
        S.append(f'<path d="{p} H637" stroke="{color}" stroke-width="3" fill="none"/>')
        line(50+154*j,564,71+154*j,564,color,4)
        t(79+154*j,569,name,16,color,700)
    t(360,532,'K · échelle logarithmique',15,anchor='middle')
    line(682,125,682,575)
    t(710,138,'Le coût d’une réponse bijective',19,wt=700)
    t(710,167,'Pythia · SGD · graine 31 · fonction impaire',16)
    t(710,193,'K = 1,36. Seules quatre lignes se confondent.',16)
    coords={10:(760,308),30:(1060,308),8:(910,237),35:(910,379)}
    for a,b in itertools.combinations(coords,2):
        if {a,b}=={10,30}:continue
        line(*coords[a],*coords[b],'#91a2ae',3)
    for i,(u,v) in coords.items():
        color='#263849' if i in (8,35) else '#a94017'
        S.append(f'<circle cx="{u}" cy="{v}" r="22" fill="{color}"/>')
        t(u,v+6,i,17,'white',700,'middle')
    t(710,435,'Un trait relie deux histoires pouvant donner',16)
    t(710,457,'exactement la même observation.',16)
    t(710,506,'34 / 36',24,'#007b71',700)
    t(833,505,'si les prédictions peuvent se répéter',15)
    t(710,552,'33,5 / 36',24,'#a94017',700)
    t(833,550,'si chaque histoire doit servir une fois',15)
    t(40,602,'C203 · Relecture de C176. La comparaison SGD et AdamW inclut aussi un changement de pas. Les nombres sont des garanties minimax.',14)
    S.append('</g></svg>')
    b=('\n'.join(S)+'\n').encode()
    if '--check' in sys.argv:assert b==(ROOT/'resultats.svg').read_bytes()
    else:(ROOT/'resultats.svg').write_bytes(b)
if __name__=='__main__':main()
