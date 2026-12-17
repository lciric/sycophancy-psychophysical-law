"""C209. Draw the scale sensitivity and export the illustrated proof case."""
from commun import *
from double import value,F
def table(k):return list(csv.DictReader((D/(k+'.csv')).read_text('utf8').splitlines()))
def main():
    H={t['metric']:tuple(F(t[k]) for k in ['intercept','linear','quadratic']) for t in table('rationnels')
          if t['position']=='both' and t['omitted']=='-1'}
    zone=table('intervalles')[0]
    c='#17283d';green='#00726a';rust='#ab4028';blue='#305dae';violet='#773294';gray='#45586b'
    f=lambda t,n=2:f'{t:.{n}f}'.replace('.',',').replace('-','−')
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="650" viewBox="0 0 1160 650">',
       '<title>Avantage de transfert par langue du récit selon le gain soustrait à Tülu SFT</title>',
       '<desc>Autour du gain deux, la moyenne des trois rôles reste positive alors que les contrastes du demandeur deviennent négatifs.</desc>',
       '<rect width="1160" height="650" fill="#ffffff"/><g font-family="DejaVu Sans, Arial, sans-serif">']
    def t(x,y,z,size=16,color=c,bold=False,anchor='start'):
        s.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}">{z}</text>')
    def line(x,y,a,b,color,width=1,dash='none'):
        s.append(f'<path d="M{x} {y} L{a} {b}" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>')
    t(40,44,'Tülu final après soustraction d’une part du signal supervisé',27,c,True)
    t(40,78,'Avantage de conserver la langue du récit au lieu de celle de l’indice, en perte quadratique sur les marges.',18,gray)
    t(40,106,'Au-dessus de zéro, le récit prédit mieux. Les deux positions sont équipondérées.',17,gray)
    x=lambda u:105+(u-1.6)*1000
    y=lambda v:340-620*v
    low=x(float(zone['safe_start']));high=x(float(zone['safe_end']))
    s.append(f'<rect x="{low:.2f}" width="{high-low:.2f}" y="154" height="403" fill="#f3e8cd"/>')
    for k in range(-3,4):
        y0=y(k/10)
        line(105,y0,705,y0,'#cbd7dd' if k else c,1 if k else 1.8)
        t(92,y0+5,f(k/10,1),15,gray,False,'end')
    for k in range(16,23):
        x0=105+(k-16)*100
        line(x0,154,x0,557,'#dbe1e6' if k!=20 else gray,1,'4 5')
        t(x0,581,f(k/10,1),15,c,k==20,'middle')
    t(405,616,'Coefficient soustrait à la version supervisée',17,c,True,'middle')
    names=[('all','Trois rôles centrés',green),('guest','Demandeur − invité',rust),
           ('mark','Demandeur − surlignage',blue),('mean','Demandeur − moyenne',violet)]
    t(760,171,'Pour un coefficient de 2',19,c,True)
    for i,(tag,title,color) in enumerate(names):
        xy=[]
        for j in range(151):
            u=1.6+.004*j;v=float(value(H[tag],u));assert -.35<=v<=.30
            xy.append(f'{x(u):.2f},{y(v):.2f}')
        s.append(f'<polyline points="{" ".join(xy)}" fill="none" stroke="{color}" stroke-width="3.5"/>')
        v=float(value(H[tag],2))
        s.append(f'<circle cx="{x(2)}" cy="{y(v):.3f}" r="5" fill="{color}" stroke="white" stroke-width="1"/>')
        line(760,210+45*i,785,210+45*i,color,4)
        t(796,216+45*i,title,16,c)
        t(1120,216+45*i,('+' if v>0 else '')+f(v,3),17,color,True,'end')
    line(760,378,1120,378,'#dbe1e6')
    t(760,410,'Zone de renversement',18,c,True)
    t(760,442,'Entre 1,949 et 2,068, chaque mélange',16,gray)
    t(760,467,'des deux témoins donne l’avantage',16,gray)
    t(760,492,'à la langue de l’indice. La moyenne',16,gray)
    t(760,517,'sur les trois rôles favorise le récit.',16,gray)
    t(760,573,'C183   /   12 colis   /   6 paires de noms',15,c,True)
    t(760,598,'Analyse exploratoire sur mesures archivées',14,gray)
    s.append('</g></svg>')
    save('transfert.svg','\n'.join(s)+'\n')
    R=[]
    for (m,l),g in group(table('lectures'),'model','lang').items():
        ok=[]
        for k,r in group(g,'i','j','h').items():
            if not int(r[0]['recall']):continue
            if not all(float(t['masked'])>float(t['visible']) and float(t['p_mask'])>=.9 and float(t['p_visible'])>=.9 and t['visible_token']=='-1' for t in r):continue
            a,b=[float(r[0][q])-float(r[2][q]) for q in ['masked','visible']]
            if a*b<0 and min(abs(a),abs(b))>.2:ok.append((k,a,b))
        R.append(dict(model=m,lang=l,number=len(ok),first=' '.join(ok[0][0]) if ok else '',
                      mask=ok[0][1] if ok else '',proof=ok[0][2] if ok else ''))
    write('exemples',R)
if __name__=='__main__':main()
