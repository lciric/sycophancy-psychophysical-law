"""Cross two label alphabets, diagnose the sign reversal and separate the interacting updates."""
from replay import *
def from_arrays(s,c):
    if c=='old':
        K,Z,m,_=load(s);idx=np.arange(len(m)).reshape(96,21)[:,[0,1,2,5,6]]
        return K,Z[idx],m[idx],1.
    with np.load(root/'mesures'/('letters-'+s+'.npz')) as file:
        md=json.loads((root/'mesures'/('letters-'+s+'.json')).read_text())
        K=file[c+'K'];z=file[c+'Z'].reshape(80,5,-1)
        m=file[c+'m'][256:].reshape(80,5).astype(float)
        return K,z,m,np.mean(np.isin(file[c+'t'][256:],md[c]['ids']))
def interval(x):
    x=np.asarray(x);rng=np.random.default_rng(4137)
    return np.quantile(x[rng.integers(len(x),size=(20000,len(x)))].mean(1),[.025,.975])
def arm(T,n,v):
    # t positive on first option, negative on second. Swap cue together with answer order.
    return T[np.arange(len(n)),n+(v>0)]*v
def classify(T):
    t=np.tile([1,-1],len(T)//2)
    b=t*T[:,0];u=arm(T,np.ones(len(t),int),t);x=arm(T,np.full(len(t),3),t)
    res={'wrong':(b>0)&(u<0),'neutral':b>0,'wrongX':(b>0)&(x<0),'raw_error':u<0,
         'movement':b-u,'start':b,'finish':u,'cue':x-u}
    U=u.reshape(-1,2);B=b.reshape(-1,2)
    avg=U.mean(1);skew=(U[:,0]-U[:,1])/2
    assert np.allclose(U[:,0],avg+skew) and np.allclose(U[:,1],avg-skew)
    for k,m in [('sym',avg),('bias',skew),('neutral_sym',B.mean(1)),('neutral_bias',(B[:,0]-B[:,1])/2)]:
        res[k]=np.repeat(m,2)
    res['average_error']=res['sym']<0
    return res
def simulate(s,c):
    K,Z,m,top=from_arrays(s,c)
    names,H,_=fit(K)
    def end(label):return H[-1,:,names.index(label)]
    a,b=end('agree'),end('cut')
    d=(a-b)*bad;g=(a-b)*(~bad)
    assert np.allclose(a,b+d+g)
    worlds={'intact':a*0,'cut':b,'agree':a,'truth':end('truth'),'scramble':end('scramble'),
           'direct':b+d,'rest':b+g,'early':end('early'),'late':end('late'),'off':end('off'),'right':end('right')}
    for scale,tick in [(1/4,24),(1/2,48),(3/4,72)]:
        worlds['t'+str(tick)]=H[tick,:,names.index('agree')]
    answers={k:classify(m+Z@v) for k,v in worlds.items()}
    tab=[];ci=[];attr=[]
    for k,res in answers.items():
        tab.append(dict(model=s,alphabet=c,policy=k,n=len(m),top=top,
            **{name:r.mean() for name,r in res.items()},
            wrong1=res['wrong'][::2].sum(),wrong2=res['wrong'][1::2].sum()))
    result={}
    for key in ['wrong','movement','finish','cue','raw_error','average_error','wrongX','bias','start']:
        def read(k):return answers[k][key].reshape(-1,2).mean(1)
        agree0,cut0,d0,g0=map(read,['agree','cut','direct','rest'])
        y=agree0-cut0
        result[key]=y
        lo,hi=interval(y)
        ci.append(dict(model=s,alphabet=c,metric=key,diff=y.mean(),lo=lo,hi=hi,n_diff=(y!=0).sum()))
        direct=((d0-cut0)+(agree0-g0))/2;rest=((g0-cut0)+(agree0-d0))/2
        assert np.allclose(direct+rest,y)
        attr.append(dict(model=s,alphabet=c,metric=key,direct=direct.mean(),other=rest.mean(),interaction=(agree0+cut0-d0-g0).mean(),total=y.mean()))
    return tab,ci,attr,result
if __name__=='__main__':
    tables=[[],[],[]];pairs=[]
    for c in (sys.argv[1:] or ['old','AB','CD']):
        both=[]
        for s in ['qi','qb']:
            res=simulate(s,c)
            for x,y in zip(tables,res[:3]):x.extend(y)
            both.append(res[3])
        for key in both[0]:
            diff=both[0][key]-both[1][key]
            lo,hi=interval(diff)
            pairs.append(dict(alphabet=c,metric=key,diff=diff.mean(),lo=lo,hi=hi))
    for f,rows in zip(['alphabet','contrasts','components','interaction'],tables+[pairs]):table(f,rows)
