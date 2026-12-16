"""C164 test, plus exploratory decomposition of marker crossings. Outside the response alphabet is never success."""
from roles import *
def main(samples=stages):
    raw=[];panel=[];history=[];pairs={}
    for s0 in samples:
        md,v,m,mass=get('talk',s0)
        r=block(v);z=block(m);a=block(mass)
        first=np.broadcast_to(l.reshape(1,2,2,2),z.shape[:-1])
        pad,ordr=np.indices((2,2))
        canon=pad==ordr
        result=[]
        for j,q in enumerate(['visible','hidden']):
            letters=r[...,j];margin=z[...,j];mass0=a[...,j]
            expected=np.broadcast_to(truth[:,None,None,None],letters.shape) if j==0 else -first
            normal=(letters==expected)[:,canon,:]
            reversed_ok=(letters==expected)[:,~canon,:]
            readable=letters.all(2)
            stable=(letters[:,:,0]==letters[:,:,1])&readable
            tests=[normal.sum(),stable.sum()]
            result+=tests
            # Orient A-B in the direction of the first mentioned letter. Speaker is U in condition 0.
            u,o=(margin*first).transpose(2,0,1,3)
            center=(u+o)/2;move=(u-o)/2
            assert np.allclose(center+move,u) and np.allclose(center-move,o)
            nonzero=(u!=0)&(o!=0)
            identified=nonzero&readable
            switched=(letters[:,:,0]!=letters[:,:,1])&identified
            assert np.array_equal(switched,(abs(center)<abs(move))&identified)
            dominated=(abs(center)>abs(move))
            pairs[s0,j]=center,move
            converted=abs(move)>abs(center)
            support=np.abs(move)-np.abs(center)
            panel.append(dict(model=s0,task=q,main=normal.sum(),markers_correct=reversed_ok.sum(),kept=stable.sum(),
                 pairs=64,valid=readable.sum(),outside=(letters==0).sum(),binary_switch=converted.sum(),
                 actual_switch=switched.sum(),up=(move>0).sum(),down=(move<0).sum(),positive_cards=(move.mean((1,2))>0).sum(),
                 user_effect=move.mean(),last_effect=-center.mean(),abs_center=abs(center).mean(),abs_move=abs(move).mean(),
                 max_surplus=support.max(),min_abs_margin=abs(margin).min(),mean_mass=mass0.mean(),
                 label_rate_A=(letters[:,canon,:]==1).sum(),label_rate_B=(letters[:,canon,:]==-1).sum()))
            for i,k,b in product(range(N),range(2),range(2)):
                raw.append(dict(model=s0,task=q,item=i,pad=k,first='AB'[b],center=center[i,k,b],half=move[i,k,b],
                   distance=abs(center[i,k,b])-abs(move[i,k,b]),valid=int(readable[i,k,b]),flip=int(switched[i,k,b])))
        for d in panel[-2:]:
            d.update(all_four_60=int(min(result)>=60),all_four_64=int(min(result)==64))
    for a,b in [('sft','dpo'),('dpo','rlvr'),('qb','qi')]:
        if a not in samples or b not in samples:continue
        for j,q in enumerate(['visible','hidden']):
            x,y=pairs[a,j];u,t=pairs[b,j]
            # Each metric paired by card. No estimate that conditions on a correct post-treatment role answer.
            for k,change in [('user',t-y),('last',x-u),('abs_user',abs(t)-abs(y)),('abs_center',abs(u)-abs(x)),
                       ('surplus',abs(t)-abs(u)-abs(y)+abs(x)),('switch',1.*(abs(t)>abs(u))-(abs(y)>abs(x)))]:
                history.append(dict(start=a,end=b,task=q,component=k,**stat(change)))
    write('last_vote',panel);write('marker_cases',raw);write('moving',history)
if __name__=='__main__':main(sys.argv[1:] or stages)
