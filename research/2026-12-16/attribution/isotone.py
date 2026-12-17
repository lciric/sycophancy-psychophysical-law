"""C210. Sharp exception sets for local monotone recalibrations."""
from source import *
def verify():
    # An isolated reversal permits either endpoint to be changed.
    assert opt([1,2,3],[2,1,3],0,0)[0]==[1,2]
    # The unique common vertex of two reversals must be changed.
    assert opt([1,2,3],[3,1,2],0,0)[0]==[1]
    assert opt([1,2,3],[3,2,1],0,0)[0]==[3,5,6]
    assert opt([1,2,3],[1,2,3],0,0)[0]==[0]
    assert opt([1,2,3],[3,1,2],.6,.6)[0]==[0]
    assert opt([1,2,3],[4,1,2],.6,.6)[0]==[1,4]
    assert opt([1,1],[1,2],0,0)[0]==[1,2]
    assert pava([1,2,3],[3,1,2])==[2,2,2]
    assert pava([2,1,1],[2,0,2])==[2,1,1]
def pava(x,y):
    # Equal inputs have to share a prediction. Merge adjacent violations.
    blocks=[];a=[0.]*len(x)
    for i in sorted(range(len(x)),key=x.__getitem__):
        if blocks and x[i]==x[blocks[-1][1][0]]:
            blocks[-1][0]+=y[i];blocks[-1][1].append(i)
        else:blocks.append([y[i],[i]])
    b=[]
    for z in blocks:
        b.append(z)
        while len(b)>1 and b[-2][0]*len(b[-1][1])>b[-1][0]*len(b[-2][1]):
            u,v=b.pop();b[-1][0]+=u;b[-1][1].extend(v)
    for s,idx in b:
        for i in idx:a[i]=s/len(idx)
    assert all(a[i]<=a[j] for i in range(len(x)) for j in range(len(x)) if x[i]<=x[j])
    return a
def conflicts(x,y,dx,dy):
    return [(i,j) for i in range(len(x)) for j in range(len(x)) if x[i]+dx<=x[j]-dx and y[i]-dy>y[j]+dy]
def opt(x,y,dx,dy):
    # A conflict between inputs in fixed order with outputs forced in reverse
    # requires dropping one endpoint. Search all minimum vertex covers.
    pairs=conflicts(x,y,dx,dy);n=len(x)
    edges=[1<<i|1<<j for i,j in pairs]
    for k in range(n+1):
        solutions=[u for u in range(1<<n) if u.bit_count()==k and all(u&e for e in edges)]
        if solutions:break
    for s in solutions:
        # Construct a single simultaneous assignment. No exact band contacts
        # are used when the radius on the input is positive.
        if dx==0:continue
        order=[];rest=[i for i in range(n) if not (s>>i)&1]
        while rest:
            i=next((i for i in rest if all(x[j]+dx>x[i]-dx and y[j]+dy>=y[i]-dy for j in rest)),None)
            assert i is not None
            order.append(i);rest.remove(i)
        X=-math.inf;Y=-math.inf
        for i in order:
            X=max(X,x[i]-dx);Y=max(Y,y[i]-dy)
            assert X<x[i]+dx and Y<=y[i]+dy
    return solutions,pairs
def lower(solutions):
    return [all(s>>i&1 for s in solutions) for i in range(3)]
def bounds(x,y,dx,dy):
    ctrl=not conflicts(x[1:],y[1:],dx,dy)
    if not ctrl:return None
    lo=max([z-dy for a,z in zip(x[1:],y[1:]) if a+dx<=x[0]-dx]+[-math.inf])
    hi=min([z+dy for a,z in zip(x[1:],y[1:]) if a-dx>=x[0]+dx]+[math.inf])
    assert lo<=hi
    return lo,hi
def values(a,b,mode):
    x=[a[k+'x'] for k in roles];y=[b[k+'x'] for k in roles]
    if mode=='five':return x+[a['base'],a['vote_x']],y+[b['base'],b['vote_x']]
    if mode=='letters':
        assert all(a[k] and b[k] for k in roles)
        return [a[k] for k in roles],[b[k] for k in roles]
    if mode=='mass':return [[v[k+'p']*sig(v[k+'x']) for k in roles] for v in [a,b]]
    if mode=='binary':return [list(map(sig,g)) for g in [x,y]]
    return x,y
def reads():
    for key,g in archive().items():
        a,b=g['sft'],g['rlvr']
        lot,l,c,p,i,j,h=key
        d=dict(lot=lot,body=l,cue=c,place=p,i=i,j=j,h=h)
        d['recall']=int(a['recall'] and b['recall'])
        d['mass_ok']=int(all(min(v[k+'p'] for k in roles)>=.9 for v in [a,b]))
        d['neutral']=int(a['neutral']==b['neutral']==-1 and (lot=='rep' or a['vote']==b['vote']==-1))
        d['transition']=int(b['xoo'])-int(a['xoo'])
        d['flip']=int(b['self']==1)-int(a['self']==1)
        yield d,a,b
def main():
    verify()
    M=[];X=[];T=[];P=[]
    for d,a,b in reads():
        modes=['three','letters','mass','binary']+(['five'] if d['lot']=='cross' else [])
        for mode in modes:
            x,y=values(a,b,mode)
            z=pava(x,y)
            err=sum((t-v)**2 for t,v in zip(z,y));raw=sum((t-mean(y))**2 for t in y)
            assert err<=raw+1e-8
            T.append(dict(**d,mode=mode,e2=err,total=raw,mse=err/len(y),self_e2=(z[0]-y[0])**2))
            if mode=='three':
                X.append(dict(**d,**{f'{k}{i}':t for k,v in [('x',x),('y',y),('fit',z)] for i,t in enumerate(v)}))
            for eps in ([0,.01,.1,.25] if mode in ['three','five'] else [0]):
                S,Q=opt(x,y,eps,eps);u,v,w=lower(S);k=S[0].bit_count()
                def active(i):return any(s>>i&1 for s in S)
                interval=bounds(x,y,eps,eps)
                direction=0;distance=0
                if interval:
                    l,r=interval
                    direction=int(y[0]-eps>r)-int(y[0]+eps<l)
                    distance=max(l-y[0]-eps,y[0]-eps-r,0)
                    assert bool(direction)==bool(Q)
                item=dict(**d,mode=mode,eps=eps,cost=k,anomaly=int(k>0),unique=int(k>0 and len(S)==1),
                      self_required=int(u),guest_required=int(v),mark_required=int(w),self_possible=int(active(0)),
                      cost_without=min(t.bit_count() for t in range(0,1<<len(x),2) if all(t&(1<<i|1<<j) for i,j in Q)),
                      controls_ok=int(bool(interval)),outside=int(bool(direction)),up=int(direction>0),down=int(direction<0),
                      distance=distance,multiple=int(len(S)>1),cost_control_anchors=int(any(i>2 or j>2 for i,j in Q)))
                M.append(item)
                if mode in ['three','five'] and eps==.1:
                    P.append(dict(**d,mode=mode,exceptions=k,solutions=' '.join(map(str,S)),
                      required=int(u),lower=interval[0] if interval else '',upper=interval[1] if interval else '',
                      direction=direction,distance=distance))
    write('cellules',X);write('exceptions',P)
    V=[];H=[];J=[]
    for (lot,mode),g in group(T,'lot','mode').items():
        V.append(dict(lot=lot,mode=mode,N=len(g),sse=rnd(sum(r['e2'] for r in g)),
            fraction=rnd(sum(r['e2'] for r in g)/sum(r['total'] for r in g)),mse=rnd(mean(r['mse'] for r in g)),
            self_fraction=rnd(sum(r['self_e2'] for r in g)/max(1e-20,sum(r['e2'] for r in g)))))
    for (lot,mode,eps),g in group(M,'lot','mode','eps').items():
        def line(g):
            z=dict(lot=lot,mode=mode,eps=eps,N=len(g))
            for k in ['anomaly','unique','multiple','cost','self_required','guest_required','mark_required','self_possible',
                      'cost_without','controls_ok','outside','up','down']:
                z[k]=sum(r[k] for r in g)
            z['objects']=len(set(r['i'] for r in g if r['self_required']))
            z['increased']=sum(r['self_required'] and r['flip']==1 for r in g)
            z['decreased']=sum(r['self_required'] and r['flip']==-1 for r in g)
            z['new_exclusive']=sum(r['self_required'] and r['transition']==1 for r in g)
            z['lost_exclusive']=sum(r['self_required'] and r['transition']==-1 for r in g)
            return z
        H.append(line(g))
        if mode in ['three','five'] and eps==.1:
            for (l,c,p),q in group(g,'body','cue','place').items():
                for gate in ['all','start_recall','strict']:
                    rows=[r for r in q if gate=='all' or (r['recall'] and r['neutral'] and (gate!='strict' or r['mass_ok']))]
                    J.append(dict(body=l,cue=c,place=p,gate=gate,**line(rows)))
    write('pertes',V);write('bilan',H);write('strates',J)
    for z in H:
        if z['eps']==.1:print(z)
if __name__=='__main__':main()
