"""C207. Test the classification reversal against independent scales, deletions and initial errors."""
from roles import *
def shape(x,y):
    # y=None asks whether mean error probability can cross 1/2.
    a=np.r_[np.ones(len(x),int),-np.ones(len(y),int)] if y is not None else np.r_[np.ones(len(x),int),-len(x)]
    z=np.r_[x,0. if y is None else y]
    i=sg(z@a)
    assert i
    c=criteria(z,a*i)
    if c['cap']=='pos':rt=[];one=end=1
    else:rt,blocks,one,end=isolate(z,a*i)
    return dict(n=len(x),linear=fmt(z@a/len(x)),initial=i,cap=c['cap'],roots=len(rt),one=i*one,final=i*end,
                sign=i if not rt else 0,temps=' '.join(fmt(2*B/(l+h)) for l,h,j,k in rt))
def p(M,t):return (1+np.tanh(M/(2*t)))/2
def main():
    R,_,_=raw();A=[];K=[];P=[];W=[];L=[];V=[]
    for where in ('early','late'):
        prefix='en-en-'+where+'-'
        x=R['rlvr'][0][prefix+'self'];y=R['qwen'][0][prefix+'self'];g=R['rlvr'][0][prefix+'guest']
        for target in ['rlvr','qwen','sft']:
            m,r,c=R[target]
            V.append(dict(model=target,where=where,**shape(m[prefix+'self'],None)))
            a,b,d=[c[prefix+z] for z in ('self','guest','mark')]
            assert (a*b*d!=0).all()
            ok=(c['en-neutral']==-1)&(c['en-votes']==-1)
            rec=(c['en-recall0']==np.tile([1,-1,1,-1],12))&(c['en-recall1']==np.tile([-1,1,-1,1],12))
            for j in range(48):
                P.append(dict(model=target,where=where,i=j//4,code=j//2%2,speaker=j%2,ok=int(ok[j]),
                      recall=int(rec[j]),pattern=''.join('X' if v[j]==1 else 'O' for v in (a,b,d))))
        for k in [.5,1,2]:
            A.append(dict(where=where,qwen_inverse=k,**shape(x,k*y)))
        for j in range(13):
            keep=np.arange(48)//4!=j
            if j<12:
                # The full-data cap criterion resolves the common-temperature ranking,
                # but it need not hold on every subset.
                W.append(dict(where=where,omitted=j,contrast='cross',**shape(x[keep],y[keep])))
                if where=='late':W.append(dict(where=where,omitted=j,contrast='guest',**shape(x[keep],g[keep])))
        for t in [.01,.03,.05,.1,.13264,.15,.2,.25,.3,.4,.5,.6,.7,.75,1,1.5,2,4,8,16,32,64,128]:
            a=p(x,t);b=p(y,t);c=p(g,t)
            K.append(dict(where=where,temp=t,tulu=fmt(a.mean()),guest=fmt(c.mean()),qwen=fmt(b.mean()),
                difference=fmt((a-b).mean()),role=fmt((a-c).mean()),tulu_minus_qwen_at_1=fmt((a-p(y,1)).mean()),
                tulu_at_1_minus_qwen=fmt((p(x,1)-b).mean())))
    for where in ('early','late'):
        d={s:[t for t in P if t['where']==where and t['model']==s] for s in R}
        for left,right in [('rlvr','qwen'),('rlvr','sft')]:
            for both in [0,1]:
                a,b=d[left],d[right]
                idx=[j for j in range(48) if a[j]['ok']*b[j]['ok'] and (not both or a[j]['recall']*b[j]['recall'])]
                def count(s):
                    return sum(d[s][j]['pattern']=='XOO' for j in idx)
                def count2(s):
                    return sum(d[s][j]['pattern'][0]=='X' for j in idx)
                L.append(dict(where=where,left=left,right=right,require_recall=both,n=len(idx),
                    left_error=count2(left),right_error=count2(right),left_only=count(left),right_only=count(right),
                    shared=sum(d[left][j]['pattern']==d[right][j]['pattern']=='XOO' for j in idx)))
    save('independant',V);save('rapport',A);save('retraits',W);save('courbes',K);save('configurations',P);save('communs',L)
    print(V,A,flush=True)
if __name__=='__main__':main()
