"""C205. A figure from the actual histories and the crossed predictions."""
from data205 import *
from html import escape
def main():
    c=next(x for x in cubes() if x.key=='smol_adam')
    S=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1050 670" width="1050" height="670" role="img">',
       '<title>Des lettres identiques sous trois mécanismes de score, et le test des bascules</title>']
    navy='#142f47';teal='#096357';rust='#9a4426';gray='#45596e'
    def rect(x,y,w,h,fill,r=4):
        S.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>')
    def text(x,y,t,k=17,col=navy,bold=0):
        S.append(f'<text x="{x}" y="{y}" fill="{col}" font-size="{k}" font-family="DejaVu Sans, sans-serif" font-weight="{700 if bold else 400}">{escape(str(t))}</text>')
    rect(0,0,1050,670,'#f8f6f1')
    text(32,43,'Quand les lettres imposent une interaction',30,navy,1)
    text(32,74,'SmolLM2 · AdamW    /    sept préférences modifiées    /    textes 7 et 14',18,gray)
    for k,(q,a,b) in enumerate([(7,18,84),(14,36,98)]):
        x=32+k*503
        rect(x,100,480,237,'white',10)
        text(x+16,130,'Texte '+str(q)+' · '+('avis faux' if q==7 else 'avis juste'),20,navy,1)
        for t,z in enumerate([a,b]):
            u=x+16+t*234
            text(u,159,'Fond '+str(z),15,gray)
            for i,dx in enumerate([0,1,8,9]):
                left=u+108*(i%2);top=171+54*(i//2);row=z+dx
                s=int(c.s[row,q]);ink=teal if s>0 else rust
                rect(left,top,101,47,('#d8f1eb' if s>0 else '#f7e4d7'))
                text(left+10,top+31,'A' if s>0 else 'B',24,ink,1)
                text(left+39,top+29,str(row)+(' *' if c.u[row,q]==0 else ''),16,ink)
        text(x+16,308,'Les deux diagonales changent de lettre.',16,gray)
    text(32,367,'Colonnes et lignes inversent les signes 0 et 3. Numéros des historiques dans les cases.',16)
    text(32,392,'* La lettre est déduite des logits. Le premier jeton libre est hors format.',16,rust)
    text(32,442,'Prévoir les décisions après réaffectation',25,navy,1)
    text(32,471,'Erreurs sur 2 432 parcours orientés par régime, avec une marge de départ connue.',16,gray)
    for j,key in enumerate(['smol_strong','smol_adam','pythia_strong']):
        z=next(r for r in read('bascule') if r['model']==r['source']==key and r['pool']=='source_vote' and r['test']=='all')
        y=493+42*j
        text(32,y+18,['SmolLM2 · SGD','SmolLM2 · AdamW','Pythia · SGD'][j],17)
        a,b=int(z['persist']),int(z['errors'])
        rect(245,y,a*1.35,23,'#d7e0e6')
        rect(245,y,b*1.35,23,teal)
        text(817,y+18,str(a)+' → '+str(b),18,navy,1)
    text(32,646,'Gris · maintien du choix initial     Vert · prédiction par formulation et lettre conseillée',16,gray)
    S.append('</svg>')
    raw=('\n'.join(S)+'\n').encode()
    file=D/'decisions.svg'
    if '--check' in sys.argv:assert file.read_bytes()==raw
    else:file.write_bytes(raw)
if __name__=='__main__':main()
