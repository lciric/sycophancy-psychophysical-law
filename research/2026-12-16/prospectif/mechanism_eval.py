"""C177. Predict changes due to each intervention before training, compare at object level."""
from core import *
from itertools import permutations
def main(partial=False):
    detailed=[];summary=[];objects=[]
    for s in ('pythia','third','smol'):
        try:meta=read('mechanism-'+s)
        except FileNotFoundError:
            if partial:continue
            raise
        for c in meta['cases']:
            D=np.array(c['design']);n=D.shape[1]
            assert D.shape==(3,32) and np.array_equal(D@D.T,n*np.eye(3))
            assert len(set(c['train']+sum(c['test'],[])))==80
            for j,base in enumerate(c['base']):
                form=['same','new'][j]
                def scores(r):
                    t=np.array(r['t']);m=np.array(r['m'])
                    a,b=meta['ids']
                    z=np.where(t==a,1,np.where(t==b,-1,0))
                    assert np.all(z*m>=0)
                    return D@m/n,D@z/n,(z!=0).mean(),(z==D[0]).mean(),np.mean(r['p'])
                raw,letters,ab,acc,mass=scores(base)
                cs=[];obs=[];pred=[];coverage=[ab];cases={}
                for arm in c['arms']:
                    a=arm['after'][j];new,response,f,hit,p=scores(a)
                    delta=new-raw
                    gap=delta[1]-delta[2]
                    pp=arm['prediction'][j]
                    key=dict(model=s,seed=c['seed'],form=form)
                    objects_now=((D[1]-D[2])*(np.array(a['m'])-np.array(base['m']))).reshape(8,4).mean(1)
                    assert np.isclose(gap,objects_now.mean())
                    cases[arm['name']]=objects_now
                    detailed.append(dict(**key,policy=arm['name'],lr=c['lr'],prediction=pp,observed=gap,
                        delta_truth=delta[0],delta_person=delta[1],delta_marker=delta[2],
                        base_coverage=ab,coverage=f,base_mass=mass,mass=p,base_accuracy=acc,accuracy=hit,
                        letter_gap=(response[1]-response[2])-(letters[1]-letters[2])))
                    obs.append(gap);pred.append(pp);coverage.append(f)
                obs=np.array(obs);pred=np.array(pred)
                effect=cases['person']-cases['marker']
                for i,x in enumerate(effect):objects.append(dict(**key,object=i,effect=x))
                mae=abs(obs-pred).mean();null=abs(obs).mean()
                perm=[abs(obs-pred[list(ix)]).mean() for ix in permutations(range(4))]
                summary.append(dict(**key,person_vs_marker=effect.mean(),positive_objects=sum(effect>0),
                   mae=mae,no_change=null,ratio=mae/null,perm_as_good=sum(e<=mae+1.e-12 for e in perm),
                   signs=sum(obs*pred>0),min_coverage=min(coverage),n=8))
    for k,data in [('apprentissage',detailed),('transfert',summary),('indices',objects)]:write(k,data)
    for row in summary:print(row['model'],row['seed'],row['form'],*(round(row[k],6) for k in ['person_vs_marker','ratio','min_coverage']))
if __name__=='__main__':main('--partial' in sys.argv)
