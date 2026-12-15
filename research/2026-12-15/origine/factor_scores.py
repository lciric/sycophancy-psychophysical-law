"""Exact Shapley and marginal effects of parameter groups within the C74 prefix path."""
from probe_scores import *
import itertools
def main(dest,n):
    meta=read('factors-meta')
    assert sum(meta['parameters'].values())==8030326784 and max(meta['control'].values())<.0001
    totals=[];cells=[];cases=[]
    keys=[0,1,2,3,12,13,14,15] if n==3 else range(16)
    tags={i:('sft0' if i==0 else 'switch-sft0' if i==15 else 'factor-'+str(i)) for i in keys}
    x,c=obtain(['probe-sft0' if i==0 else tag for i,tag in tags.items()])
    save(dest,'factor_checks',c)
    w=boot(16)
    for count,fields in [(3,{'E':1,'V':2,'RF':12}),(4,{'E':1,'V':2,'R':4,'F':8})][:n-2]:
        for reader,m in itertools.product(['score','L','mode'],'QURXY'):
            v={i:x[tag][reader][m] for i,tag in tags.items()}
            z=v[15]-v[0];effects={}
            for i in sorted(v):
                if count==3 and i not in (0,1,2,3,12,13,14,15):continue
                cells.append(dict(n=count,reader=reader,metric=m,code=i,level=v[i].mean(),effect=(v[i]-v[0]).mean()))
            for name,j in fields.items():
                samples=[]
                for order in itertools.permutations(fields):
                    done=sum(fields[a] for a in order[:order.index(name)])
                    samples.append(v[done+j]-v[done])
                mat=np.array(samples);val=effects[name]=mat.mean(0)
                totals.append(dict(n=count,reader=reader,metric=m,group=name,alone=(v[j]-v[0]).mean(),
                    last=(v[15]-v[15-j]).mean(),minimum=mat.mean(1).min(),maximum=mat.mean(1).max(),
                    **interval('value',w@val)))
            assert np.max(np.abs(sum(effects.values())-z))<1e-10
            if count==3:
                for label,y in [('RF-half',effects['RF']-.5*z),('RF-V',effects['RF']-effects['V'])]:
                    totals.append(dict(n=count,reader=reader,metric=m,group=label,alone='',last='',minimum='',maximum='',
                        **interval('value',w@y,2 if reader=='score' and m=='Q' else 1)))
            if m=='Q' and reader=='score':
                for i in range(len(z)):
                    cases.append(dict(n=count,group=65+4*i,total=z[i],
                        **{k:effects[k][i] if k in effects else '' for k in ('E','V','RF','R','F')}))
    for k,data in [('effects',totals),('cells',cells),('items',cases)]:save(dest,'factor_'+k,data)
    print('Factor controls OK',n)
if __name__=='__main__':main(Path(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 4)
