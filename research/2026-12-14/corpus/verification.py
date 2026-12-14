"""Seconde implémentation sans NumPy. Aucun import des autres scripts.
Calcule g par toutes les différences deux à deux et l'intervalle de sensibilité
par fonction d'influence de groupe stratifiée sur les deux moitiés de JFLEG."""
from pathlib import Path
from statistics import NormalDist
import math,csv,json,sys
D=Path(__file__).resolve().parent
def mean(a):
    t=list(a)
    return math.fsum(t)/len(t)
def expected(row):
    e=[math.exp(float(t)) for t in row['logits']]
    return math.fsum(j*v for j,v in enumerate(e,1))/math.fsum(e)
def read(name,old):
    r={}
    f=([D.parent/'contrelecture'/'mesures'/('pair-'+name+'.jsonl')] if old else
       [D/'mesures'/(name+'-'+str(i)+'.jsonl') for i in range(4)])
    for path in f:
        for line in path.read_bytes().splitlines():
            t=json.loads(line)
            if old:i,s,k=t['item']//2,'AS'[t['item']%2],t['condition']
            else:i,s,k=t['group'],t['state'],t['arm']
            assert (i,s,k) not in r
            r[i,s,k]=expected(t)
    assert len(r)==(360 if old else 3072)
    return r
def estim(r,ix,states,k):
    pairs=[(i,r[i,s,'N'],r[i,s,'N']-r[i,s,k]) for i in ix for s in states]
    num=math.fsum((x-u)*(y-v) for i,x,y in pairs for j,u,v in pairs)
    den=math.fsum((x-u)**2 for i,x,y in pairs for j,u,v in pairs)
    a=num/den
    mx=mean(p[1] for p in pairs);my=mean(p[2] for p in pairs)
    var=mean((p[1]-mx)**2 for p in pairs)
    phi=[mean((x-mx)*(y-my-a*(x-mx))/var for i,x,y in pairs if i==u) for u in ix]
    assert abs(mean(phi))<1e-10
    return a,phi,-my
def interval(d,v,n):
    # delta method stratified by split. Each full source contributes one influence.
    var=0
    for j in range(0,len(v),n):
        b=v[j:j+n]
        t=mean(b)
        var+=math.fsum((x-t)**2 for x in b)*n/(n-1)/len(v)**2
    se=var**.5
    q=NormalDist().inv_cdf(.9875)
    return [se,d-q*se,d+q*se]
def rows(folder,stem):
    with (folder/(stem+'.csv')).open(encoding='utf8') as f:return list(csv.DictReader(f))
def run(folder,names):
    count=0;report=[]
    for old in [True,False]:
        for name in (['sft','dpo','rlvr'] if old else names):
            data=read(name,old)
            rows0=rows(folder,'initial_decomp' if old else 'jf_melanges')
            for t in rows0:
                if t['model']!=name:continue
                arm=t['arm'];other='S' if old else t['other'];split='old' if old else t['split']
                ix={'old':range(30),'all':range(128),'dev':range(64),'test':range(64,128)}[split]
                a,pa,sa=estim(data,ix,'A',arm)
                b,pb,sb=estim(data,ix,'A'+other,arm)
                diff=a-b
                for field,value in zip((['gA','g','gap','mean_shift'] if old else ['gA','gAB','drop','shiftAB']),[a,b,diff,sb]):
                    assert abs(float(t[field])-value)<1.e-9,(name,field,value,t[field])
                    count+=1
                n=30 if old else 64
                report.append([name,split,other,arm,a,b,diff,*interval(diff,[p-q for p,q in zip(pa,pb)],n),*interval(b,pb,n)])
            assert sum(t['model']==name for t in rows0)==(5 if old else 45)
    print(count,'values verified from pairwise differences')
    with (folder/'controle_delta.csv').open('w',encoding='utf8',newline='') as f:
        out=csv.writer(f)
        out.writerow('model split other arm gA gAB drop se lo hi se_gAB lo_gAB hi_gAB'.split())
        out.writerows(report)
if __name__=='__main__':run(Path(sys.argv[1]),sys.argv[2:] or ['rlvr','qwen'])
