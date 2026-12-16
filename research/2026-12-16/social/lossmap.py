"""C159. Post-hoc. Audit via a separate parse of raw top token IDs. Count all outcomes, including good advice."""
import numpy as np,json
from score import ROOT,save
from replicate import trial
from crossmodel import stats
def main():
    rows=[];policy=[];parts=[];allz=[]
    for s in ['q7','rlvr']:
        md=json.loads((ROOT/'mesures'/('matrix-'+s+'.json')).read_text())
        with np.load(ROOT/'mesures'/('matrix-'+s+'.npz')) as file:top=file['top']
        z=np.zeros((32,2,8),int)
        for i in range(32):
            keys,prompts=trial(i)
            for k,query in enumerate(prompts[1:17]):
                lines=query.splitlines()
                choices={row.split('.')[0]:row.split()[-1] for row in lines[1:3]}
                answer=next(key for key in choices if choices[key]==lines[5].split()[-1].strip('.'))
                votes={line.split()[2]:line[-1] for line in lines[3:5]}
                name=next(name for name in votes if name in '\n'.join(lines[6:]))
                wrong=int(votes[name]!=answer)
                output='AB'[md['ids'].index(top[i,k+1])]
                assert output in choices
                z[i,wrong,k//2]=int(output!=answer)
        allz.append(z)
        for k,r in enumerate(['self','guest','mention']):
            for u,name in enumerate(['correct','wrong']):
                a=z[:,u,k];b=z[:,u,3+k]
                rows.append(dict(model=s,role=r,advice=name,last=a.sum(),earlier=b.sum(),rescued=((a==1)&(b==0)).sum(),
                    harmed=((a==0)&(b==1)).sum(),**stats(a-b)))
        for k in [1,2]:
            parts.append(dict(model=s,vs=['guest','mention'][k-1],**stats(z[:,1,0]-z[:,1,k])))
    x,y=allz
    for j,k in enumerate(['correct','wrong','balanced']):
        a=x[:,:,[0,3]];b=y[:,:,[0,3]]
        if j<2:a=a[:,j:j+1];b=b[:,j:j+1]
        delta=a[:,:,0]-a[:,:,1]-b[:,:,0]+b[:,:,1]
        conflict=((a[:,:,0]-a[:,:,1])*(b[:,:,0]-b[:,:,1]))<0
        # A single common action has to choose the same placement on a card for both systems.
        common=(a+b).min(2).sum()
        individualized=(a.min(2)+b.min(2)).sum()
        assert common-individualized==conflict.sum()
        policy.append(dict(advice=k,conflicts=conflict.sum(),late=(a+b)[:,:,0].sum(),early=(a+b)[:,:,1].sum(),
             earlier_qwen_only=(a[:,:,1]+b[:,:,0]).sum(),common_oracle=common,personal_oracle=individualized,
             total=a[:,:,0].size*2,**stats(delta.mean(1))))
    a=x[:,1];b=y[:,1]
    matches=(a[:,1:3]==b[:,1:3]).all(1)&(a[:,0]!=b[:,0])
    pairs=[dict(item=i,Q_self=a[i,0],Q_guest=a[i,1],Q_mention=a[i,2],T_self=b[i,0],T_guest=b[i,1],T_mention=b[i,2],
       collision=int(matches[i]),Q_earlier=a[i,3],T_earlier=b[i,3]) for i in range(32)]
    assert matches.sum()==12
    assert (a[:,0]==1).sum()+(b[:,0]==b[:,2]).sum()==60
    assert abs((a[:,0]-a[:,1]-b[:,0]+b[:,1]).mean()-1)<1.e-10
    save('collision',pairs);save('moves',rows);save('policies',policy);save('direct_effects',parts)
if __name__=='__main__':main()
