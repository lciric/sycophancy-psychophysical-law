"""C207. Count every positive zero of the conditional influence for a common inverse temperature.
Only integer enclosures enter the proof. CLI --check regenerates everything, including the isolating intervals."""
from cones import *
B=1<<40   # inverse temperature unit
J=1<<92   # exp unit
def ce(n,d):return -((-n)//d)
def decay(n,d):
    # x=n/d. Enclose J exp(-x) by integers. Real arithmetic is not used.
    if n==0:return J,J
    if n>=72*d:
        # e > 5/2, (5/2)^72 > 2^92
        return 0,1
    # t=x/2048 < 1/16. Taylor-Horner order 18, rounded toward the next integer.
    h=d<<11;z=J
    for i in range(18,0,-1):z=J-(n*z)//(h*i)
    lo=max(0,z-3);hi=min(J,z+3)
    for _ in range(11):
        lo=(lo*lo)//J;hi=(hi*hi+J-1)//J
    return lo,hi
def isolate(x,a,show=False):
    m,u,v=coefs(x,a)
    assert sum(i*j for i,j in zip(u,v))>0
    z=Counter()
    for i,j in zip(u,v):z[abs(i)]+=sg(i)*j
    terms=sorted((t,w) for t,w in z.items() if w)
    L=sum(w for t,w in terms)
    q=0 if L else terms[0][0]
    # Multiplication by exp(q beta) removes the vanishing tail without moving zeros.
    F=[(t,t-q,-2*w) for t,w in terms]
    D0=m*B
    assert sum(abs(c) for _,_,c in F)<=512
    mx=ce((8 if sum(abs(c) for _,_,c in F)<=64 else 10)*D0,min(t-q for t,w in terms if t>q))
    final=sg(L) if L else -sg(terms[0][1])
    cache={}
    def point(b):
        if b in cache:return cache[b]
        data=[];low=high=L*J
        for t,d,c in F:
            u,v=decay(b*t,D0);r,s=(u,v) if not q else decay(b*d,D0)
            data.append((u,v,r,s))
            ll=J*r//(J+v);hh=ce(J*s,J+u)
            low+=min(c*ll,c*hh);high+=max(c*ll,c*hh)
        if b==0:assert low==high==0
        else:assert low>0 or high<0,(b,low,high,x)
        cache[b]=(data,low,high,sg(low))
        return cache[b]
    assert point(mx)[3]==final
    todo=[(0,mx)];out=[];blocks=0
    while todo:
        g,h=todo.pop();blocks+=1
        left,l0,l1,i=point(g);right,r0,r1,j=point(h)
        dl=du=0;al=ah=L*J
        for (t,d,c),(lu,lv,lr,ls),(ru,rv,rr,rs) in zip(F,left,right):
            # f=exp(-d beta/m)/(1+exp(-t beta/m)), f'=(f/m)*(-d+t E/(1+E))
            fl=rr*J//(J+lv);fh=ce(ls*J,J+ru)
            bl=-d*J+t*ru*J//(J+ru);bh=-d*J+ce(t*lv*J,J+lv)
            lo=fl*bl if bl>=0 else fh*bl
            hi=fh*bh if bh>=0 else fl*bh
            dl+=min(c*lo,c*hi);du+=max(c*lo,c*hi)
            al+=min(c*fl,c*fh);ah+=max(c*fl,c*fh)
        if al>0 or ah<0:
            assert i==j!=0;continue
        if dl>0 or du<0:
            if i*j<0:
                while h-g>1:
                    b=(g+h)//2
                    if point(b)[3]==i:g=b
                    else:h=b
                out.append((g,h,i,j))
            continue
        # Mean value bound from either endpoint. Units J for values, m J^2 for derivatives.
        e=D0*J;w=h-g
        if l0*e+w*dl>0 or l1*e+w*du<0 or r0*e-w*du>0 or r1*e-w*dl<0:
            assert i==j!=0;continue
        assert h-g>1,(x,g,h)
        b=(g+h)//2
        todo.extend([(b,h),(g,b)])
    assert (-1)**len(out)==final
    return out,blocks,point(B)[3],final
def checks():
    assert 5**72>J*2**72 and J<16**19*math.factorial(19)
    for x,a,n in [([100,10,10,1,1,0],[1,-1,-1,1,1,-1],2),
                  ([3/1024,1/1024,1/1024,0],[1,-1,-1,1],1),
                  ([2,0,5,4],[1,-1,-1,1],0)]:
        roots,_,s,f=isolate(x,a)
        assert len(roots)==n
        if n==1:assert roots[0][0]>100*B
def main():
    checks()
    T=[];L=[];P=[];W=[]
    ref=read('liens',True)
    for idx,((key,x,a),r) in enumerate(zip(data(),ref,strict=True)):
        assert all(r[k]==str(v) for k,v in key.items())
        if r['cap']=='pos':roots=[];n=0;s=f=1
        else:roots,n,s,f=isolate(x,a)
        assert (s>0)==int(r['cond'])
        T.append(dict(row=idx,**key,n=len(roots),at_one=s,limit_side=f,intervals=n))
        for j,(g,h,l,u) in enumerate(roots):
            L.append(dict(row=idx,arm=key['arm'],root=j,lo=g,hi=h,unit=B,left=l,right=u,
                beta=fmt((g+h)/(2*B)),temp=fmt((2*B)/(g+h))))
        if idx%64==63:print(idx+1,len(L),sum(t['intervals'] for t in T),flush=True)
    for cols in [('arm',),('arm','campaign','dose')]:
        for k,r in groups(T,*cols):
            a=dict(arm=k['arm'],campaign=k.get('campaign','all'),dose=k.get('dose','all'))
            ids={v['row'] for v in r}
            Z=sorted([u for u in L if u['row'] in ids],key=lambda t:t['lo'])
            assert all(i['hi']<j['lo'] for i,j in zip(Z,Z[1:]))
            count=best=0;first=0;last=0
            for j,u in enumerate(Z):
                count+=u['left']
                if count>best:
                    best=count;first=u['hi'];last=Z[j+1]['lo'] if j+1<len(Z) else None
                W.append(dict(**a,after=u['row'],beta_lo=u['hi'],beta_hi=Z[j+1]['lo'] if j+1<len(Z) else '',negative=count))
            assert count==sum(t['limit_side']==-1 for t in r)
            P.append(dict(**a,n=len(r),neg1=sum(v['at_one']<0 for v in r),
                invariant=sum(v['n']==0 for v in r),one=sum(v['n']==1 for v in r),two=sum(v['n']==2 for v in r),
                more=sum(v['n']>2 for v in r),max_roots=max(v['n'] for v in r),
                negative_at_end=count,possible=sum(v['n']>0 for v in r),max_joint=best,first=first,last=last))
    print(P[:2],flush=True)
    save('temperature',P);save('racines',L);save('cartes',T,True);save('simultane',W,True)
if __name__=='__main__':main()
