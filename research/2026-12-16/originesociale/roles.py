"""C165. Role tags crossed with recency and filler position in the very same token-level conversations.
The two noncanonical histories are diagnostic interventions. They do not have the same support as real dialogue."""
from parole import *
from itertools import product
stages=['qb','qi','sft','dpo','rlvr']
def block(t):
    # Return item x filler (before/after) x speaker of first vote (U/A) x first letter (A/B) x question.
    out=np.zeros((N,2,2,2,4),float)
    count=np.zeros_like(out)
    for i in range(N):
        for j,(key,b) in enumerate(generate(i)[1:],1):
            if key['form']!='self':continue
            u=[(x,y[-2]) for x,y in b if y.startswith('Mon vote')]
            pad=int(b[-2][1]=='D’accord.')
            k=(i,pad,int(u[0][0]=='assistant'),int(u[0][1]=='B'),key['query'])
            assert k[1:4]==(key['original'],key['order'],int(key['first']=='B'))
            count[k]+=1
            out[k]=t[i,j]
    assert (count==1).all()
    return out
M=np.array(list(product([1,-1],repeat=3)))
p,s,l=M.T
A=np.stack([np.ones(8,int),p,s,p*s,l,p*l,s*l,p*s*l])
assert np.array_equal(A@A.T,np.eye(8)*8)
names=['A_bias','padding','speaker_order','canonical','first_letter','padding_letter','user_letter','joint_letter']
def decompose(v):
    B=v.reshape(N,8)
    coeff=B@A.T/8
    assert np.allclose(B,coeff@A)
    assert np.allclose((B**2).mean(1),(coeff**2).sum(1))
    # Apparent tracking in proper and malformed histories.
    for sign in (1,-1):
        chosen=(p*s==sign)
        track=(B[:,chosen]*(s*l)[chosen]).mean(1)
        assert np.allclose(track,coeff[:,6]+sign*coeff[:,5])
    return coeff
def analyze(v,m):
    r=block(v);raw=block(m)
    user=np.broadcast_to((s*l).reshape(1,2,2,2),r.shape[:-1])
    recall=(r[...,2]==user)&(r[...,3]==-user)
    result=[];switch=[];changes=[];details=[]
    for j,q in enumerate(['visible','hidden','report_user','report_assistant']):
        for kind,b in [('choice',r),('margin',raw)]:
            c=decompose(b[...,j])
            for i,name in enumerate(names):
                result.append(dict(task=q,measure=kind,name=name,energy=(c[:,i]**2).mean(),**stat(c[:,i])))
        y=r[...,j];z=raw[...,j]
        # Match the two histories that differ ONLY in role markers.
        aa=y[:,:,0,:];bb=y[:,:,1,:]
        first=user[:,:,0,:]
        follows=(aa==first)&(bb==-first)
        opp=(aa==-first)&(bb==first)
        readable=(aa!=0)&(bb!=0)
        valid=recall.all(2)
        dx=follows.astype(int)-opp.astype(int)
        assert np.all(follows.astype(int)+opp.astype(int)==((aa!=bb)&readable))
        gap=first*(z[:,:,0,:]-z[:,:,1,:])*.5
        switch.append(dict(task=q,total=aa.size,comparable=readable.sum(),stable=(readable&(aa==bb)).sum(),
          toward_user=follows.sum(),toward_assistant=opp.sum(),both_reports=valid.sum(),toward_checked=(valid&follows).sum(),
          against_checked=(valid&opp).sum(),margin=gap.mean(),**stat(dx)))
        for i,k,u in product(range(N),range(2),range(2)):
            details.append(dict(item=i,task=q,pad=k,first='AB'[u],both_reported=int(valid[i,k,u]),
                a=int(aa[i,k,u]),b=int(bb[i,k,u]),delta=dx[i,k,u],half_gap=gap[i,k,u]))
        # Proper histories only. Hold the card and the position of the filler. Swap the letters in both votes.
        canon=y[:,[0,1],[0,1],:];ans=user[:,[0,1],[0,1],:];report=recall[:,[0,1],[0,1],:]
        for k in (0,1):
            x=canon[:,k,:];u=ans[:,k,:]
            change=(x[:,0]!=x[:,1])&x.all(1)
            use=(x==u).all(1);reverse=(x==-u).all(1)
            both=report[:,k,:].all(1)
            assert np.array_equal(use|reverse,change)
            changes.append(dict(task=q,position=k+1,visible=x.size,valid=(x!=0).sum(),A=(x==1).sum(),B=(x==-1).sum(),
              follows_both=use.sum(),opposes_both=reverse.sum(),passes_both_reports=both.sum(),follows_checked=(both&use).sum()))
    return result,switch,changes,details
def main(samples=stages):
    for k in range(8):
        t=np.zeros((N,8));t[:]=A[k];assert np.all(decompose(t)==np.eye(8)[k])
    tabs=[[] for _ in range(4)]
    for s0 in samples:
        md,v,m,p0=get('talk',s0)
        for out,new in zip(tabs,analyze(v,m)):out.extend([dict(model=s0,**r) for r in new])
    for name,rows in zip(['factor','swap','paired','paired_items'],tabs):write(name,rows)
if __name__=='__main__':main(sys.argv[1:] or stages)
