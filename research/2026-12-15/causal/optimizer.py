"""Reader of post hoc optimizer controls, compares exact forward and first-order effects."""
from learning import *
def main(path):
    out=defaultdict(list);w=weights(64)
    rows=jl('projections.jsonl');m=j('omit.json')
    assert [r['label'] for r in rows]==['real','shuffle']+['random']*512+['omit']*64+['flip']*64
    for v in ('random','omit','flip'):
        assert [r['index'] for r in rows if r['label']==v]==list(range(512 if v=='random' else 64))
    assert m['pair']==42 and m['restoration']<1e-5
    x={}
    for k in ['omit','omitinv','omitrestore']:
        z,c=get(k);out['omit_checks'].append(c)
        if k.endswith('restore'):assert abs(z-get('sft')[0][::8]).max()<1e-5
        else:x[k]=measures(val(z),w,False)
    for k in ('V','H','D'):
        v=np.array([sum(r[k]) for r in rows]);assert np.isfinite(v).all()
        rand,omit,flip=v[2:514],v[514:578],v[578:]
        for l,r in enumerate(['real','shuffle']):
            assert abs(sum(j('step-meta.json')['effects'][r]['effects'][k])-v[l])<2e-6
        out['direction_cloud'].append(dict(metric=k,real=v[0],shuffle=v[1],low=np.quantile(rand,.025),high=np.quantile(rand,.975),
            median=np.median(rand),mean=rand.mean(),median_abs=np.median(abs(rand)),at_least=int(sum(abs(rand)>=abs(v[0]))),
            n=len(rand),positive=int(sum(rand>0))))
        for label,t in [('omit',omit),('flip',flip)]:
            out['leverage'].append(dict(metric=k,change=label,real=v[0],min=t.min(),max=t.max(),opposite=int(sum(t*v[0]<0)),
               most=int(abs(t-v[0]).argmax()),pair42=t[42]))
        actual=(x['omit'][k]-x['omitinv'][k])*.5
        out['omit_effect'].append(dict(metric=k,predicted=omit[42],**ci('actual',actual),
                   error=actual[0]-omit[42],diff_from_real=actual[0]-v[0]))
    store(path,out)
    print('Optimizer cloud checks OK')
if __name__=='__main__':main(sys.argv[1])
