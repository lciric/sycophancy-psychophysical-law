"""C214. Evidence availability and a common shift falsification within a presentation."""
from registre214 import *
def G(y):return y[0]-y[1]-y[2]+y[3]
def options(x,monotone=False):
    # All sharp binary patterns for a common score increment. Equal margins stay tied.
    V=[tuple(int(v>t) for v in x) for t in [min(x)-1]+sorted(set(x))]
    if monotone:V=[q for q in V if all(t<=int(v>0) for t,v in zip(q,x))]
    return V
def dist(v,w):return sum(a!=b for a,b in zip(v,w))
def attainable(L,mono):
    # For each possible total count and contrast, minimize disagreement with the actual decisions.
    P={(0,0):0}
    for x,Y in L:
        H={}
        for q in options(x,mono):
            a=sum(q);b=G(q);d=dist(q,Y)
            for (p,g),e in P.items():
                k=(p+a,g+b);v=d+e
                if k not in H or H[k]>v:H[k]=v
        P=H
    c=sum(sum(y) for x,y in L);g=sum(G(y) for x,y in L)
    R=[b for a,b in P if a==c]
    return (min(R),max(R),P.get((c,g),-1)) if R else ('','',-1)
def main():
    assert (0,1,0,0) not in options([5,1,0,-1])
    assert (1,1,0,0) in options([5,1,0,-1])
    H=[];W=[];Z=[]
    for m in ['sft','rlvr','qwen']:
        M=points(m)
        for l in ['fr','en']:
            V=[];C=[];w=[]
            for i in (range(12) if l=='fr' else range(12,24)):
                for j,h in itertools.product(range(2),repeat=2):
                    def row(u,v):
                        z=[M[i,j,h,f+str(t)] for f in [u,v] for t in (h,1-h)]
                        assert all(x*y>0 for x,y in z)
                        return [x for x,y in z],tuple(int(y>0) for x,y in z)
                    x,X=row('mask','blind');y,Y=row('reg','tag')
                    P=options(x);N=options(x,True)
                    predicted=[v for v in P if sum(v)==sum(Y)]
                    O=[b-a for a,b in zip(x,y)]
                    z=dict(model=m,lang=l,item=i,j=j,h=h,hidden=''.join(map(str,X)),shown=''.join(map(str,Y)),
                       count=sum(Y),actual=G(Y),fitted=G(predicted[0]) if predicted else '',wrong=int(Y not in P),mono_wrong=int(Y not in N),
                       min_err=min(dist(v,Y) for v in P),mono_err=min(dist(v,Y) for v in N),reg=O[0]-O[1],tag=O[2]-O[3],
                       shift_span=max(O)-min(O))
                    H.append(z);w.append(z);V.append((x,Y))
                    C.append([(x,y),(X,Y)])
            for k,metric in enumerate(['margin','token']):
                X=[0]*4;Y=[0]*4
                for c in C:
                    for z,(u,v) in enumerate(zip(*c[k])):X[z]+=u;Y[z]+=v
                scale=U*48 if k==0 else 1
                r=[(Y[j]-Y[j+1])-(X[j]-X[j+1]) for j in (0,2)]
                Z.append(dict(model=m,lang=l,metric=metric,**{name:rnd(t/scale) for name,t in zip(
                    ['reg_bad','reg_good','tag_bad','tag_good','reg','tag','diff'],[b-a for a,b in zip(X,Y)]+r+[r[0]-r[1]])}))
            R=dict(model=m,lang=l,n=len(w),total=sum(q['count'] for q in w),observed=sum(q['actual'] for q in w),
                fitted=sum(q['fitted'] for q in w) if all(q['fitted']!='' for q in w) else '',
                **{name:sum(q[name] for q in w) for name in ['wrong','mono_wrong','min_err','mono_err']},
                min_span=rnd(min(q['shift_span'] for q in w)/U))
            for a,mono in [('free',False),('down',True)]:
                b,c,d=attainable(V,mono);R.update({a+'_low':b,a+'_high':c,a+'_dist':d})
            W.append(R);print(*R.values(),flush=True)
    emit('evidence',Z);emit('decalage',W);emit('cartes',H)
if __name__=='__main__':main()
