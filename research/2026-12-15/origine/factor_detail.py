"""Descriptive stress test after separating R and F. Assess simultaneity over orders."""
from probe_scores import *
import itertools
def main(dest):
    tags={i:('sft0' if i==0 else 'switch-sft0' if i==15 else 'factor-'+str(i)) for i in range(16)}
    x,_=obtain(['probe-sft0' if i==0 else tag for i,tag in tags.items()])
    out=[];w=boot(16)
    for reader in ('score','L','mode'):
        v={k:x[tag][reader]['Q'] for k,tag in tags.items()}
        paths=[]
        for order in itertools.permutations([1,2,4,8]):
            m=np.zeros((4,16));bit=0
            for i in order:
                m[i.bit_length()-1]=v[bit+i]-v[bit];bit+=i
            paths.append(m)
        a=np.array(paths)
        total=v[15]-v[0];b=np.repeat(total[None],24,0)
        assert np.allclose(a.sum(1),b)
        contrasts={'F-half':a[:,3]-b/2,'F-V-R':a[:,3]-a[:,1]-a[:,2],'V-R':a[:,1]-a[:,2],
                    'F-V':a[:,3]-a[:,1],'F-R':a[:,3]-a[:,2],'F-alone-half':np.tile(v[8]-v[0]-total/2,(24,1))}
        for name,mat in contrasts.items():
            val=mat.mean(0)
            out.append(dict(reader=reader,contrast=name,positive=int(sum(val>0)),all_orders=int(sum(mat.min(0)>0)),
                          min_mean=mat.mean(1).min(),max_mean=mat.mean(1).max(),**interval('estimate',w@val,6)))
    save(dest,'factor_detail',out)
if __name__=='__main__':main(Path(sys.argv[1]))
