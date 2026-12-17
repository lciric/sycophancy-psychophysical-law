"""C212. Raw role-by-designation-by-version contrasts. No conditioning on final flips."""
from marges import *
def sigmoid(z):return 1/(1+math.exp(-z))
def meanf(q):return sum(q)/len(q)
def measure(A,mode):
    if mode=='margin':return [F(z,U) for z in A]
    if mode=='token':return [int(z>0) for z in A]
    return [sigmoid(z/U/float(mode)) for z in A]
def components(G,mode):
    for v in G:
        a,b=[measure(v[d],mode) for d in ('x','y')]
        pairs=lambda z:[z[j]-z[j+3] for j in range(3)]
        u,t=pairs(a),pairs(b)
        w=[j-i for i,j in zip(u,t)]
        delta=lambda z:[z[0]-z[1],z[0]-z[2]]
        yield v,u,t,w,delta(u),delta(t),delta(w)
def avg(G,mode):
    T=list(components(G,mode))
    z=[[meanf(q) for q in zip(*C)] for C in list(zip(*T))[1:]]
    return z,sum(min(u[-1])>0 for u in T),sum(max(u[-1])<0 for u in T)
def scopes(G):
    yield 'all',G
    for i in sorted({v['i']//2 for v in G}):yield 'omit'+str(i),[v for v in G if v['i']//2!=i]
    for i in sorted({v['i'] for v in G}):yield 'item'+str(i),[v for v in G if v['i']==i]
    for a in range(2):
        for k in ('i','h','j'):yield k+str(a),[v for v in G if v[k]%2==a]
    for a,b in itertools.product(range(2),repeat=2):yield 'cell'+str(a)+str(b),[v for v in G if v['j']==a and v['h']==b]
def main():
    H=[];T=[];W=[]
    for key,G in group(list(joint()),'source','target','lang').items():
        a,b,l=key
        for scope,Z in scopes(G):
            if scope!='all' and (a,b)!=('sft','math'):continue
            for mode in (['margin','token','0.25','0.5','1','2','4'] if scope=='all' else ['margin']):
                (u,v,d,x,y,z),pos,neg=avg(Z,mode)
                names=['start','end','change','pre','post','effect']
                H.append(dict(source=a,target=b,lang=l,scope=scope,mode=mode,n=len(Z),both_up=pos,both_down=neg,
                              **{t+str(j):rnd(val) for t,row in zip(names,[u,v,d,x,y,z]) for j,val in enumerate(row)}))
            if (a,b)!=('sft','math'):continue
            # Mean of the two residuals after any positive rescaling of the original margins.
            A=avg(Z,'margin')[0]
            for j,(before,after) in enumerate(zip(A[3],A[4])):
                W.append(dict(lang=l,scope=scope,control=j,pre=before,post=after))
    for support in ['all','omit','i','j','h','cell','item']:
        V=[v for v in W if (v['scope'].startswith(support) and (support!='i' or not v['scope'].startswith('item')))]
        low=F(0);high=None;fail=False
        for v in V:
            a,b=v['pre'],v['post']
            if v['lang']=='en':a,b=-a,-b
            if a<0:low=max(low,b/a)
            if a>0:high=b/a if high is None else min(high,b/a)
            if a==0 and b<=0:fail=True
        T.append(dict(scope=support,tests=len(V),low=str(low),high=str(high) if high is not None else 'inf',
                      lower=rnd(low),upper=rnd(high) if high is not None else 'inf',
                      possible=int(not fail and (high is None or high>low)),unit=int(not fail and low<1 and (high is None or high>1))))
    assert len(W)==116 and all(t['tests'] for t in T)
    emit('contrastes',H);emit('gains',T);emit('exact',W)
    print([(r['scope'],r['lower'],r['upper']) for r in T])
if __name__=='__main__':main()
