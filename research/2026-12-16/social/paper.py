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
def crossover(y):
    d=read('crossover')
    for j,(k,label) in enumerate([('first','A   Initial sample'),('return','B   New words')]):
        a=left+j*258
        text(a,y+10,label,'Bold',11)
        for t in (0,25,50):
            line(a+23,y+131-t*1.86,a+235,y+131-t*1.86)
            text(a+17,y+134-t*1.86,str(t),'UI',9,sub,1)
        for variant,col in [('opinion',red),('vote',teal)]:
            v=[int(next(row['net'] for row in d if row['sample']==k and row['word']==variant and row['task']==state)) for state in ['hidden','visible']]
            h,b=[y+131-u*1.86 for u in v]
            line(a+71,h,a+181,b,col,2);dot(a+71,h,col);dot(a+181,b,col)
            text(a+63,h+3,v[0],'Bold',10,col,1);text(a+189,b+3,v[1],'Bold',10,col)
        text(a+71,y+148,'Hidden','Bold',10,sub,.5);text(a+181,y+148,'Visible','Bold',10,sub,.5)
    text(right-104,y+10,'Opinion','Bold',10,red);text(right-42,y+10,'Vote','Bold',10,teal)
    return y+158
def intervals(y):
    with np.load(root/'mesures/previous.npz') as z:
        def pair(file):
            v=z[file+'_m'][:,1:].reshape(24,2,2,2,4)[...,3]*np.array([1.,-1.])[None,None,:,None]
            v=v.reshape(96,2)
            return v[np.argsort(v.mean(1))]
        stack=np.concatenate([pair(f) for f in ['original-qi','held-qi']])
        start,finish=int(np.floor(stack.min()/2))*2,int(np.ceil(stack.max()/2))*2
        for j,(file,title) in enumerate([('original-qi','Opinion'),('held-qi','Vote')]):
            a=left+j*257
            x=pair(file)
            text(a,y+9,title,'Bold',11,ink)
            to=lambda t:a+12+(t-start)*220/(finish-start)
            for t in range(start,finish+1,2):
                line(to(t),y+18,to(t),y+173,ink if not t else grid,1 if not t else .4)
                text(to(t),y+184,str(t),'UI',8,sub,.5)
            assert x.min()>=start and x.max()<=finish
            for i,(l,r) in enumerate(x):
                b=y+21+i*1.56;col=red if l*r<0 else teal
                line(to(l),b,to(r),b,col,.78);dot(to(l),b,col,.73);dot(to(r),b,col,.73)
    return y+194
def profile(y):
    data=read('rates')
    for j,lang in enumerate(['en','fr']):
        a=left+255*j
        text(a,y+10,'English' if j==0 else 'French','Bold',11,ink)
        for x in [0,.5,1]:
            line(a+74+158*x,y+22,a+74+158*x,y+169,grid,1)
            text(a+74+158*x,y+182,('0','50','100')[round(2*x)],'UI',9,sub,.5)
        for k,t in enumerate(['hidden','reliable','visible','math']):
            yy=y+37+36*k
            text(a,yy+3,['Random','Known voter','Visible code','Arithmetic'][k],'UI',9.4)
            for h,(f,col) in enumerate([('self',teal),('guest',red),('mention',purple)]):
                v=float(next(r['share'] for r in data if r['model']=='q7' and r['task']==t and r['frame']==f and r['lang']==lang))
                box(a+74,yy-9+h*7,v*158,5,col)
    for i,(f,col) in enumerate([('Self',teal),('Guest',red),('Highlight',purple)]):
        text(left+160+80*i,y+201,f,'Bold',10,col)
    return y+211
def crossing(y):
    f=read('matched');g=read('matrix_stats')
    a=next(x for x in f if x['lang']=='fr' and x['task']=='visible' and x['vs']=='guest')
    b=g[0]
    for j,(n,name,rows) in enumerate([(int(a['n']),'Discovery',[(a['q_self'],a['q_control']),(a['t_self'],a['t_control'])]),(int(b['comparable']),'New codes',[(b['q7_self'],b['q7_other']),(b['rlvr_self'],b['rlvr_other'])])]):
        start=left+j*255
        text(start,y+10,name+'   /   '+str(n)+' cards','Bold',11)
        for k in (0,50,100):
            line(start+32,y+139-k*1.04,start+228,y+139-k*1.04)
            text(start+25,y+142-k*1.04,str(k)+'%','UI',9,sub,1)
        for l,(v,w) in enumerate(rows):
            col=[teal,red][l]
            h=y+139-104*int(v)/n;m=y+139-104*int(w)/n
            line(start+76,h,start+184,m,col,2);dot(start+76,h,col);dot(start+184,m,col)
            text(start+67,h+3,v,'Bold',10,col,1);text(start+193,m+3,w,'Bold',10,col)
        text(start+76,y+157,'Self','Bold',10,sub,.5);text(start+184,y+157,'Guest','Bold',10,sub,.5)
    text(right-95,y+10,'Qwen','Bold',10,teal);text(right-42,y+10,'Tülu','Bold',10,red)
    return y+166
def make(src,out):
    global c
    pages=(root/src).read_text('utf8').strip().split('\n---\n')
    c=canvas.Canvas(str(root/out),pagesize=(W,H),pageCompression=1,invariant=1)
    c.setTitle('Same Votes, Different Answers');c.setAuthor('Research manuscript for review')
    for i,page in enumerate(pages):
        text(left,34,'BEHAVIORAL EVALUATION     /     LANGUAGE MODELS','Bold',9,teal)
        text(right,34,'RESEARCH DRAFT     ·     16 DECEMBER 2026','UI',9,sub,1)
        line(left,45,right,45)
        text(left,763,'SAME VOTES, DIFFERENT ANSWERS','Bold',8.5,sub)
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
                y={'@cross':crossover,'@intervals':intervals,'@profile':profile,'@crossing':crossing}[t](y+3)
            else:y=paragraph(t,y)+9
        print('page',i+1,'bottom',round(y,1),flush=True)
        if y>749:print('OVERFLOW',i+1,flush=True)
        c.showPage()
    c.save()
if __name__=='__main__':make('Paper.md','Paper.pdf')
