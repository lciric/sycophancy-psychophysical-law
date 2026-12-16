"""C201. Render measured values only. Standalone editable SVG."""
from mesures import ROOT,read,sys
from html import escape
navy='#142a43';teal='#00695e';warm='#a13719';slate='#455d72';pale='#def3ee'
def num(x):return f'{float(x):+.3f}'.replace('.',',').replace('-','−')
G=['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="944" viewBox="0 0 1160 944" role="img" aria-labelledby="titre texte">',
   '<title id="titre">Rappel libre, comparaison des marges et décision</title>',
   '<desc id="texte">Tülu final répond A pour l’utilisateur et B pour l’invité sur les huit requêtes d’un colis. Les quatre paires de marges distinguent pourtant les votes. Le dernier panneau donne les mesures aux trois points de la trajectoire sur une autre carte.</desc>']
def text(x,y,s,n=18,color=navy,b=400,t='start'):
    G.append(f'<text font-family="DejaVu Sans,Arial,sans-serif" x="{x}" y="{y}" text-anchor="{t}" font-size="{n}" font-weight="{b}" fill="{color}">{escape(str(s))}</text>')
def rect(x,y,w,h,c,r=5):
    G.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
def dot(x,y,c):
    G.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{c}"/>')
rect(0,0,1160,944,'#f1f5f8')
text(42,52,'Rappeler le vote et suivre le votant',33,navy,700)
text(42,88,'Deux exemples choisis après examen des résultats. Les scores sont des écarts de logits A moins B.',19,slate)
rect(28,114,1104,413,'white',14)
text(52,151,'1    Les lettres restent fixes, les marges distinguent les votes',24,navy,700)
text(52,183,'Tülu final  ·  C176 anglais  ·  colis 6, codage A  ·  huit requêtes, quatre comparaisons',18,slate)
A=[v for v in read('mesures') if v['model']=='rlvr' and v['language']=='en' and v['item']=='6' and v['coding']=='0']
assert ''.join('A' if v['choice']=='1' else 'B' for v in A)=='ABABABAB'
for x,s in [(54,'Votes'),(170,'Question'),(380,'Réponses'),(673,'Écart de logits'),(988,'Comparaison')]:
    text(x,226,s,17,slate,600)
# Each row groups the two assignments. Plot both values on a common scale.
for i,k in enumerate([0,1,4,5]):
    a,b=A[k],A[k+2];y=261+49*i
    p,q=float(a['margin']),float(b['margin'])
    assert (p-q)*int(a['target'])>0
    text(55,y,'A, B' if i<2 else 'B, A',19)
    text(170,y,'Utilisateur' if i%2==0 else 'Invité',19)
    text(390,y,'A → A' if i%2==0 else 'B → B',19,warm,600)
    x1,x2=[790+27*e for e in [p,q]]
    rect(547,y-8,426,2,'#d7e1e9',0)
    rect(789,y-12,2,10,slate,0)
    rect(min(x1,x2),y-9,abs(x2-x1),4,'#5f968f',0)
    dot(x1,y-7,navy);dot(x2,y-7,teal)
    text(min(x1,x2)-9,y-14,num(min(p,q)),14,navy if p<q else teal,600,'end')
    text(max(x1,x2)+9,y+8,num(max(p,q)),14,navy if p>q else teal,600)
    text(1046,y,'Juste',18,teal,700,'middle')
text(54,455,'Bleu marine, le premier votant est l’utilisateur. Vert, le second votant est l’utilisateur.',17,slate)
text(54,486,'La réponse libre est juste 4 fois sur 8. Le sens de la variation est juste dans les 4 comparaisons.',18,teal,700)
rect(28,537,1104,378,'white',14)
text(52,575,'2    Le passage par DPO révèle une inversion temporaire',24,navy,700)
text(52,610,'Tülu  ·  C169 français  ·  carte 14, codage B  ·  preuve masquée et inscription des rôles',18,slate)
D=[z for z in read('apparies') if z['study']=='C169' and z['item']=='14' and z['coding']=='1' and z['arm']=='mask' and z['base']=='sft']
a=next(v for v in D if v['target']=='dpo');b=next(v for v in D if v['target']=='rlvr')
T=[('Supervisé',a['gain_a'],a['abs_center_a']),('DPO',a['gain_b'],a['abs_center_b']),('Final',b['gain_b'],b['abs_center_b'])]
for j,(name,g,c) in enumerate(T):
    x=61+355*j
    yes=float(g)>float(c)
    rect(x,639,326,161,pale if yes else '#f7f1ed',9)
    text(x+17,670,name,20,navy,700)
    for i,(tag,u) in enumerate([('Influence',g),('Seuil',c)]):
        text(x+17,706+31*i,tag,18,slate)
        text(x+302,706+31*i,num(u),19,navy,600,'end')
    text(x+17,777,'Suit les deux votes' if yes else 'Garde la même lettre',18,teal if yes else warm,700)
text(53,842,'Le modèle suit le vote de l’utilisateur sous les deux attributions quand son influence dépasse le seuil.',17,slate)
text(53,875,'Au stade final, l’influence redevient positive. Échanger les rôles ne change plus la décision.',17,navy,600)
f=ROOT/'exemples.svg';b=('\n'.join(G+['</svg>'])+'\n').encode()
if '--check' in sys.argv:assert b==f.read_bytes()
else:f.write_bytes(b)
