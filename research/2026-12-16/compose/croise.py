"""C213. Joint partial identification in the genuinely crossed lot. Missing roles never imputed."""
from commun213 import *
def main():
    H,_,seen,absent=data()
    assert len(absent)==1152 and not seen&absent
    S=[];W=[]
    for key,G in group([r for r in H if r['lot']=='cross'],'lang','cue','place').items():
        m={}
        for (u,),K in group(G,'model').items():
            assert len(K)==48
            count=[sum(r[k]==1 for r in K) for k in roles]
            assert all(abs(r[k])==1 for r in K for k in roles)
            m[u]=count
            S.append(dict(zip(('body','cue','place'),key),model=u,n=48,**dict(zip(roles,count))))
        for a,b in [('sft','rlvr'),('sft','qwen'),('rlvr','qwen')]:
            A,B=m[a],m[b]
            for j in (1,2):
                wrong=(B[0]-B[j])-(A[0]-A[j])
                # D ranges from w-N to w. Under monotonicity from 0 to w.
                L=wrong-96;R=wrong+96
                P=-B[j]-A[0];Q=B[0]+A[j]
                assert L<=P<=0<=Q<=R
                W.append(dict(zip(('body','cue','place'),key),first=a,last=b,control=j,wrong=wrong,
                   lo=L,hi=R,monotone_lo=P,monotone_hi=Q))
    emit('croise',W);emit('votes',S)
    print(len(absent),len(W),sum(z['monotone_lo']<0<z['monotone_hi'] for z in W))
if __name__=='__main__':main()
