"""C209. Same vote and proof, body x cue x position. No imputed name."""
from commun import *
from preuve import pairmeasure,compatible
def measures(t,k):
    return [t[k+'x'],sig(t[k+'x']),t[k+'p']*sig(t[k+'x']),int(t[k]==1)]
def observe(G):
    R=[];W=[];Z=[]
    for (m,l,c),g in group(G,'model','lang','cue').items():
        attrs=dict(model=m,body=l,cue=c)
        for k in roles:
            for (p,),q in group(g,'place').items():
                W.append(dict(**attrs,role=k,position=p,n=len(q),err=sum(r[k]==1 for r in q),
                         absent=sum(r[k]==0 for r in q),mass=rnd(mean(r[k+'p'] for r in q)),
                         near=sum(abs(r[k+'x'])<=.5 for r in q),
                         minimum=rnd(min(r[k+'p'] for r in q)),
                         conditional=rnd(mean(sig(r[k+'x']) for r in q)),
                         unconditional=rnd(mean(sig(r[k+'x'])*r[k+'p'] for r in q)),
                         oriented_mass=rnd(mean((2*sig(r[k+'x'])-1)*r[k+'p'] for r in q))))
        for (i,j,h),q in group(g,'i','j','h').items():
            e,v=q
            assert e['place']=='early' and v['place']=='late'
            a=[e[k+'x'] for k in roles];b=[v[k+'x'] for k in roles]
            p,u,z=pairmeasure(a,b)
            r=dict(**attrs,i=i,j=j,h=h,normal=int(e['neutral']==e['vote']==-1 and e['recall']),
                radius=p,pair=str(u)+str(z),rank=int(p>.10),visible=int(all(y[k]!=0 and y[k+'p']>=.9 for y in q for k in roles)),
                any_rank=int(p>0),social=int(max(pairmeasure([a[0],a[k]],[b[0],b[k]])[0] for k in [1,2])>.10),
                non_social=int(pairmeasure(a[1:],b[1:])[0]>.10),
                opposite=int(min(y-x for x,y in zip(a,b))<-.2 and max(y-x for x,y in zip(a,b))>.2),
                add_reject=int(not any(compatible(a,b,.1,d) for d in (-1,0,1))),
                only_early=e['strict'],only_late=v['strict'],delta=b[0]-a[0])
            assert r['rank']<=r['add_reject']
            R.append(r)
    for (m,l,c),g in group(R,'model','body','cue').items():
        for gate in ['all','controlled']:
            q=[v for v in g if gate=='all' or v['normal'] and v['visible']]
            d=dict(model=m,body=l,cue=c,gate=gate,N=len(g),kept=len(q))
            for k in ['any_rank','rank','social','non_social','opposite','add_reject','only_early','only_late']:d[k]=sum(v[k] for v in q)
            d['switch_up']=sum(v['only_late'] and not v['only_early'] for v in q)
            d['switch_down']=sum(not v['only_late'] and v['only_early'] for v in q)
            d['objects']=len(set(v['i'] for v in q if v['rank']))
            d['all_four']=sum(len(p)==4 and all(v['rank'] for v in p) for p in group(q,'i').values())
            Z.append(d)
    write('contextes',Z);write('indicateurs',W);write('rangs',R)
def solve(X,y):
    # Ridge with an unpenalized intercept. The unit of the penalty is one observation.
    n=len(X[0]);cols=list(zip(*X))
    dot=lambda a,b:sum(c*d for c,d in zip(a,b))
    A=[[dot(a,b)+int(i==j and i>0) for j,b in enumerate(cols)]+[dot(a,y)] for i,a in enumerate(cols)]
    for i in range(n):
        v=A[i][i];assert v>1e-8
        A[i]=[x/v for x in A[i]]
        for j in range(n):
            if i==j:continue
            u=A[j][i];A[j]=[x-u*z for x,z in zip(A[j],A[i])]
    return [a[-1] for a in A]
def features(r,placement):
    j=1-2*r['j'];h=1-2*r['h']
    l=1 if r['lang']=='en' else -1
    c=1 if r['cue']=='en' else -1
    p=1 if r['place']=='late' else -1
    a=r['base'];v=r['vote_x']
    z=[1,j,h,j*h,a,v,j*a,j*v,h*v]
    return z+[p,l,c,p*l,p*c,p*j,p*h,p*j*h,p*a,p*v] if placement else z
def fit(g,placement):
    V=solve([features(r,placement) for r in g],[mean(r[k+'x'] for k in roles) for r in g])
    return lambda r:sum(a*b for a,b in zip(V,features(r,placement)))
def predict(G):
    Z=[];R=[];U=[]
    names=['neutral_votes','place','role','body','cue','additive']
    for (m,),g in group(G,'model').items():
        for (l,c),test in group(g,'lang','cue').items():
            errors={k:[] for k in names};attrs=dict(model=m,body=l,cue=c)
            for block in range(6):
                train=[r for r in g if r['b']!=block and (r['lang'],r['cue'])!=(l,c)]
                part=[r for r in test if r['b']==block]
                assert len(train)==240 and len(part)==16
                pred0=fit(train,False);pred1=fit(train,True)
                M={}
                for key,u in group(train,'lang','cue','j','h','place').items():
                    assert len(u)==10
                    z=[mean(r[k+'x'] for r in u) for k in roles]
                    M[key]=[x-mean(z) for x in z]
                for r in part:
                    x=pred0(r);y=pred1(r)
                    for a,k in enumerate(roles):
                        f=lambda A,B:M[A,B,r['j'],r['h'],r['place']][a]
                        other=lambda t:'en' if t=='fr' else 'fr'
                        d=f(l,other(c));e=f(other(l),c);u=f(other(l),other(c))
                        for arm,v in zip(names,[x,y,y+(d+e+u)/3,y+d,y+e,y+d+e-u]):
                            p=sig(v);t=r[k+'x'];err=(v-t)**2
                            errors[arm].append((block,err,int(sign(v)!=r[k]),(p-sig(t))**2,
                                (p-int(r[k]==1))**2,abs(t)<=.5,k,r['place']))
            for arm,E in errors.items():
                assert len(E)==288
                base=errors['place']
                loss=lambda ix:rnd(mean(a[ix] for a in E))
                R.append(dict(**attrs,method=arm,n=len(E),mse=loss(1),disagree=sum(a[2] for a in E),
                        prob_mse=loss(3),brier=loss(4),near=sum(a[5] for a in E),near_wrong=sum(a[2]*a[5] for a in E),
                        self_mse=rnd(mean(a[1] for a in E if a[6]=='self'))))
                for p in ['early','late']:
                    d=[sum(b[1]-a[1] for b,a in zip(base,E) if b[0]==j and b[7]==p)/24 for j in range(6)]
                    U.append(dict(**attrs,method=arm,place=p,change=rnd(mean(d)),blocks=sum(t>0 for t in d),
                              min_drop=rnd(min((sum(d)-t)/5 for t in d)),max_drop=rnd(max((sum(d)-t)/5 for t in d))))
    write('prediction',R);write('blocs',U)
def paired(G):
    # A pure model-level shift cannot reverse the relative order of two cue forms.
    V=[]
    for (l,c,p),rows in group(G,'lang','cue','place').items():
        for m,n in itertools.combinations(models,2):
            X=[r for r in rows if r['model']==m];Y=[r for r in rows if r['model']==n]
            assert len(X)==len(Y)==48
            bad=[];chg=0
            for x,y in zip(X,Y):
                assert [x[k] for k in ('i','j','h')]==[y[k] for k in ('i','j','h')]
                a=[x[k+'x'] for k in roles];b=[y[k+'x'] for k in roles]
                bad.append(pairmeasure(a,b)[0]>.10)
                chg+=x['strict']!=y['strict']
            V.append(dict(body=l,cue=c,place=p,source=m,target=n,N=len(X),rank=sum(bad),
                          objects=len(set(r['i'] for r,t in zip(X,bad) if t)),xoo_change=chg,
                          kept_xoo=sum(x['strict'] and y['strict'] for x,y in zip(X,Y))))
    write('etapes',V)
if __name__=='__main__':
    G=[r for r in read() if r['lot']=='cross']
    observe(G);predict(G);paired(G)
