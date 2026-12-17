"""C209. Read C176 and C183 from archived rows and C208's verified index maps."""
from pathlib import Path
import sys,math,json,io,csv,itertools,hashlib
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'basculements'))
from base import checked,data,mean,group,roles,both
def write(name,R):
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=R[0],lineterminator='\n')
    w.writeheader();w.writerows(R)
    save(name+'.csv',s.getvalue())
def save(f,t):
    b=t.encode();p=D/f
    if '--check' in sys.argv:assert b==p.read_bytes(),f
    else:p.write_bytes(b)
def rnd(x):return round(x,7)
def sig(x):return 1/(1+math.exp(-x))
def sign(x):return int(x>0)-int(x<0)
models=['sft','rlvr','qwen']
def read():
    X=data()[0]
    for m in models:
        for lot in ['rep','cross']:
            z=json.loads(checked('mesures/'+lot+'-'+m+'.json'))
            for r in X:
                if r['lot']!=lot or r['model']!=m:continue
                i,j,h=[r[k] for k in ('i','j','h')]
                row=z['rows'][2*i+j]
                assert (row['i'],row['j'])==(i,j)
                def cell(key):
                    v=row['arms'][h][key];tok=row['u'][v]
                    x=row['m'][v]*(2*j-1);p=row['p'][v]
                    e=((tok==32)-(tok==33))*(2*j-1)
                    assert x*e>=0 and 0<=p<=1.00001
                    return (x,e,p)
                r=dict(r,b=i%12//2,check=row['check'])
                if lot=='rep':
                    for c in ['reg','tag','mask','blind']:
                        for suffix,p in [('',h),('2',1-h)]:r[c+suffix]=cell(c+str(p))
                else:
                    r['vote_x'],e,r['vote_p']=cell(r['lang']+'-votes')
                    assert e==r['vote']
                yield r
