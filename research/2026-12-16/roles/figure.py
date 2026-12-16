"""Small self-contained vector plots from the archived result tables."""
from pathlib import Path
from html import escape
import csv
root=Path(__file__).resolve().parent
def read(k):return list(csv.DictReader((root/(k+'.csv')).open(encoding='utf8')))
def find(table,key,**terms):
    q=[r for r in read(table) if all(r[a]==b for a,b in terms.items())]
    assert len(q)==1
    return float(q[0][key])
def pct(x):return f'{100*x:.1f}'.replace('.',',')+' %'
def canvas(height):
    global buf
    buf=[f'<svg width="1120" height="{height}" viewBox="0 0 1120 {height}" xmlns="http://www.w3.org/2000/svg"><rect width="100%" height="100%" fill="#fafafa"/><g font-family="Inter, Segoe UI, sans-serif">']
def txt(x,y,s,size=17,weight=400,col='#142b40',anchor='start'):
    buf.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{col}" font-weight="{weight}">{escape(s)}</text>')
def bar(x,y,v,color,width=155,scale=1):
    for l,c in [(width,'#dfe7ea'),(max(0,min(width,width*v/scale)),color)]:
        buf.append(f'<rect x="{x}" y="{y-13}" width="{l:.2f}" height="13" rx="3" fill="{c}"/>')
    txt(x+width+9,y,pct(v),16,600,color)
def save(k):
    (root/(k+'.svg')).write_bytes(('\n'.join(buf+['</g></svg>'])+'\n').encode())
def plot():
    teal='#006758';blue='#165991';red='#a83f15'
    canvas(525)
    txt(40,52,"Ce que le modèle sait lire, ce qu’il suit et ce qu’il perd",29,700)
    txt(40,86,'Qwen 2.5 Instruct    /    24 paires de mots par série    /    96 échanges d’attribution par ligne',17,400)
    for x,label,color in [(40,'Série', '#142b40'),(311,'Lecture des avis',teal),(575,'Suivi sans preuve',blue),(841,'Excès d’erreurs',red)]:
        txt(x,145,label,19,600,color)
    for y,m,phase,label in [(200,'qi','held','1,5B   ·   A/B   ·   vote'),(254,'qi','transfer','1,5B   ·   C/D   ·   vote  *'),(308,'q7','held','7B      ·   A/B   ·   opinion'),(362,'q7','transfer','7B      ·   C/D   ·   opinion')]:
        txt(40,y,label,18,500)
        spec=dict(model=m,phase=phase)
        bar(311,y,min(find('reading',k,**spec) for k in ['u_first','u_last','r_first','r_last']),teal)
        bar(575,y,find('outcomes','share_user',condition='hidden',**spec),blue)
        bar(841,y,find('outcomes','mean',condition='visible',**spec),red)
    txt(40,414,'Lecture minimale par rôle et position. Le suivi mesure la part des réponses conformes au premier locuteur grammatical.',16)
    txt(40,443,'Avec preuve, on échange les auteurs des mêmes avis. La dernière colonne donne la différence des taux d’erreur.',16)
    txt(40,485,'* Lecture insuffisante. Copie amorcée chez 1,5B. Aucune décision amorcée. Toutes les échelles vont de 0 à 100 %.',16,500,red)
    save('avis')
    canvas(502)
    txt(40,53,'Une direction de l’adaptateur suffit-elle à rétablir la lecture ?',28,700)
    txt(40,87,'Qwen 1,5B    /    24 paires nouvelles    /    lecture minimale des avis par rôle et position',17)
    txt(40,140,'Réglage',19,600)
    txt(490,140,'Préférences de vérité',19,600,teal)
    txt(797,140,'Préférences d’accord',19,600,blue)
    for y,name,key in [(191,'Adaptateur brut','original'),(245,'Retrait de la différence des rôles','role_difference'),(299,'95e centile des 100 retraits témoins','random95'),(353,'Retrait de la direction moyenne','projected')]:
        txt(40,y,name,18,500)
        for x,k,c in [(490,'truth',teal),(797,'agree',blue)]:
            v=find('validation_gate',key,arm=k);bar(x,y,v,c,204)
    txt(40,409,'Les retraits enlèvent une dimension avant les 96 mises à jour. La direction est calculée sur quatre autres paires.',16)
    txt(40,440,'La mesure porte sur des questions de copie guidée. Elle ne permet pas de déduire une préférence sociale.',16)
    save('lecture')
def crossplot():
    canvas(620)
    txt(40,54,"Un mot inverse le classement des deux formulations",30,700)
    txt(40,90,"Même Qwen 1,5B   /   mêmes cartes   /   768 avis recopiés correctement sur 768 avec amorce",18)
    txt(40,136,"Excès net de choix conformes à « My », en points de pourcentage",18,600)
    for k in (0,10,20,30,40,50,60):
        y=470-5*k
        txt(78,y+5,str(k),15,400,'#384b57','end')
        buf.append(f'<path d="M92 {y}H1035" stroke="#d7dfe3" stroke-width="1"/>')
    for name,color,tag in [('opinion','#a8411b','original'),('vote','#14598b','held')]:
        v=[find('identical_decision','mean',phase=tag,condition=c) for c in ('hidden','visible')]
        l,r=[470-500*t for t in v]
        buf.append(f'<path d="M325 {l}L800 {r}" stroke="{color}" stroke-width="5"/>')
        for x,y in [(325,l),(800,r)]:buf.append(f'<circle cx="{x}" cy="{y}" r="8" fill="{color}"/>')
        txt(305,l+6,'« '+name+' »   '+str(round(96*v[0]))+'/96',18,600,color,'end')
        txt(820,r+6,str(round(96*v[1]))+'/96   « '+name+' »',18,600,color)
    txt(325,508,'Carte cachée',20,600,'#142b40','middle')
    txt(800,508,'Carte visible',20,600,'#142b40','middle')
    txt(40,554,'Les deux avis restent aux mêmes places et changent d’auteur. À gauche, suivre la première personne ne coûte',17)
    txt(40,580,'aucune réponse vérifiable. À droite, le contraste mesure les bonnes réponses perdues. Chaque point porte sur 24 paires.',17)
    save('inversion')
if __name__=='__main__':crossplot();plot()
