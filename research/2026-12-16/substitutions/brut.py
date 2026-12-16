"""Short separate replay from archived JSON only. No imports from the assessment programs."""
from pathlib import Path
import math,csv,itertools,json,hashlib
from fractions import Fraction as Q
d=Path(__file__).resolve().parent
def read(folder,name):
    f='mesures/'+name+'.json'
    h={p:s for s,p in (s.split('  ',1) for s in (d.parent/folder/'SHA256SUMS').read_text('utf8').splitlines())}
    b=(d.parent/folder/f).read_bytes()
    assert h[f]==hashlib.sha256(b).hexdigest()
    return json.loads(b)
def det(a):
    if len(a)==1:return a[0][0]
    return sum((-1)**i*x*det([r[:i]+r[i+1:] for r in a[1:]]) for i,x in enumerate(a[0]))
def margin():
    for t,ix in [('sft-dpo',135),('dpo-rlvr',138)]:
        M=[read('generalisation','study-'+t+'-'+c)['rows'] for c in ('aa','ba','ab','bb')]
        u=[];e=[];p=[]
        for i in range(224):
            j,k=divmod(i,7)
            assert len({z[j]['short'] for z in M})==1
            q=[Q(z[j]['m'][k]) for z in M]
            a,b,c,f=q
            assert all((32 if v>0 else 33)==z[j]['u'][k] for z,v in zip(M,q))
            if i==ix:assert (c-a)*(f-b)<0
            assert (337*b+279*c-309*a)*f>0
            if (b+c-a)*f<=0:e.append(i)
            p.append(min(z[j]['p'][k] for z in M));u.append(q+[Q(1)])
        assert e==([73] if t=='sft-dpo' else [112,186])
        # Five affinely independent points rule out even a fitted intercept on the logit scale.
        assert det(u[:5])!=0
        print(t,'sum failures',e,'det(0..4,with intercept)',float(det(u[:5])),'min_mass',min(p))
def role():
    for k in ('sft','rlvr','qwen'):
        D=read('prospectif','rep-'+k)
        summary=[]
        for start in (0,12):
            n=z=b=0
            for i,j,h in itertools.product(range(start,start+12),range(2),range(2)):
                row=D['rows'][2*i+j]
                assert row['i']==i and row['j']==j
                def score(lab):
                    q=row['arms'][h][lab]
                    sym=D['ids'].index(row['u'][q]);m=row['m'][q]
                    assert (m>0)==(sym==0)
                    return (1-2*j)*m
                X=[[score(v+str(p)) for p in (h,1-h)] for v in ['self','guest','mark']]
                (l,r),a,c=X
                yes=min(a[0]-l,c[0]-l,r-a[1],r-c[1])>.002
                wrong=score('neutral')>0 and l<0<min(r,a[0],c[0])
                n+=yes;z+=wrong;b+=wrong and yes
            summary.append((n,z,b))
        print(k,summary)
        if k=='qwen':assert summary==[(46,31,29),(16,28,9)]
        if k not in ('sft','rlvr'):continue
        x,y,z,j,h=(6,10,5,0,0) if k=='sft' else (10,11,5,1,1)
        for v in ('self','guest','mark'):
            u=[]
            for i in [x,y,z]:
                row=D['rows'][24+2*i+j]
                u.append((score(v+str(h)),score(v+str(1-h))))
            (p,q),(r,s)=sorted(u[:2]);a,b=u[2]
            if v=='self':assert p<a<r<q<b<s
            else:assert a<p<q<r<s<b
    print('Both strict interval certificates confirmed')
if __name__=='__main__':
    assert __debug__
    margin();role()
