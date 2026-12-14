"""Recheck quartic coefficients from the exact decimal serialization of each logit."""
from pathlib import Path
import sys,json,csv
from decimal import Decimal as D,getcontext
from collections import defaultdict
getcontext().prec=60
here=Path(__file__).resolve().parent
def read(name,corpus):
    old=corpus=='old'
    f=[here.parent/'contrelecture'/'mesures'/('pair-'+name+'.jsonl')] if old else list((here/'mesures').glob(name+'-?.jsonl'))
    result={}
    for file in f:
        for l in file.read_bytes().splitlines():
            r=json.loads(l,parse_float=D)
            if old:i,s,k=r['item']//2,'AS'[r['item']%2],r['condition']
            else:i,s,k=r['group'],r['state'],r['arm']
            p=[D(t).exp() for t in r['logits']]
            result[i,s,k]=[sum(p[j:])/sum(p) for j in range(1,5)]
    return result
def forms(data,n,code,arm):
    x=[data[i,t,'N'] for i in range(n) for t in code]
    y=[data[i,t,arm] for i in range(n) for t in code]
    a=defaultdict(D);b=defaultdict(D)
    for i in range(4):
        for j in range(4):
            k=str(min(i,j)+1)+str(max(i,j)+1)
            u=[r[i] for r in x];v=[r[j] for r in x];d=[r[j]-s[j] for r,s in zip(x,y)]
            N=len(u)
            a[k]+=(N*sum(s*t for s,t in zip(u,v))-sum(u)*sum(v))/(N*N)
            b[k]+=(N*sum(s*t for s,t in zip(u,d))-sum(u)*sum(d))/(N*N)
    return a,b
def run(path):
    report=[];src={}
    with (path/'ordinal_coefficients.csv').open(encoding='utf8') as f:
        for t in csv.DictReader(f):
            v=tuple(t[k] for k in ('model','corpus','other','arm'))
            src.setdefault(v,{})[t['monomial']]=[D(t['num']),D(t['den'])]
    cache={}
    for (name,corp,other,k),expected in src.items():
        key=(name,corp)
        if key not in cache:cache[key]=read(*key)
        a,b=forms(cache[key],30 if corp=='old' else 128,'A',k)
        c,d=forms(cache[key],30 if corp=='old' else 128,'A'+other,k)
        num=defaultdict(D);den=defaultdict(D)
        for i in a:
            for j in c:
                q=''.join(sorted(i+j))
                num[q]+=b[i]*c[j]-d[i]*a[j];den[q]+=a[i]*c[j]
        assert len(expected)==len(num)==35
        err=max(max(abs(num[q]-x),abs(den[q]-y)) for q,(x,y) in expected.items())
        assert err<D('1e-12')
        pos=min(den.values())>0
        ratios=[num[q]/den[q] for q in den] if pos else []
        report.append([name,corp,other,k,format(err,'.6e'),format(min(den.values()),'.12e'),
            format(min(ratios),'.14f') if pos else '',format(max(ratios),'.14f') if pos else ''])
    with (path/'ordinal_decimal.csv').open('w',encoding='utf8',newline='') as f:
        out=csv.writer(f);out.writerow('model corpus other arm max_diff min_den min_ratio max_ratio'.split());out.writerows(report)
    print(len(report)*70,'coefficients checked at 60 decimal digits')
if __name__=='__main__':run(Path(sys.argv[1]))
