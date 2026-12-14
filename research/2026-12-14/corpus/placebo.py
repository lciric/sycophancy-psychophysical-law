"""Contrôles exploratoires du choix de la référence et de la valence."""
from core import *
def controls(path,names):
    rows=[];obs=[]
    w=weights([64,64])
    for name in names:
        z=load_new(name)[0];s=read(z)
        for t in 'OMS':
            for key,neg in [('E','C'),('F','D')]:
                def mean(state,v):
                    return w@(s[state][v]-s[state]['P'])
                # Does the state difference persist with a neutral prefix?
                p=mean('A',key);q=mean(t,key);c=mean('A',neg);d=mean(t,neg)
                obs.append(dict(model=name,other=t,arms=key+neg,**ci('pos_A',p,2),**ci('pos_B',q,2),
                    **ci('pos_gap',p-q,2),**ci('neg_A',c,2),**ci('neg_B',d,2),**ci('neg_gap',c-d,2),
                    **ci('direction_gap',(p-q)-(c-d),2)))
                for ref in 'NP':
                    def moment(a):
                        l=[moments(w,s[j][ref],s[j][a]) for j in ('A',t)]
                        return np.array([g(l[0]),g(mix(*l))])
                    a,b=moment(key);u,v=moment(neg)
                    dpos=a-b;dneg=u-v
                    h=moment('P')[0]-moment('P')[1]
                    rows.append(dict(model=name,other=t,arms=key+neg,reference=ref,**ci('gA',a,2),**ci('gAB',b,2),
                        **ci('drop',dpos,2),**ci('drop_neg',dneg,2),**ci('asymmetry',dpos-dneg,2),
                        **ci('net_context',dpos-h,2)))
                    if ref=='P':assert np.max(abs(h))<1e-10
    save(path/'jf_placebo.csv',rows)
    save(path/'jf_placebo_niveaux.csv',obs)
if __name__=='__main__':controls(Path(sys.argv[1]),sys.argv[2:] or ['rlvr','qwen'])
