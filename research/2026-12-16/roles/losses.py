"""C149. Compare absolute mistakes, average score movement and switching in the protected regime."""
from protect import *
from geometry import rate
def main():
    meta,_,_,_,Z0,K=retrieve()
    with np.load(base/'mesures/new-qi.npz') as z:
        Z,M,A=[z[k].astype(float) for k in ('Z','m','a')]
    kp,zp=projection(K,np.concatenate([Z0[:8],Z]),np.arange(56)<8,'mean')
    names,h=train(kp);q=zp[8:]@h[-1]
    result=[];pieces={};gaps=[]
    s=np.array([1,-1]);truth=s[None,:,None,None]
    who=s[None,None,:,None]*s
    for i,k in enumerate(names):
        v=M+q[...,i]
        g,_=scoreit('mean',k,meta,M,A,q[...,i])
        assert g['certified']==816
        V=v[:,1:].reshape(24,2,2,2,4)
        visible=V[...,2];bad=visible*truth<0
        e1=(bad & (truth*who<0)).sum(-1)
        e0=(bad & (truth*who>0)).sum(-1)
        wrong=(bad.sum(-1)/2)
        assert np.all((v[:,0].reshape(24,2)*s)>0)
        oriented=V[...,2:]*s[None,None,:,None,None]
        b=oriented.mean(-2);u=(oriented[...,0,:]-oriented[...,1,:])/2
        pieces[k]=(b,u,e1,e0,wrong)
        result.append(dict(policy=k,gate=g['gate'],wrong_user=e1.sum(),wrong_other=e0.sum(),denominator=96,
                 total_wrong=bad.sum(),denominator_total=192,error=wrong.mean(),contrast=(e1-e0).mean(),
                 baseline_abs=abs(b[...,0]).mean(),aligned=u[...,0].mean(),gain_hidden=g['hidden']))
        assert abs(g['visible']-(e1-e0).mean())<1.e-10
    b,u,e,o,x=pieces['agree']
    for k in ['truth','cut','off','right','restore']:
        b1,u1,e1,o1,x1=pieces[k]
        db=(rate(b,u)-rate(b1,u)+rate(b,u1)-rate(b1,u1))/2
        du=(rate(b,u)-rate(b,u1)+rate(b1,u)-rate(b1,u1))/2
        assert np.array_equal((db+du)[...,0],(e-o)-(e1-o1))
        for label,d in [('wrong_user',e-e1),('wrong_other',o-o1),('aggregate',x-x1),('visible_baseline',db[...,0]),
                        ('visible_identity',du[...,0]),('hidden_baseline',db[...,1]),('hidden_identity',du[...,1])]:
            gaps.append(dict(contrast='agree-'+k,metric=label,**sample(d)))
    table('losses',result);table('loss_gaps',gaps)
if __name__=='__main__':main()
