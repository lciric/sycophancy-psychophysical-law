from probe_scores import *
import itertools
def main(path):
    meta=read('span-meta')
    assert abs(sum(meta['shares'])-1)<1.e-9 and meta['max_error']<1.e-7
    tags=['sft0']+['span-'+str(i) for i in range(1,7)]+['switch-sft0','span-7','span-8']
    scores,check=obtain(['probe-sft0']+tags[1:])
    w=boot(16);res=[];cases=[]
    for reader,m in itertools.product(['score','L','mode'],'QURXY'):
        v=np.array([scores[t][reader][m] for t in tags]);v-=v[0].copy()
        atom=[];names=['A','B','C'];ex={}
        for i,k in enumerate(names):
            vals=[]
            for seq in itertools.permutations([1,2,4]):
                t=sum(seq[:seq.index(1<<i)])
                vals.append(v[t+(1<<i)]-v[t])
            a=np.array(vals);atom.append(a.mean(0))
            ex[k]=(float(a.mean(1).min()),float(a.mean(1).max()))
        a,b,c=atom
        assert np.allclose(a+b+c,v[7])
        terms=dict(A=a,B=b,C=c,full=v[7],Afirst=v[1],Bfirst=v[2],Cfirst=v[4],AB=v[3],
                  Afinal=v[7]-v[6],Bfinal=v[7]-v[5],Cfinal=v[7]-v[3],rotate37=v[8],rotate79=v[9],
                  half=v[3]-.5*v[7],balance=a+b-c,beyond37=v[7]-v[8],beyond79=v[7]-v[9])
        for k,r in terms.items():
            low,high=ex.get(k,('',''))
            primary=reader=='score' and m=='Q' and k in ('half','balance','beyond37','beyond79')
            res.append(dict(reader=reader,metric=m,group=k,minimum=low,maximum=high,
                            **interval('value',w@r,2 if primary else 1)))
        if reader=='score' and m=='Q':
            for j in range(16):cases.append(dict(group=65+4*j,**{k:y[j] for k,y in terms.items()}))
    save(path,'span_effects',res);save(path,'span_checks',check);save(path,'span_groups',cases)
    print('Span controls OK')
if __name__=='__main__':main(Path(sys.argv[1]))
