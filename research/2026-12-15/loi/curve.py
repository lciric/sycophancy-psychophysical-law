"""C106 nonlinear proof generator. python curve.py dpo qwen sft rlvr"""
from verify_curve import *
import numpy as np,heapq
from scores import write
def search(x,y,kind):
    ids=np.array(list(x))
    X=np.array([x[i] for i in ids])/S;Y=np.array([y[i] for i in ids])/S
    A=(X[:,None]-X[None,:]).reshape(-1,4)*2
    B=(Y[:,None]-Y[None,:]).reshape(-1,4)*2
    I,J=np.indices((len(ids),len(ids))).reshape(2,-1)
    def score(w):
        a,b=A@w,B@w
        return b-np.maximum(0,a)
    V=faces(kind)
    # A concave piece can have interior maxima. No vertex pruning by upper bound.
    used={};front=[];serial=0;best=5;wstar=None
    def add(key,V):
        nonlocal serial,best,wstar
        F=np.array(V,dtype=float);F/=F.sum(1,keepdims=True)
        a=np.min(np.stack([score(w) for w in F]),axis=0)
        t=np.argmax(a)
        used[key]=[int(ids[I[t]]),int(ids[J[t]])]
        heapq.heappush(front,(a[t],serial,key,V));serial+=1
        for w in [*V,[sum(col) for col in zip(*V)]]:
            high=np.max(score(np.array(w,dtype=float)/sum(w)))
            if high<best:best=high;wstar=w
    add('',V)
    for _ in range(2000):
        if best-front[0][0]<.001995:break
        _,_,key,G=heapq.heappop(front)
        def size(ij):
            a,b=ij;return sum((u-v)**2 for u,v in zip(G[a],G[b]))
        i,j=max(((i,j) for i in range(4) for j in range(i+1,4)),key=size)
        used[key]=[-i-1,j]
        for n,F in enumerate(split(G,i,j)):add(key+str(n),F)
    path=[];stack=['']
    while stack:
        key=stack.pop();p,q=used[key]
        path.append([p,q])
        if p<0:stack.extend([key+'0',key+'1'])
    proof=dict(low=max(0,int(np.floor(front[0][0]*1e6))-1),high=int(np.ceil(best*1e6))+1,w=wstar,path=path)
    verify(x,y,kind,proof)
    return proof
def controls():
    x={i:[i*S//4]*4 for i in range(5)}
    y={i:[min(i,2)*S//4]*4 for i in range(5)}
    assert search(x,y,'free')['high']<10
    x[1]=x[0];y[1]=[S]*4
    diag=search(x,y,'free')
    assert diag['low']>1999900
    diag['low']+=1000;diag['high']+=1000
    try:verify(x,y,'free',diag)
    except AssertionError:pass
    else:raise ValueError('bad bound')
def main(data,s,rows):
    z=dataset(s);group=data[s]=dict(sha=hashlib.sha256(load(s)).hexdigest())
    for k in (1,2):
        x={i:tail(v[0]) for i,v in z.items()};y={i:tail(v[k]) for i,v in z.items()}
        g=group['NEC'[k]]={}
        pairs=[(min(*(u-v for u,v in zip(x[i],x[j])),*(u-v for u,v in zip(y[j],y[i]))),i,j) for i in x for j in x if i!=j]
        count=sum(d>2 for d,i,j in pairs)
        d,i,j=max(pairs)
        for name in ['usual','half','free']:
            p=g[name]=search(x,y,name)
            rows.append(dict(model=s,arm='NEC'[k],scale=name,lo=p['low']/1e6,hi=p['high']/1e6,parts=(len(p['path'])+1)//2,
                inversion_pairs=count,best_neutral_high=i,best_neutral_low=j,margin_all_thresholds=max(0,(d-2)/S)))
if __name__=='__main__':
    controls()
    if sys.argv[1:]:
        data={};rows=[]
        for s in sys.argv[1:]:main(data,s,rows)
        write('curves',rows)
        (root/'curves.json').write_text(json.dumps(data,separators=(',',':')))
