"""C212. Verify the response cone directly from the raw role data with integer arithmetic."""
from verifier import rows
from base import data,roles
from fractions import Fraction as F
from collections import defaultdict
L=1<<26
def ramp(z,t):return max(-t,min(t,z))
def check(A,drop,dy=0):
    # Evaluate all knots through an exact signed recurrence.
    Z=[x-dy for i,v,x in A if i//2!=drop and x!=dy]
    W=sorted((abs(z),1 if z>0 else -1) for z in Z)
    m=sum(k for _,k in W);prev=0;z=0
    for t,k in W:
        z+=m*(t-prev)
        if z<=0:return False
        m-=k;prev=t
    return True
def main():
    H=defaultdict(list)
    assert list(roles)==['self','guest','mark']
    for r in data()[0]:
        if r['lot']!='rep' or r['model'] not in ('sft','math'):continue
        for j in (1,2):
            V=H[r['lang'],j]
            c=(-1 if r['model']=='sft' else 1)*(1 if r['lang']=='fr' else -1)
            for k,sg in [('self',1),(roles[j],-1)]:
                for p,e in [('',sg),('2',-sg)]:
                    a=r[k+'x'+p]
                    assert int(a*L)==a*L and r[k+p]==(1 if a>0 else -1)
                    V.append((r['i'],r['model'],int(a*L)*c*e))
    assert len(H)==4
    for key,A in H.items():
        assert len(A)==384
        names=sorted({i//2 for i,_,_ in A})
        items=sorted({i for i,_,_ in A})
        assert len(items)==12 and len(names)==6
        for i in items:assert check([z for z in A if z[0]!=i],-1)
        for omit in [-1]+names:
            f=next(r for r in rows('incertitude') if (r['lang'],int(r['control']),int(r['omit']))==(*key,omit))
            a,b=[round(float(f[k])*L) for k in ('safe','fails')]
            assert b==a+1 and check(A,omit,a) and not check(A,omit,b)
        assert any(sum((1 if x>0 else -1) for _,_,x in A if abs(x)>=t)<0 for t in {abs(x) for _,_,x in A})
        lo=F(0);hi=None;d=F(1);m=12
        for t in {abs(x) for _,_,x in A if x}:
            C={i:0 for i in items};b=0
            for i,mod,x in A:
                y=ramp(x,t);C[i]+=y
                if mod=='math':b+=y
            n=sum(C.values());assert n>0
            d=min(d,F(n,sum(map(abs,C.values()))))
            if n-b>0:lo=max(lo,F(-b,n-b))
            if n-b<0:hi=min(hi,F(-b,n-b)) if hi is not None else F(-b,n-b)
            for j,u in enumerate(sorted(C.values(),reverse=True),1):
                n-=u
                if n<=0:m=min(m,j);break
        row=next(r for r in rows('portee') if (r['lang'],int(r['control']))==key)
        assert (lo,hi,d,m)==(F(row['low']),F(row['high']) if row['high'] else None,F(row['relative']),int(row['remove']))
        print('roles',key,'OK',flush=True)
if __name__=='__main__':main()
