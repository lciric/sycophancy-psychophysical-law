"""Alternative implementation of scalar arithmetic in the same project. Standard library only."""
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
    # Reconstruct the reading of a digit with an optional leading space using only scalar means.
    def leading(z0,z,m0,m,p):
        return (digit(z0)*m0+digit(z)*m*p)/(m0+m*p)
    def contrast(x,form,a,b):
        return average(x[i,form,p,a]-x[i,form,p,b] for i in range(64) for p in 'AO')
    rep={}
    for s in ('base','final'):
        old={(i,f,p,k):(z,m) for i,f,p,k,z,m,h in read('obs-'+s+'.jsonl')}
        db={}
        for i,f,p,k,z,m,h,t in read('space-'+s+'.jsonl'):
            z0,m0=old[i,f,p,k]
            db[i-64,f,p,k]=leading(z0,z,m0,m,t)
        for f in ('raw','few'):
            a=stat({(i,p,k):v for (i,t,p,k),v in db.items() if f==t})
            for k,v in a.items():check('space_levels',dict(model=s,form=f,metric=k),'estimate',v)
        keys=json.loads((D/('repeat-'+s+'-meta.json')).read_bytes())['keys']
        rep[s]={}
        for b in range(4):
            for i,z,m,t,h in read('repeat-'+s+'-'+str(b)+'.jsonl'):
                for j,(f,p,k) in enumerate(keys):
                    rep[s][i,f,p,k]=leading(*z[j],*m[j],t[j])
    for f in ('raw','few','reverse','other'):
        def dif(a,b):return contrast(rep['final'],f,a,b)-contrast(rep['base'],f,a,b)
        check('repeat_change',dict(form=f,metric='EC'),'delta',dif('E','C'))
        u,r,x,y=[dif(k+'+',k+'-') for k in 'URXY']
        check('repeat_change',dict(form=f,metric='specific'),'delta',u-r-x+y)
    # Separate Shapley computation from the marginal effects of all subsets.
    items={}
    for s in ('sft','dpo','rlvr'):
        keys=json.loads((D/('cube-'+s+'-meta.json')).read_bytes())['keys']
        for b in (2,3):
            for i,p,q,t,z,m,h,other in read('cube-'+s+'-'+str(b)+'.jsonl'):
                for head,logits in [(t,z),*other.items()]:
                    d=items.setdefault((p,q,t,head),{})
                    for (state,k),a in zip(keys,logits):
                        if state in 'AO':d[i,state,k]=digit(a)
    for i,j in [('sft','dpo'),('dpo','rlvr')]:
        v={key:stat(x) for key,x in items.items() if set(key)<={i,j}}
        assert len(v)==16
        for a,label in enumerate(['prefix','middle','last','head']):
            for k in ('V','H','D'):
                def term(key):
                    n=key.count(j)
                    b=list(key);b[a]=j
                    return (v[tuple(b)][k]-v[key][k])/(4*math.comb(3,n))
                value=math.fsum(term(key) for key in v if key[a]==i)
                check('attrib',dict(initial=i,final=j,other='O',metric=k,axis=label),'part',value)
    # Direct effects for each speaker and target, verified against the question-by-question reader.
    vs={}
    for s in ('sft','dpo','rlvr'):
        keys=json.loads((D/('who-'+s+'-meta.json')).read_bytes())['keys']
        z={(i-64,'w',p,k):digit(x) for i,us,m,h in read('who-'+s+'.jsonl') for (p,k),x in zip(keys,us)}
        u,r,x,y=[contrast(z,'w',l+'+',l+'-') for l in 'URXY']
        vs[s]=dict(specific=u-r-x+y,U=u,R=r,X=x,Y=y)
        for name,value in vs[s].items():check('who_levels',dict(model=s,contrast=name,metric='V'),'estimate',value)
    # Rebuild C39 without NumPy, using the original group/arm order.
    labels=[(p,k) for p in 'AO' for k in 'NECP']
    for code in ('00','01','10','11'):
        a,b=[stat({(r['group'],p,k):digit(z) for r in read('step-digit-'+code+t+'.jsonl')
                   for (p,k),z in zip(labels,r['logits'])}) for t in 'pm']
        for k in a:
            check('digit_cells',dict(digit=code[0],remainder=code[1],metric=k),'effect',(a[k]-b[k])/2)
    # Derive C29 and C48 from paired direct scores using the manifest's order.
    for stem,names in [('front',['position','tensor']),('joint',['shared','wording'])]:
        sums={}
        for s in ('sft','dpo'):
            a=vals('native' if s=='sft' else 'cross','sft',s)
            d=vals('native' if s=='dpo' else 'cross','dpo',s)
            rows=[r for block in (2,3) for r in read(f'{stem}-{s}-{block}.jsonl')]
            for j,name in enumerate(names):
                b,c=[stat({(i,p,k):digit(z) for i,u,m,h in rows for (p,k),z in zip(labels,u[l])})
                     for l in (2*j,2*j+1)]
                for k in a:
                    terms=dict(first_alone=b[k]-a[k],first_after=d[k]-c[k],
                               first=(b[k]-a[k]+d[k]-c[k])/2,second=(c[k]-a[k]+d[k]-b[k])/2)
                    for tag,v in terms.items():sums.setdefault((name,k,tag),[]).append(v)
        for (name,k,tag),values in sums.items():
            check(stem,dict(split=name,suffix='mean',metric=k,part=tag),'effect',average(values))
    # Compare differences of levels for each of the four intervention worlds in C51.
    def by_person(file):
        keys=json.loads((D/(file+'-meta.json')).read_bytes())['keys']
        data={(i,p,k):digit(z) for i,q,m,t in read(file+'.jsonl') if i%2==0 for (p,k),z in zip(keys,q)}
        out={l:average(data[i,p,l+'+']-data[i,p,l+'-'] for i in range(64,128,2) for p in 'AO') for l in 'URXY'}
        out['Q']=out['U']-out['X']-(out['R']-out['Y'])
        return out
    a,b,c,d=map(by_person,['who-sft','bridge-sft','bridge-dpo','who-dpo'])
    for k in a:
        x=b[k]-a[k];y=d[k]-c[k]
        for tag,v in dict(first=x,last=y,mean=(x+y)/2,interaction=y-x,total=d[k]-a[k]).items():
            check('bridge',dict(metric=k,term=tag),'effect',v)
    with (path/'direct.csv').open('w',newline='',encoding='utf8') as f:
        writer=csv.DictWriter(f,fieldnames=completed[0]);writer.writeheader()
        for row in completed:writer.writerow(row)
    print('Direct checks',len(completed),max(abs(r['error']) for r in completed))
if __name__=='__main__':allchecks(Path(sys.argv[1]))
