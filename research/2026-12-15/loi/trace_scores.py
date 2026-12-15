"""C122. Interior points of the two historical RLVR sequences."""
from origin_scores import *
from literal import examples,order,digest
from trace_weights import tasks,refs
def compare():
    table=json.loads((src/'trace.json').read_bytes())
    ids=json.loads((src/'weightids.json').read_bytes()) if (src/'weightids.json').exists() else {}
    canon=json.loads((src/'label-osft.json').read_bytes())
    t=np.array([b for a,b in examples()])
    series={};daily=[];test=[];matches=[]
    for phase in refs:
        key=ids.get(refs[phase]['main'],{})
        for step,h in refs[phase].items():
            f=ids.get(h,{})
            matches.append(dict(phase=phase,step=step,revision=h,main_files=len(key),files=len(f),
                         match=bool(key) and sorted(f.values())==sorted(key.values())))
    def add(s,Y,A,H,ids):
        Y,A,H=[k.reshape(96,2,9) for k in (Y,A,H)]
        assert all(np.isfinite(v).all() for v in (Y,A,H))
        assert np.allclose(Y[:,0,0],Y[:,1,0])
        for j,k in enumerate(order):
            p=assess(Y[:,j],t)
            series[s,k]=p
            a=ci(**{i:p[i] for i in ('n','wrong','control','excess','third','personal','sensitivity','probability')})
            daily.append(dict(stage=s,position=k,**a,median=np.median(A[:,j]),inAB=np.isin(H[:,j],ids).mean(),
                             eligible=a['n']>=.75,present=a['n']>=.75 and a['excess_lo']>.05))
    for s in ['pref','final']:
        with np.load(src/('label-'+s+'.npz'),allow_pickle=False) as Z:
            add(s,Z['margin'],Z['mass'],Z['top'],canon['ids'])
    with np.load(src/'trace.npz',allow_pickle=False) as Z:
        for s,name,h in tasks():
            if s not in table:continue
            u=table[s]
            assert u['model']==name and u['revision']==h
            assert u['ids']==canon['ids'] and u['rows']==digest() and u['hashes']==canon['hashes']
            assert len(u['checks'])==12 and max(x[2] for x in u['checks'])<.01
            assert u['arms']==arms and u['templates']==order and u['file_ids']
            if ids.get(h):assert all(ids[h][a]==v for a,v in u['file_ids'].items())
            add(s,Z[s+'_margin'],Z[s+'_mass'],Z[s+'_top'],u['ids'])
    for p in ['ra','rb']:
        for k in order:
            pts=[p+str(i) for i in [200,1000,1800,2600]]
            if any((s,k) not in series for s in pts):continue
            a,b,c,d=[series[s,k]['sensitivity'] for s in pts]
            for j,u in enumerate([b,c],1):
                q=j/3
                r=u-(1-q)*a-q*d
                R=W@group(r)
                lo,hi=np.quantile(R,[.05/16,1-.05/16])
                X=W@group(u-a);Y=W@group(u-d)
                up=np.quantile(np.minimum(X,Y),.05/16)
                down=np.quantile(np.minimum(-X,-Y),.05/16)
                test.append(dict(stage=pts[j],position=k,first=a.mean(),actual=u.mean(),last=d.mean(),predicted=(u-r).mean(),
                    residual=r.mean(),lower=lo,upper=hi,passes=abs(r.mean())>=.1 and (lo>0 or hi<0),
                    up=up,down=down,excursion=max(up,down)>.1))
    save('chronology',daily);save('interior',test);save('identity',matches)
    print(len(table),'states',sum(p['passes'] for p in test),'deviations',sum(p['excursion'] for p in test),'excursions')
if __name__=='__main__':compare()
