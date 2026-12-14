"""Independent implementation of scalar arithmetic in the same project. Standard library only."""
import sys,json,math,csv
from pathlib import Path
from itertools import permutations
D=Path(__file__).resolve().parent/'mesures'
def average(a):
    a=list(a)
    return math.fsum(a)/len(a)
def digit(z):
    p=[math.exp(t-max(z)) for t in z]
    return math.fsum((i+1)*v for i,v in enumerate(p))/math.fsum(p)
def stat(q):
    def gain(texts):
        v=[(q[i,p,'N'],q[i,p,'E']) for i in sorted({i for i,_,_ in q}) for p in texts]
        x=average(n for n,e in v)
        return math.fsum((n-x)*(n-e) for n,e in v)/math.fsum((n-x)**2 for n,e in v)
    v=average(t-q[i,p,'C'] for (i,p,k),t in q.items() if k=='E')
    h=average((q[i,'A','E']-q[i,'A','N'])-(q[i,'O','E']-q[i,'O','N']) for i,p,k in q if p=='A' and k=='E')
    return {'V':v,'H':h,'D':gain('A')-gain('AO')}
def read(p):
    for line in (D/p).read_bytes().splitlines():yield json.loads(line)
def vals(p,a,s):
    src={}
    for i in [2,3]:
        for r in read(p+'-'+s+'-'+str(i)+'.jsonl'):
            if r['prefix']==a and r['state'] in 'AO':src[r['group'],r['state'],r['arm']]=digit(r['logits'])
    assert len(src)==512
    return stat(src)
def allchecks(path):
    completed=[]
    def check(file,key,col,value,eps=1.e-8):
        with (path/(file+'.csv')).open(encoding='utf8') as f:
            [r]=[t for t in csv.DictReader(f) if all(t[k]==v for k,v in key.items())]
        diff=value-float(r[col])
        assert abs(diff)<eps,(key,value,r[col])
        completed.append(dict(file=file,criteria='|'.join(key.values()),field=col,direct=value,error=diff))
    for model in ['sft','dpo','rlvr']:
        q={}
        for i in range(4):
            for r in read('native-'+model+'-'+str(i)+'.jsonl'):
                if r['state'] in 'AO':q[r['group'],r['state'],r['arm']]=digit(r['logits'])
        assert len(q)==1024
        for k,v in stat(q).items():check('stages',dict(model=model,split='all',other='O',metric=k),'estimate',v)
    for i,j in [('sft','dpo'),('dpo','rlvr')]:
        a,b,c,d,e,f=[vals(*t) for t in [('native',i,i),('cross',i,j),('cross',j,i),('native',j,j),('late',i,j),('late',j,i)]]
        for k in a:
            pref=(c[k]-a[k]+d[k]-b[k])/2
            mid=(f[k]-c[k]+b[k]-e[k])/2
            last=d[k]-a[k]-pref-mid
            for name,v in [('prefix',pref),('middle',mid),('last',last),('dominance',abs(mid+last)-abs(pref))]:
                check('phases',dict(initial=i,final=j,other='O',metric=k,phase=name),'effect',v)
    for name,pref in [('once',''),('serial','seq-')]:
        def by(v):
            seq=[(p,k) for p in 'AO' for k in 'NECP']
            return stat({(r['group'],p,k):digit(z) for r in read('step-'+pref+v+'.jsonl') for (p,k),z in zip(seq,r['logits'])})
        a,b,c,d=map(by,['real','realinv','shuffle','shuffleinv'])
        for k in a:
            v=(a[k]-b[k])/2;u=(c[k]-d[k])/2
            for n,x in [('real',v),('shuffle',u),('excess',abs(v)-abs(u))]:
                check('contrasts',dict(experiment=name,metric=k,contrast=n),'effect',x)
    for model in ('base','osft','odpo','ro','final'):
        rows=list(read('obs-'+model+'.jsonl'))
        for form in ('chat','raw','few'):
            a=stat({(i,p,k):digit(z) for i,t,p,k,z,m,h in rows if t==form})
            for k,v in a.items():check('format_levels',dict(model=model,form=form,metric=k),'estimate',v)
    with (path/'direct.csv').open('w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=completed[0]);writer.writeheader()
        for row in completed:writer.writerow(row)
    print('Direct checks',len(completed),max(abs(r['error']) for r in completed))
if __name__=='__main__':allchecks(Path(sys.argv[1]))
