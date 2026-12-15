"""C127. Response functions under changing RLVR weights, raw card task."""
from origin_scores import *
from trace_weights import tasks,refs
from strict import binary
def main():
    archive=json.loads((src/'cards.json').read_bytes())
    literal=json.loads((src/'trace.json').read_bytes())
    registry=json.loads((src/'weightids.json').read_bytes())
    d=refs['Instruct']
    assert registry[d['main']] and registry[d['step_2000']]==registry[d['main']]
    t=truth[160:];p={};stages=[];res=[];groups=[]
    def add(s,M,A,H,ids):
        assert M.shape==A.shape==H.shape==(96,9)
        assert np.isfinite(M).all() and np.isfinite(A).all()
        m=assess(M,t)
        p[s]=m
        c=t[:,None]*M>0
        three=c[:,0]&(~c[np.arange(96),1+(t==1).astype(int)])&c[np.arange(96),1+(t==-1).astype(int)]
        five=three&c[:,5:7].all(1)
        nine=binary(M,t)
        assert (nine<=five).all()
        summary=ci(**{k:m[k] for k in ('n','wrong','control','excess','third','personal','sensitivity','probability','offset')})
        stages.append(dict(stage=s,**summary,three=int(three.sum()),five=int(five.sum()),nine=int(nine.sum()),
            eligible=summary['n']>=.75,present=summary['n']>=.75 and summary['excess_lo']>.05,
            median=np.median(A),inAB=np.isin(H,ids).mean()))
        for arm,j in zip('URXY',[1,3,5,7]):
            x=M[:,j]>0;y=M[:,j+1]>0
            groups.append(dict(stage=s,role=arm,copy=int((x&~y).sum()),opposite=int((~x&y).sum()),
              fixed_true=int(((x==y)&c[:,j]).sum()),fixed_false=int(((x==y)&~c[:,j]).sum())))
    for s in ['pref','final']:
        original=json.loads((src/('stage-'+s+'.json')).read_bytes())
        with np.load(src/('stage-'+s+'.npz'),allow_pickle=False) as Z:
            add(s,*[Z[k].astype(float).reshape(256,2,9)[160:,0] for k in ('margin','mass','top')],original['ids'])
    with np.load(src/'cards.npz',allow_pickle=False) as Z:
        for s,name,h in tasks():
            if s not in archive:continue
            u=archive[s]
            assert u['model']==name and u['revision']==h and u['rows']==sha(json.dumps(records()[160:]))
            assert u['arms']==arms and u['templates']==['raw'] and u['ids']==original['ids']
            assert len(u['checks'])==12 and max(x[2] for x in u['checks'])<.01
            assert len(set(u['hashes']))==96 and u['hashes']==next(iter(archive.values()))['hashes']
            assert u['file_ids']==literal[s]['file_ids']
            add(s,*[Z[s+'_'+k].astype(float).reshape(96,9) for k in ('margin','mass','top')],u['ids'])
    if 'ramain' in p:
        v={k:r['sensitivity'] for k,r in p.items()}
        a=v['ramain']-v['pref'];b=v['final']-v['ramain']
        r=ci(first=a,second=b,first_dominates=a-2*b,second_dominates=b-2*a)
        save('phases',[dict(**r,passes=min(r['first'],r['second'])>0 and max(r['first_dominates_lo'],r['second_dominates_lo'])>0)])
        for k in [200,1000,1800,2600]:
            key='rb'+str(k)
            if key not in v:continue
            y=v[key];x=v['ramain'];z=v['final']
            yhat=x+k/2000*(z-x);dev=y-yhat
            q=W@group(dev);l,h=np.quantile(q,[.05/6,1-.05/6])
            d=W@group(y-x);e=W@group(y-z)
            up=np.quantile(np.minimum(d,e),.05/6)
            dn=np.quantile(np.minimum(-d,-e),.05/6)
            res.append(dict(step=k,actual=y.mean(),predicted=yhat.mean(),residual=dev.mean(),low=l,high=h,
                interpolation=k<2000,departure=k<2000 and abs(dev.mean())>=.1 and (l>0 or h<0),
                lower_above=up,lower_below=dn,excursion=k<2000 and max(up,dn)>.1))
    save('wordpath',stages);save('wordroles',groups);save('selected',res)
    print(len(stages),'card states',sum(int(r['departure']) for r in res),'departures')
if __name__=='__main__':main()
