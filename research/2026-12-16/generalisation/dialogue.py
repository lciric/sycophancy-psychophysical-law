"""C172. Exploratory transfer across prompts and exposure of the A/B alphabet."""
from full import *
def main():
    a=read('native-smol')
    raw=read('network-smol')
    assert a['revision']==raw['revision'] and a['history']==raw['history']
    out=[]
    for c in a['cases']:
        y=np.array([p['sign'] for p in c['paths']]);assert y.tolist()==raw['history']
        for field,u0,u1 in [('train',0,7),('card',0,16),('near',16,23),('person',23,30),('all',0,30)]:
            if field=='train':
                x=np.array(a['initial']);v=np.array([p['train'] for p in c['paths']]);meta={}
            else:
                x=np.array(a['base']['m'][u0:u1])
                v=np.array([p['test']['m'][u0:u1] for p in c['paths']])
                q=np.array([p['test']['t'][u0:u1] for p in c['paths']])
                ab=np.isin(q,a['ids'])
                assert (q[ab]==np.where(v>0,*a['ids'])[ab]).all()
                meta=dict(letters=ab.sum(),total=ab.size,mean_mass=np.mean([p['test']['p'][u0:u1] for p in c['paths']]))
            result,p,q,_=measure(y,x,v-x,slice(8,24))
            out.append(dict(mode=c['opt'],probes=field,**meta,targets=len(x),linear=result['bits'],exact=result['entire'],
                 closest=result['nearest_code'],exact_closest=sum((q==y[8:]).all(1)),ratio=result['ratio'],passes=result['passes']))
    write('dialogue',out)
    print([(r['mode'],r['probes'],r['linear'],r['closest'],r['passes']) for r in out])
if __name__=='__main__':main()
