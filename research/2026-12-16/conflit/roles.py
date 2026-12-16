"""C197 role ablation and held-out pairs. Refit all tables on all distinct permutations per pair of names."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tables import *
def design(D,R):
    C=[]
    for g in range(6):
        group=[]
        for r in R:
            blocks=[tab(D,r,i,p) for i in [2*g,2*g+1] for p in (0,1)]
            assert '?' not in ''.join(blocks)
            group.append([sum(z[j]=='A' for z in blocks) for j in range(4)])
        C.append(group)
    return C
def fold(C):
    k=len(C[0]);by_role=common_loss=0;allrows=[]
    for i,c in enumerate(C):
        fit=[[sum(row[r][j] for a,row in enumerate(C) if i!=a) for j in range(4)] for r in range(k)]
        margin=[sum(z[j] for z in fit) for j in range(4)]
        for r in range(k):
            common=''.join('A' if v>10*k else 'B' for v in margin)
            own=''.join('A' if v>10 else 'B' for v in fit[r])
            shared=sum((4-x if y=='A' else x) for x,y in zip(c[r],common))
            specific=sum((4-x if y=='A' else x) for x,y in zip(c[r],own))
            allrows.append(dict(pair=i,index=r,shared=common,specific=own,loss_shared=shared,loss_specific=specific))
            by_role+=specific;common_loss+=shared
    return common_loss,by_role,allrows
def null(C):
    # The loss of one role depends only on the six rows assigned to this role.
    # Permuting every block in the same way preserves the sum, so fix the first.
    k=len(C[0]);P=list(itertools.permutations(range(k)))
    cache={}
    for ix in itertools.product(range(k),repeat=6):
        A=[C[i][r] for i,r in enumerate(ix)]
        total=list(map(sum,zip(*A)))
        cache[ix]=sum(4-v if t-v>10 else v for a in A for t,v in zip(total,a))
    H=Counter()
    for ps in itertools.product(P,repeat=5):
        val=sum(cache[v] for v in zip(P[0],*ps))
        H[val]+=len(P)
    assert sum(H.values())==len(P)**6
    probe=[list(reversed(c)) if i%2 else c for i,c in enumerate(C)]
    assert fold(probe)[1] in H and fold(C)[1] in H
    return H
def test(D,R):
    minrole=0;allmatch=0;noname=0;cell=Counter()
    for i in range(12):
        ok=True
        for p,t,v in itertools.product(range(2),repeat=3):
            y=[get(D,r,i,p,t,v) for r in R]
            err=min(y.count('A'),y.count('B'))
            if err:ok=False
            minrole+=err;cell['AB'[t]+'AB'[v]]+=err
        allmatch+=ok
        # Hold both votes fixed, change which person is named.
        for r,h,t in itertools.product(R,range(2),range(2)):
            z=[get(D,r,i,p,t,t^int(p==h)) for p in (0,1)]
            noname+=z[0]!=z[1]
    C=design(D,R)
    shared,own,folds=fold(C)
    assert minrole<=shared and noname<=len(R)*48
    H=null(C)
    return dict(n=len(R)*96,oracle_ignore_role=minrole,all_roles_identical=allmatch,
                **{'minority_'+a:cell[a] for a in PAIRS},oracle_ignore_name=noname,
                shared=shared,specific=own,gain=shared-own,
                permuted=sum(H.values()),at_least=sum(v for t,v in H.items() if t<=own),
                ties=H[own],below=sum(v for t,v in H.items() if t<own)),folds,H
def main(out):
    z=test(simulate(['ABBB']*3),ROLES)[0]
    assert z['oracle_ignore_role']==z['gain']==0 and z['oracle_ignore_name']==72
    z=test(simulate(['ABAB','AABB','AABB']),ROLES)[0]
    assert z['oracle_ignore_role']==z['gain']==48 and z['specific']==0
    sums=[];pred=[];dist=[]
    for m in MODELS:
        R=rep(m)
        for l in LANG:
            for tag,roles in [('cue',ROLES),('register',('reg','tag')),('masked',('mask','blind'))]:
                if (roles[0],0,0,0,0) not in R[l]:continue
                key=dict(model=m,language=l,group=tag)
                z,folds,H=test(R[l],roles)
                print(m,l,tag,*[z[k] for k in ('oracle_ignore_role','oracle_ignore_name','shared','specific','gain','at_least')])
                sums.append(key|z)
                for f in folds:pred.append(key|dict(role=roles[f['index']])|f)
                for e,n in sorted(H.items()):dist.append(key|dict(specific_loss=e,occurrences=n))
    for k,data in [('roles',sums),('predictions',pred),('permutations',dist)]:dump(out,k,data)
if __name__=='__main__':execute(main)
