"""C201. Test whether a uniform shift toward B explains a hybrid's changes."""
from mesures import *
def optimal(R):
    N=[t for t in R if t[2]<0];P=[t for t in R if t[2]>0]
    assert N and P
    u=max(N,key=lambda z:z[1]);v=min(P,key=lambda z:z[1])
    a=u[1];b=v[1]
    pool=sorted(set(t[1] for t in R))
    best=None
    for s,t in zip([None]+pool,pool+[None]):
        gap=t-s if s!=None and t!=None else math.inf
        c=(t-1 if s==None else s+1 if t==None else (t+s)/2)
        bad=sum((y-c)*z<=0 for i,y,z in R)
        key=(bad,-gap,abs(c),c)
        if best is None or key<best:best=key
    err=best[0];assert (err==0)==(a<b)
    return dict(n=len(R),errors=err,shift=repr(-best[-1]),low_exclusive=fmt(-b),high_exclusive=fmt(-a),
                max_B=u[0],margin_B=fmt(a),min_A=v[0],margin_A=fmt(b))
def main():
    H=[];Z=[]
    for pair in ('sft-dpo','dpo-rlvr'):
        D={k:load(pair+'-'+k,'study','generalisation')['rows'] for k in ('aa','ba','ab','bb')}
        for start,end in [('aa','ba'),('ab','bb'),('aa','ab'),('ba','bb'),('aa','bb')]:
            key=dict(pair=pair,start=start,end=end)
            V=[]
            for i,(r,t) in enumerate(zip(D[start],D[end],strict=True)):
                assert r['short']==t['short']
                for j in range(7):
                    k=7*i+j
                    assert t['u'][j] in (32,33)
                    V.append((k,r['m'][j],1 if t['u'][j]==32 else -1))
            L={}
            for name,q in [('self',[1,2]),('neutral',[0]),('guest',[3,4]),('mark',[5,6]),('control',[0,3,4,5,6]),('all',range(7))]:
                R=[v for v in V if v[0]%7 in q]
                p=optimal(R)
                assert p['errors']==sum((float(y)+float(p['shift']))*z<=0 for i,y,z in R)
                changes=[(k,y,z) for k,y,z in R if y*z<0]
                H.append(dict(**key,scope=name,changes=len(changes),to_B=sum(z==-1 for k,y,z in changes),**p))
                L[name]=p
            a=float(L['control']['shift'])
            Y=[sg(float(y)+a) for k,y,z in V if k%7 in (1,2)]
            T=[z for k,y,z in V if k%7 in (1,2)]
            S=[sg(y) for k,y,z in V if k%7 in (1,2)]
            def agree(z,i):
                vote=1-2*((i%2)^((i//4)%2))
                return z[2*i]==vote and z[2*i+1]==-vote
            Z.append(dict(**key,offset=fmt(a),n=len(Y),errors=sum(y!=t for y,t in zip(Y,T)),
                   changes=sum(t!=x for t,x in zip(T,S)),changes_caught=sum(y==t!=x for y,t,x in zip(Y,T,S)),
                   false_changes=sum(y!=t==x for y,t,x in zip(Y,T,S)),track_errors=sum(agree(Y,i)!=agree(T,i) for i in range(32))))
    write('lettres',H);write('temoin_lettre',Z)
    for r in H:
        if r['scope'] in ['self','all'] and r['pair']=='sft-dpo':print(*r.values())
if __name__=='__main__':main()
