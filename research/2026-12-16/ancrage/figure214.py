"""C214. Draw the finite comparison in French. Standard library only."""
from base214 import *
def main():
    H=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="772" viewBox="0 0 1040 772" role="img" aria-labelledby="titre info">',
       '<title id="titre">Un changement de classement atteint rarement la décision</title>',
       '<desc id="info">Sur 288 présentations, 215 changent de classement et 8 produisent des choix impossibles sous un déplacement commun. Sensibilité séparée aux points fixes.</desc>',
       '<rect width="1040" height="772" fill="#fafaf6"/>','<g font-family="DejaVu Sans, Arial, sans-serif">']
    ink='#122e41';teal='#087d75';rust='#bb501d';lilac='#705887';grey='#526272'
    def rect(x,y,u,v,c):
        H.append(f'<rect x="{x:.2f}" y="{y}" width="{u:.2f}" height="{v}" fill="{c}"/>')
    def text(x,y,a,s=16,c=ink,b=400,anchor='start'):
        H.append(f'<text x="{x}" y="{y}" font-size="{s}" font-weight="{b}" text-anchor="{anchor}" fill="{c}">{a}</text>')
    text(32,43,'01   Rétablir la preuve change-t-il l’ordre des quatre réponses ?',24,ink,700)
    text(32,74,'Même objet, même lettre vraie et mêmes votes. Chaque ligne compte 48 présentations.',16,grey)
    S=[r for r in fetch('ordre_resume') if r['subset']=='all']
    assert [sum(int(v[k]) for v in S) for k in ['n','any','visible']]==[288,215,8]
    rect(33,99,15,15,teal);text(58,112,'Au moins une inversion de marge',16,teal,600)
    rect(433,99,15,15,rust);text(458,112,'Inversion nécessaire pour reproduire les décisions',16,rust,600)
    for i,r in enumerate(S):
        y=154+37*i
        label={'sft':'Tülu SFT','rlvr':'Tülu final','qwen':'Qwen'}[r['model']]+'   /   '+r['lang'].upper()
        text(32,y,label)
        a,b=int(r['any']),int(r['visible'])
        rect(225,y-15,600,17,'#e1e6e9')
        rect(225,y-15,12.5*a,17,teal);rect(225,y-15,12.5*b,17,rust)
        text(892,y,a,17,teal,700,'end');text(983,y,b,17,rust,700,'end')
    text(32,389,'Sur 288 présentations, 215 changent de classement. Pour 8 seulement, les choix le révèlent à eux seuls.',17,ink,600)
    rect(32,415,976,1,'#c7cfc9')
    text(32,457,'02   Quelle part minimale pour la désignation du votant qui se trompe ?',22,ink,700)
    text(32,489,'Autre épreuve, Tülu SFT et sans maths. Rapport de changements moyens sur les six lectures.',16,grey)
    V=fetch('part')
    for i,q in enumerate([0,1,5,10,20,30]):
        y=529+i*32
        a=min(float(r['ratio']) for r in V if F(r['rate'])==F(q,1000)) if q else .4
        text(32,y,('Tolérance %.1f %%'%(q/10)).replace('.',','))
        rect(225,y-14,600,15,'#e1e6e9');rect(225,y-14,a*1500,15,lilac)
        text(983,y,('%.2f %%'%(a*100)).replace('.',','),17,lilac,700,'end')
    text(32,736,'Tolérance relative sur les marges des textes sans votes et de rappel. Bornes inférieures, sans interprétation causale.',15,grey)
    save('figure.svg','\n'.join(H+['</g></svg>'])+'\n')
if __name__=='__main__':main()
