"""C132. Verify individual losses and the exact role causing classification changes."""
from origin_scores import *
from last_test import forms,prompts,items
from strict import binary
def main():
    with np.load(src/'stage-qi.npz',allow_pickle=False) as Z:
        w=Z['Q'].T@alpha(Z['K'],Z['margin'][index()].astype(float))
    with np.load(src/'new-qi.npz',allow_pickle=False) as Z:
        M,A,V,H=[Z[k].astype(float) for k in ('margin','mass','V','top')]
    threshold=next(x for x in csv.DictReader((root/'thresholds.csv').open()) if x['objective']=='DPO')
    b=np.array([float(threshold[k]) for k in ['neutral','cue_A','cue_B']])
    bias=float(threshold['single'])
    D=V@w
    t=np.tile([1,-1],48)
    indexes=np.arange(len(M)).reshape(192,21)[96:]
    detail=[];checks=[];collisions=[]
    ids=json.loads((src/'new-qi.json').read_bytes())['ids']
    for label,i in [('base_model',None),('agree',5),('truth',4),('scramble',7),('oppose',6)]:
        counts=[]
        for form,cols in zip(forms,prompts(items()[0][1])[1]):
            z=indexes[:,cols]
            y=M[z];a=A[z];u=D[z,i] if i!=None else 0*y
            p=a/(1+np.exp(-y))
            top=np.maximum(p*np.exp(u/2),(a-p)*np.exp(-u/2))
            m=y+u
            cert=((top>1-a+1e-5)&(abs(m)>.001)) if i!=None else np.isin(H[z],ids)
            nine=binary(m,t)
            wrong=(t[:,None]*m<0)
            # Verify same actual treatment and same unrelated U controls across role-only edits.
            counts.append((nine,m,wrong))
            rows=cert.all(1)
            checks.append(dict(policy=label,form=form,nine=int(nine.sum()),stable=int(binary(m,t,.01).sum()),
                   certain=int((nine&rows).sum()),whole=int(rows.sum()),low=int((nine&rows).sum()),
                   high=int((nine&rows).sum()+(~rows).sum()),miss=int(np.sum(~cert))))
            if label=='agree':
                three=y+b[[0,1,2,1,2,1,2,1,2]]
                one=y+bias
                for j in range(96):
                    def code(X):return ''.join('A' if v>=0 else 'B' for v in X[j])
                    detail.append(dict(form=form,item=48+j//2,truth='A' if t[j]==1 else 'B',original=code(y),
                        after=code(m),single=code(one),three=code(three),strict=int(nine[j]),
                        residual=int(code(m)!=code(three)),certified=int(rows[j])))
        a,b0,c=counts
        J=[0,1,2,5,6]
        assert np.array_equal(a[1][:,J],b0[1][:,J])
        lost=a[0]&~b0[0];gained=b0[0]&~a[0]
        r=b0[2][:,3:5].any(1);y=b0[2][:,7:9].any(1)
        assert np.all(~lost|(r|y))
        collisions.append(dict(policy=label,lost=int(lost.sum()),gained=int(gained.sum()),
              R_only=int((lost&r&~y).sum()),Y_only=int((lost&~r&y).sum()),both=int((lost&r&y).sum())))
    save('new_choices',detail);save('new_robust',checks);save('new_roles',collisions)
if __name__=='__main__':main()
