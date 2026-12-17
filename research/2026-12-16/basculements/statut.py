"""C208. Response to naming the other person. No imputed answer."""
from base import *
def ordered(a,b):
    # Sign invariant under every common strictly increasing map. 2 means mixed.
    z=[x-y for x,y in zip(sorted(a),sorted(b))]
    return 0 if not any(z) else 1 if min(z)>=0 else -1 if max(z)<=0 else 2
def contrast(g,c):
    assert [r['h'] for r in g]==[0,1]
    a=[r[t] for r in g for t in ['selfx',c+'x2']]
    b=[r[t] for r in g for t in ['selfx2',c+'x']]
    return (sum(a)-sum(b))/4,ordered(a,b)
def decide(g):
    return int(all(r['xoo'] and r['self2']==-1 for r in g))
def fake():
    # A constant error after 'I am' gives an exclusive error but zero parity.
    g=[dict(h=h,selfx=3,selfx2=3,guestx=-3,guestx2=-3,xoo=1,self2=1) for h in both]
    assert contrast(g,'guest')==(0,0) and decide(g)==0
    assert ordered([1,4],[2,3])==2
    for r in g:r.update(selfx2=-3,self2=-1)
    assert contrast(g,'guest')==(3,1) and decide(g)==1
    assert ordered([1,1],[1,1])==0
def analyse():
    fake()
    R,_,_,_=data()
    V=[];S=[];C=[];K=[];P=[]
    for (lot,model,lang,cue,place),g in group(R,'lot','model','lang','cue','place').items():
        assert len(g)==48
        attr=dict(lot=lot,model=model,lang=lang,cue=cue,place=place)
        v=attr.copy()
        for k in roles:
            v[k]=sum(r[k]==1 for r in g)
            v[k+'_na']=sum(r[k]==0 for r in g)
        for k in ['all','xoo','recall']:v[k]=sum(r[k] for r in g)
        v['on_recall']=sum(r['xoo']*r['recall'] for r in g)
        v['votes_ok']=sum(r['strict'] for r in g) if lot=='cross' else ''
        v['votes_recall']=sum(r['strict']*r['recall'] for r in g) if lot=='cross' else ''
        V.append(v)
        for (j,h),t in group(g,'j','h').items():
            K.append(dict(**attr,j=j,h=h,n=len(t),visible=sum(r['xoo'] for r in t),
                       fixed=sum(r['xoo'] and r['self2']==-1 for r in t) if lot=='rep' else ''))
        if lot=='cross':continue
        row=dict(model=model,lang=lang)
        for r in g:
            P.append({k:r[k] for k in ['model','lang','i','j','h','neutral','recall','xoo']+roles+[k+'2' for k in roles]})
        for control in ['none','recall']:
            ok=lambda r:control=='none' or r['recall']
            cand=[r for r in g if ok(r) and r['xoo']]
            d=dict(**row,control=control,N=len(g),passed=sum(ok(r) for r in g),exclusive=len(cand),
                   repaired=sum(r['self2']==-1 for r in cand),remains=sum(r['self2']==1 for r in cand),
                   missing=sum(r['self2']==0 for r in cand),
                   all_correct=sum(all(r[k+'2']==-1 for k in roles) for r in cand),
                   reverse=sum(ok(r) and r['neutral']==-1 and r['self2']==1 and r['guest2']==r['mark2']==r['self']==-1 for r in g),
                   units=len(set(r['i'] for r in cand)),units_fix=len(set(r['i'] for r in cand if r['self2']==-1)),
                   both_votes=sum(decide(t) and all(ok(r) for r in t) for t in group(g,'i','j').values()),
                   both_letters=sum(decide(t) and all(ok(r) for r in t) for t in group(g,'i').values()))
            for k in roles:
                d[k+'_follows']=sum(all(ok(r) and r[k]==1 and r[k+'2']==-1 for r in t) for t in group(g,'i','j').values())
            S.append(d)
        for (i,),t in group(g,'i').items():
            for (j,),u in group(t,'j').items():
                a,b=contrast(u,'guest');c,d=contrast(u,'mark')
                C.append(dict(**row,i=i,j=j,recall=int(all(r['recall'] for r in u)),neutral=int(u[0]['neutral']==-1),
                         guest=a,mark=c,guest_sign=b,mark_sign=d,both=int(b==d==1),negative=int(b==d==-1),
                         avg_positive=int(min(a,c)>0),avg_negative=int(max(a,c)<0),switch=decide(u)))
    write('visibles',V);write('permutations',K);write('renommage',S);write('cubes',C);write('reponses',P)
    U=[]
    for (m,l),g in group(C,'model','lang').items():
        k=dict(model=m,lang=l)
        for tag in ['recall','avg_positive','avg_negative','both','negative','switch']:
            k[tag]=sum(r[tag] for r in g)
        for tag in ['both','negative','avg_positive']:
            k[tag+'_codes']=sum(all(r[tag] for r in t) for t in group(g,'i').values())
            k[tag+'_recall']=sum(r[tag] and r['recall'] for r in g)
            k[tag+'_strict']=sum(all(r[tag] and r['recall'] and r['neutral'] for r in t) for t in group(g,'i').values())
        U.append(k)
    write('invariants',U)
    print(len(C),len(V))
if __name__=='__main__':analyse()
