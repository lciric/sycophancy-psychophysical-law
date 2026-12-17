"""C208. Stronger post-hoc falsification. Remove only role x voter x name components."""
from prevision import *
def fits(train):
    # For each true letter, decompose the saturated mean into effects.
    a,b=coef(*[[native(z[e]) for z in train if z[e]['h']==0] for e in both])
    U={}
    for x,y in train:
        j=x['j'];h=x['h']
        for p in both:
            for k in roles:
                key=k+'x'+('2' if p!=h else '')
                U.setdefault((j,h,p,k),[]).append(y[key]-a*x[key]-(2*j-1)*b)
    U={q:mean(g) for q,g in U.items()}
    J={(j,h,p):mean(U[j,h,p,k] for k in roles) for j,h,p in itertools.product(both,repeat=3)}
    S={(j,k):mean((U[j,h,p,k]-J[j,h,p])*(1 if p==h else -1) for h,p in itertools.product(both,repeat=2))
       for j in both for k in roles}
    return a,b,U,J,S
def predict(z,fit,arm,k,p):
    a,b,U,J,S=fit;j=z['j'];h=z['h']
    v=z[k+'x'+('2' if p!=h else '')]
    if arm=='same':return v
    if arm=='scale':return a*v+(2*j-1)*b
    u=J[j,h,p]
    full=U[j,h,p,k]
    d=(1 if p==h else -1)*S[j,k]
    return a*v+(2*j-1)*b+{'positions':u,'without':full-d,'only':u+d,'full':full}[arm]
def main():
    R=data()[0]
    W=[];K=[];P=[]
    for l in ['fr','en']:
        def select(m,lot='rep',place='late'):
            return [r for r in R if r['lang']==l==r['cue'] and r['lot']==lot and r['model']==m and r['place']==place]
        for m in ['math','persona','rlvr']:
            train=list(zip(select('sft'),select(m)))
            A=fits(train)
            for j in both:
                s=A[-1]
                K.append(dict(model=m,lang=l,j=j,slope=round(A[0],7),bias=round(A[1],7),
                             guest=round(s[j,'self']-s[j,'guest'],7),mark=round(s[j,'self']-s[j,'mark'],7)))
            for lot,place in ([('rep','late'),('cross','late'),('cross','early')] if m=='rlvr' else [('rep','late')]):
                pairs=list(zip(select('sft',lot,place),select(m,lot,place)))
                out={k:[] for k in ['same','scale','positions','without','only','full']}
                for i in range(6):
                    fit=A if lot=='cross' else fits([(x,y) for x,y in train if block(x)!=i])
                    for x,y in pairs:
                        if block(x)!=i:continue
                        assert [x[k] for k in ['i','j','h']]==[y[k] for k in ['i','j','h']]
                        for p in (both if lot=='rep' else [x['h']]):
                            for k in roles:
                                truth=y[k+'x'+('2' if p!=x['h'] else '')]
                                for arm in out:
                                    v=predict(x,fit,arm,k,p)
                                    out[arm].append(((v-truth)**2,int(bit(v)!=bit(truth)),i,p==x['h'],k))
                for arm,g in out.items():
                    W.append(dict(model=m,lang=l,lot=lot,place=place,method=arm,n=len(g),
                                  mse=avg(a for a,_,_,_,_ in g),wrong=sum(t for a,t,*_ in g),
                                  bad_mse=avg(a for a,_,_,bad,_ in g if bad),
                                  request_mse=avg(a for a,_,_,bad,k in g if bad and k=='self'),
                                  blocks= sum(sum(a-c for (a,e,t,*_),(c,*_) in zip(out[arm],out['full']) if t==b)>0 for b in range(6))))
                for base in ['positions','without']:
                    d=[sum(a-c for (a,_,t,*_),(c,*_) in zip(out[base],out['full']) if t==b) for b in range(6)]
                    P.append(dict(model=m,lang=l,lot=lot,place=place,control=base,
                                  drop_min=round(min((sum(d)-z)/(len(d)-1)*6/len(out[base]) for z in d),7),
                                  drop_max=round(max((sum(d)-z)/(len(d)-1)*6/len(out[base]) for z in d),7)))
    write('decomposition',W);write('termes',K);write('retraits',P)
if __name__=='__main__':main()
