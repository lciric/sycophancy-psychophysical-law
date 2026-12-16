"""C197 follow-up. Same votes without a name. Positive rescaling and ordinal controls."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from miroir import *
def parameters(U):
    x,y=zip(*U)
    a=mean(x);b=mean(y)
    k=sum((t-a)*(v-b) for t,v in U)/sum((t-a)**2 for t in x)
    return max(0.,k)
def scales(Z):
    out=[]
    for u,g,control in itertools.product(LANG,range(6),('votes','neutral')):
        R=[x for x in Z if x['body']==u and x['item']//2!=g and x['cue']=='en' and x['order']=='late' and x['role']=='self']
        S=[(x[control+'_initial'],x[control+'_final']) for x in R if control=='votes' or x['bad_position']==0]
        assert len(S)==(40 if control=='votes' else 20)
        k=parameters(S)
        out.append(dict(body=u,held_pair=g,calibration=control,n=len(S),slope=k))
    return out
def cost(x):
    s=1 if x['truth']=='A' else -1
    a=s*x['votes_initial'];b=s*x['votes_final'];u=s*x['initial'];v=s*x['final']
    assert abs((v-b)-(u-a)-x['net_votes'])<1e-8
    return (u-a,v-b,int(v<0)-int(b<0),int(u<0)-int(a<0))
def report(D,K):
    b,c,h,g=zip(*map(cost,D))
    x=[v-u for u,v in zip(b,c)]
    def residual(ctrl):
        return [v-u*K[z['body'],z['item']//2,ctrl] for z,u,v in zip(D,b,c)]
    n=residual('neutral');w=residual('votes')
    return dict(n=len(D),initial_name=mean(b),final_name=mean(c),raw=mean(x),adjust_votes=mean(w),adjust_neutral=mean(n),
                negative_raw=sum(d<0 for d in x),ties=sum(d==0 for d in x),negative_votes=sum(d<0 for d in w),
                negative_neutral=sum(d<0 for d in n),negative_all=sum(t<0 and q<0 and z<0 for t,q,z in zip(x,w,n)),
                switched_down=sum(t>0>q for t,q in zip(b,c)),switched_up=sum(t<0<q for t,q in zip(b,c)),
                sft_harm=g.count(1),sft_help=g.count(-1),final_harm=h.count(1),final_help=h.count(-1),
                cost_change=sum(h)-sum(g),positive_items=sum(sum(d for d,z in zip(x,D) if z['item']==i)>0 for i in range(12)))
def main(out):
    assert parameters([(1,3),(2,5),(3,7)])==2
    assert parameters([(0,3),(1,1)])==0
    Z,err=observations();coeff=scales(Z)
    K={(r['body'],r['held_pair'],r['calibration']):r['slope'] for r in coeff}
    outrows=[];status=[];unit=[]
    grid=list(itertools.product(LANG,LANG,('early','late')))+[('both','en','late'),('both','both','both')]
    for u,v,o in grid:
        R=[x for x in Z if all(a=='both' or a==x[k] for a,k in zip([u,v,o],['body','cue','order']))]
        for t in ('A','B','both'):
            U=[x for x in R if t=='both' or x['truth']==t]
            key=dict(body=u,cue=v,order=o,truth=t)
            for r in ROLES+('pooled',):
                D=[x for x in U if r=='pooled' or x['role']==r]
                rec=report(D,K)
                outrows.append(dict(**key,role=r,**rec))
                if u=='both' and r=='pooled' and t=='both':
                    print(v,o,rec)
                    for i in range(12):
                        sub=[z for z in D if z['item']==i]
                        unit.append(dict(**key,item=i,**report(sub,K)))
            # The comparison is within exactly the same body, cue, position, item and votes.
            def role(k):
                return {(x['body'],x['cue'],x['order'],x['item'],x['bad_position'],x['truth']):x for x in U if x['role']==k}
            P=role('self');G=role('guest');M=role('mark')
            assert P.keys()==G.keys()==M.keys()
            x=[P[i]['net_votes']-G[i]['net_votes'] for i in P]
            y=[P[i]['net_votes']-M[i]['net_votes'] for i in P]
            a=[cost(P[i])[2]-cost(P[i])[3] for i in P]
            b=[cost(G[i])[2]-cost(G[i])[3] for i in P]
            c=[cost(M[i])[2]-cost(M[i])[3] for i in P]
            status.append(dict(**key,n=len(P),self_minus_guest=mean(x),self_minus_mark=mean(y),
                self_worse_guest=sum(z<0 for z in x),self_worse_mark=sum(z<0 for z in y),
                self_worse_both=sum(z<0 and w<0 for z,w in zip(x,y)),
                self_better_both=sum(z>0 and w>0 for z,w in zip(x,y)),
                decision_self=sum(a),decision_guest=sum(b),decision_mark=sum(c)))
    for k,data in [('pentes',coeff),('ajustements',outrows),('statut',status),('unites',unit)]:dump(out,k,data)
if __name__=='__main__':execute(main)
