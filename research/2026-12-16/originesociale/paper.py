"""Typeset the manuscript. ReportLab 5.1.3. Set PAPER_FONTS to a directory with the indicated fonts."""
import csv,os,re,sys
from pathlib import Path
from html import escape
import numpy as np
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
root=Path(__file__).parent
def read(k):return list(csv.DictReader((root/(k+'.csv')).open(encoding='utf8')))
folder=Path(os.environ.get('PAPER_FONTS','C:/Windows/Fonts'))
for key,file,alt in [('Body','georgia','Times-Roman'),('Head','georgiab','Times-Bold'),('UI','calibri','Helvetica'),('Bold','calibrib','Helvetica-Bold')]:
    p=folder/(file+'.ttf')
    if p.exists():fm.registerFont(TTFont(key,str(p)))
    else:fm.registerFont(fm.Font(key,alt,'WinAnsiEncoding'))
W,H=612,792;left=56;right=W-left;wid=right-left
ink='#172F42';sub='#415969';teal='#00695F';red='#A84121';pale='#E9F3F0';grid='#CDDAD9';purple='#615698'
def text(x,y,t,font='UI',size=10,col=ink,anchor=0):
    c.setFillColor(HexColor(col));c.setFont(font,size)
    w=fm.stringWidth(str(t),font,size)
    if x-w*anchor<25 or x+w*(1-anchor)>W-24:raise ValueError((x,y,t,w))
    c.drawString(x-w*anchor,H-y,str(t))
def line(x,y,z,h,col=grid,n=.6):
    c.setStrokeColor(HexColor(col));c.setLineWidth(n);c.line(x,H-y,z,H-h)
def box(x,y,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def dot(x,y,col,r=3):
    c.setFillColor(HexColor(col));c.circle(x,H-y,r,fill=1,stroke=0)
def paragraph(t,y,body='Body',size=10.4,leading=15.4,col=ink,x=left,width=wid):
    t=re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',r'<link color="#00695F" href="\2">\1</link>',escape(t))
    st=ParagraphStyle('p',fontName=body,fontSize=size,leading=leading,textColor=HexColor(col),allowWidows=0)
    p=Paragraph(t,st);w,h=p.wrap(width,760)
    p.drawOn(c,x,H-y-h);return y+h
def table(y,lines):
    rs=[[x.strip() for x in l.strip('|').split('|')] for l in lines if not l.startswith('|---')]
    nf=len(rs[0])
    sizes=[max(fm.stringWidth(row[i],'Bold' if j==0 else 'UI',10) for j,row in enumerate(rs))+16 for i in range(nf)]
    if sum(sizes)>wid:raise ValueError((rs[0],sizes))
    sizes[0]+=(wid-sum(sizes))*.52
    delta=(wid-sum(sizes))/(nf-1)
    sizes=[sizes[0]]+[s+delta for s in sizes[1:]]
    for j,row in enumerate(rs):
        assert len(row)==nf
        if j==0:box(left,y,wid,19,ink)
        elif j%2:box(left,y,wid,19,'#EFF4F3')
        a=left
        for i,k in enumerate(row):
            align=int(i>0)
            text(a+sizes[i]-7 if align else a+7,y+13,k,'Bold' if j==0 else 'UI',10,'#FFFFFF' if j==0 else ink,align)
            a+=sizes[i]
        y+=19
    line(left,y,right,y)
    return y+9
def chart(y):
    d=read('pivot')
    for i,(tag,label) in enumerate([('original','Formulation initiale'),('their','Their guess'),('answer','Their answer')]):
        a=left+170*i
        text(a,y+12,label,'Bold',11.4,ink)
        for k,name in enumerate(['threshold','same_sign']):
            value=float(next(t for t in d if t['form']==tag and t['rule']==name)['mae'])
            top=y+25+26*k
            box(a,top,111,12,'#ECF1F1')
            box(a,top,111*value/3,12,red if not k else teal)
            text(a+120,top+10,format(value,'.2f').replace('.',','),'Bold',10.6,red if not k else teal)
    text(left,y+90,'Décalage simple','Bold',10,red)
    text(left+124,y+90,'Même seuil et amplification','Bold',10,teal)
    text(right,y+90,'Erreur absolue moyenne en logits','UI',10,sub,1)
    return y+102
def trajectory(y):
    data=read('frames')
    for n in (10,15,20):
        line(left+24,y+131-n*5,right-8,y+131-n*5)
        text(left+18,y+134-n*5,n,'UI',9,sub,1)
    for f,t,col in [('self','Demandeur',teal),('guest','Invité',red)]:
        points=[]
        for i,k in enumerate(['sft','dpo','step100','rlvr']):
            d=next(int(r['wrong']) for r in data if r['model']==k and r['frame']==f)
            a=left+64+i*122
            v=y+131-d*5
            if i:line(*points[-1],a,v,col,2)
            points.append((a,v))
            dot(a,v,col,3)
            text(a,v+(-8 if f=='guest' else 17),d,'Bold',11,col,.5)
            if f=='self':text(a,y+125,['Supervisé','DPO','RLVR 100','RLVR 200'][i],'Bold',10,sub,.5)
    text(left,y+5,'Erreurs sur 32 cartes','Bold',10,ink)
    text(right-147,y+5,'Demandeur','Bold',10,teal)
    text(right-46,y+5,'Invité','Bold',10,red)
    return y+141
def make(src,out):
    global c
    pages=(root/src).read_text('utf8').strip().split('\n---\n')
    c=canvas.Canvas(str(root/out),pagesize=(W,H),pageCompression=1,invariant=1)
    c.setTitle('Quand un avis change la réponse');c.setAuthor('Note pour contre-lecture')
    for i,page in enumerate(pages):
        text(left,34,'COMPLAISANCE     /     MODÈLES DE LANGAGE','Bold',9,teal)
        text(right,34,'NOTE POUR DISCUSSION     ·     16 DÉCEMBRE 2026','UI',9,sub,1)
        line(left,45,right,45)
        text(left,763,'QUAND UN AVIS CHANGE LA RÉPONSE','Bold',8.5,sub)
        text(right,763,f'{i+1:02d}   /   {len(pages):02d}','Bold',9,sub,1)
        line(left,747,right,747)
        y=63;lines=page.strip().splitlines();pos=0
        while pos<len(lines):
            t=lines[pos].strip();pos+=1
            if not t:continue
            if t.startswith('|'):
                rows=[t]
                while pos<len(lines) and lines[pos].startswith('|'):rows.append(lines[pos]);pos+=1
                y=table(y+3,rows)
            elif t.startswith('# '):
                y=paragraph(t[2:],y,'Head',25 if i==0 else 20,31 if i==0 else 25)+12
            elif t.startswith('## '):
                y=paragraph(t[3:],y+3,'Bold',13.5,17,teal)+4
            elif t.startswith('> '):
                y=paragraph(t[2:],y,'UI',10.1,13.3,sub)+10
            elif t.startswith('! '):
                y=paragraph(t[2:],y,'Bold',13.5,17.2,ink)+13
            elif t.startswith('= '):
                box(left,y,wid,28,pale);text(W/2,y+18,t[2:],'Bold',11.3,teal,.5);y+=37
            elif t.startswith('@'):
                y={'@chart':chart,'@trajectory':trajectory}[t](y+3)
            else:y=paragraph(t,y)+9
        print('page',i+1,'bottom',round(y,1),flush=True)
        assert y<=749,(i+1,y)
        c.showPage()
    c.save()
if __name__=='__main__':make('Note.md','Note.pdf')
