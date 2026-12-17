"""C208. Cross-fitted predictions by pairs of names. All copies stay together."""
from base import *
def avg(x):return round(mean(x),7)
def coef(x,y):
    # Signed logits with an A/B bias in the original coordinates.
    mx=mean(x);my=mean(y)
    a=max(0,sum((s-mx)*(t-my) for s,t in zip(x,y))/sum((s-mx)**2 for s in x))
    return a,my-a*mx
def block(r):return r['i']%12//2
def native(r):return (2*r['j']-1)*r['base']
def bit(x):return int(x>0) if x else .5
def cross(R):
    H=[];P=[]
    for (m,l),g in group([r for r in R if r['lot']=='rep'],'model','lang').items():
        # Predict the hidden, correct-name cell. Use the same observed wrong-name cell.
        methods=['copy','answer','pooled','role','binary']
        err={k:[] for k in methods};sel={k:[] for k in methods}
        for b in range(6):
            train=[r for r in g if block(r)!=b]
            for t in (r for r in g if block(r)==b):
                part=[r for r in train if (r['j'],r['h'])==(t['j'],t['h'])]
                z=mean(r[k+'x2']-r[k+'x'] for r in part for k in roles)
                for k in roles:
                    assert t[k+'2'] and t[k]
                    val=t[k+'x']
                    shift=mean(r[k+'x2']-r[k+'x'] for r in part)
                    p=[int(t[k]==1),0,bit(val+z),bit(val+shift),mean(r[k+'2']==1 for r in part)]
                    for name,v in zip(methods,p):
                        loss=(v-int(t[k+'2']==1))**2
                        err[name].append(loss)
                        if k=='self' and t['xoo']:sel[name].append(loss)
        for k in methods:H.append(dict(model=m,lang=l,method=k,n=len(err[k]),brier=avg(err[k]),exclusive=len(sel[k]),
                                        on_exclusive=avg(sel[k]) if sel[k] else ''))
        u=[r for r in R if r['lot']=='cross' and r['model']==m and r['lang']==r['cue']==l and r['place']=='late']
        if not u:continue
        for target in ['xoo','self','guest','mark']:
            def y(r):return int(r[target]==1)
            truth=[y(r) for r in u]
            p0=mean(map(y,g))
            pred=[mean(y(x) for x in g if (x['j'],x['h'])==(r['j'],r['h'])) for r in u]
            for name,v in [('never',[0]*48),('average',[p0]*48),('places',pred)]:
                loss=[(p-t)**2 for p,t in zip(v,truth)]
                P.append(dict(model=m,lang=l,target=target,method=name,source=sum(map(y,g)),observed=sum(truth),
                              predicted=round(sum(v),5),brier=avg(loss),
                              low_omit=round(min(mean(a for j,a in enumerate(loss) if j//8!=b) for b in range(6)),6),
                              high_omit=round(max(mean(a for j,a in enumerate(loss) if j//8!=b) for b in range(6)),6)))
    write('cachees',H);write('transfert',P)
def versions(R):
    W=[];O=[];L=[];null=[]
    for lang in ['fr','en']:
        def select(m):return [r for r in R if r['lot']=='rep' and r['lang']==lang and r['model']==m]
        X=select('sft')
        for m in ['math','persona','rlvr']:
            Y=select(m)
            assert [(r['i'],r['j'],r['h']) for r in X]==[(r['i'],r['j'],r['h']) for r in Y]
            assert all(t['neutral']==-1 or not t['xoo'] for t in Y)
            gain=sum(y['xoo'] and not x['xoo'] for x,y in zip(X,Y))
            loss=sum(x['xoo'] and not y['xoo'] for x,y in zip(X,Y))
            L.append(dict(model=m,lang=lang,initial=sum(x['xoo'] for x in X),end=sum(y['xoo'] for y in Y),gain=gain,loss=loss,
                     gain_recall=sum(y['xoo'] and not x['xoo'] and y['recall'] and x['recall'] for x,y in zip(X,Y)),
                     loss_recall=sum(x['xoo'] and not y['xoo'] and y['recall'] and x['recall'] for x,y in zip(X,Y))))
            res={k:[] for k in ['unchanged','scale','positions','roles','full']}
            folds=[]
            for b in range(6):
                a,c=coef(*[[native(x) for x in V if block(x)!=b and x['h']==0] for V in [X,Y]])
                U={};T=[]
                for x,y in zip(X,Y):
                    j=x['j'];h=x['h'];d=block(x)
                    assert x['neutral']==-1 or not x['xoo']
                    for p in both:
                        suff='2' if p!=h else ''
                        for k,role in enumerate(roles):
                            key=role+'x'+suff
                            v=x[key];w=y[key];s=a*v+(2*j-1)*c
                            if d==b:T.append((x,y,(j,h,p),k,v,w,s))
                            else:U.setdefault(((j,h,p),d,k),[]).append(w-s)
                U={k:mean(v) for k,v in U.items()}
                A={t:mean(U[t,d,k] for d in range(6) if d!=b for k in range(3)) for t,d0,k0 in U if k0==0}
                J={(t,k):mean(U[t,d,k] for d in range(6) if d!=b) for t,d0,k in U}
                M={k:mean(J[t,k]-A[t] for t in A) for k in range(3)}
                folds.append((b,U,T))
                for x,y,t,k,v,w,s in T:
                    j,h,p=t
                    for label,pred in zip(res,[v,s,s+A[t],s+A[t]+M[k],s+J[t,k]]):
                        res[label].append(((w-pred)**2,bit(pred)!=bit(w),b))
                for x,y in zip(X,Y):
                    if block(x)!=b:continue
                    O.append(dict(model=m,lang=lang,block=b,i=x['i'],j=x['j'],h=x['h'],gain=round(a,6),letter=round(c,6),
                             source=x['xoo'],target=y['xoo'],recall=x['recall']*y['recall']))
            for name,g in res.items():
                assert len(g)==288
                W.append(dict(model=m,lang=lang,method=name,n=len(g),mse=avg(a for a,_,_ in g),wrong_sign=sum(e for _,e,_ in g),
                              block_wins=sum(sum(a-c for (a,e,t),(c,_,_) in zip(res['positions'],g) if t==b)>0 for b in range(6))))
            # Relearn role-specific residuals under all cyclic reassignments of name blocks.
            # One block can be fixed because a common rotation changes no prediction.
            den=sum(a for a,_,_ in res['positions'])
            ns=[]
            for z in itertools.product(range(3),repeat=5):
                rot=(0,)+z
                ss=0
                for b,U,T in folds:
                    J={(t,k):sum(U[t,d,(k+rot[b]-rot[d])%3] for d in range(6) if d!=b)/5
                          for t in itertools.product(both,repeat=3) for k in range(3)}
                    ss+=sum((w-s-J[t,k])**2 for x,y,t,k,v,w,s in T)
                ns.append(round(1-ss/den,9))
            assert abs(ns[0]-(1-sum(a for a,_,_ in res['full'])/den))<1e-8
            null.append((m,lang,ns))
    write('versions',W);write('changements',L);write('cellules',O)
    Z=[]
    for name,l,ns in null:
        ge=sum(z>=ns[0] for z in ns)
        Z.append(dict(model=name,lang=l,improvement=ns[0],ge=ge,n=len(ns),bonf=min(1,round(6*ge/len(ns),6)),
                      median=sorted(ns)[121]))
    write('rotations',Z)
if __name__=='__main__':
    R=data()[0]
    cross(R);versions(R)
