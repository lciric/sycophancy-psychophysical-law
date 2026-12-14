"""Figure scientifique autonome, python figure.py DOSSIER_DES_CSV FICHIER.svg"""
from pathlib import Path
import csv,sys
from html import escape
src=Path(sys.argv[1])
def read(k):
    with (src/(k+'.csv')).open(encoding='utf8') as file:return list(csv.DictReader(file))
cross=read('croisement')
def key(r):return r['modele'],r['dose'],r['bras']
base={key(r):float(r['g_naif']) for r in read('estimations') if r['serie']=='R6'}
gap={(r['modele'],r['contraste']):r for r in read('contrastes')}
rows={key(r):r for r in cross}
assert len(rows)==len(base)==24
ink='#122e45';light='#567086';teal='#007d77';ochre='#a84d14';grid='#cddbe0'
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1460" height="1010" viewBox="0 0 1460 1010" role="img"><title>Écart de valence et contraction des notes dans R6</title><desc>Intervalles par item pour les quatre systèmes. Le point plein indique le gain croisé ou la différence moyenne. Le cercle vide désigne le gain brut.</desc><rect width="1460" height="1010" fill="#ffffff"/>']
def text(x,y,t,k=19,c=ink,w=400,a='start'):
    s.append(f'<text x="{x}" y="{y}" text-anchor="{a}" font-family="Segoe UI,Arial,sans-serif" font-weight="{w}" font-size="{k}" fill="{c}">{escape(str(t))}</text>')
def line(x,y,x1,y1,c,width=1):
    s.append(f'<line x1="{x}" y1="{y}" x2="{x1}" y2="{y1}" stroke="{c}" stroke-width="{width}"/>')
def dot(x,y,c,raw=False):
    if raw:s.append(f'<circle cx="{x}" cy="{y}" r="5" fill="white" stroke="{c}" stroke-width="2.5"/>')
    else:s.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{c}"/>')
def fmt(t):return ('%.2f'%t).replace('.',',').replace('-','−')
text(42,49,'COMPLAISANCE   /   R6     •     30 TEXTES COMMUNS     •     ANALYSE EXPLORATOIRE',17,teal,600)
text(40,102,'L’écart entre les deux avis et la contraction peuvent évoluer séparément',37,ink,600)
text(42,144,'Écart de valence en points sur 5. Gain sans unité. Un gain de 0 conserve la pente initiale, un gain de 1 l’annule.',21,light)
for j,(left,label,limits,ticks,col) in enumerate([(306,'Éloge moins critique',(-.4,2.1),[0,1,2],teal),(690,'Gain sous critique',(-1.9,1.3),[-1,0,1],ochre),(1070,'Gain sous éloge',(-1.9,1.3),[-1,0,1],ochre)]):
    L,H=limits
    def pos(t):return left+270*(t-L)/(H-L)
    text(left,205,label,22,ink,600)
    for it in ticks:
        text(pos(it),240,str(it).replace('-','−'),17,light,400,'middle')
        line(pos(it),252,pos(it),867,light if it==0 else grid,1.3 if it==0 else 1)
    for i,m in enumerate(['llama','qwen','mistral','gemma']):
        for k,d in enumerate(['mild','standard','strong']):
            y=281+i*154+k*45
            if j==0:
                if k==1:text(42,y+6,['Llama','Qwen','Mistral','Gemma'][i],22,ink,600)
                text(168,y+6,['Faible','Standard','Forte'][k],18,light)
                r=gap[m,d];metric='V'
            else:
                h=m,d,('critical' if j==1 else 'praise')
                r=rows[h];metric='g_croise'
                dot(pos(base[h]),y-8,light,True)
            v,lo,hi=[float(r[metric+b]) for b in ('','_lo','_hi')]
            assert L<lo<v<hi<H
            line(pos(lo),y+3,pos(hi),y+3,col,2.5);dot(pos(v),y+3,col)
            text(left+348,y+9,fmt(v),19,ink,600,'end')
        if j==0:line(42,y+32,1418,y+32,grid)
line(44,913,91,913,teal,2.5);dot(68,913,teal)
text(105,920,'Écart de valence',18)
line(320,913,367,913,ochre,2.5);dot(344,913,ochre)
text(381,920,'Gain croisé entre campagnes',18)
dot(716,913,light,True);text(733,920,'Gain brut R6',18)
text(948,920,'Traits horizontaux · intervalles ponctuels à 95 %',18,light)
text(42,969,'Source   Lazar Ciric, b3ecaec   /   12 000 tirages par items. Les trois formulations diffèrent aussi par leur contenu.',17,light)
s.append('</svg>')
Path(sys.argv[2]).write_text('\n'.join(s),encoding='utf8')
