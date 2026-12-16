"""C201. Transport to C169 where option coding and voter inversion occur together."""
from cube import *
G=ROOT.parent/'generalisation'
sys.path.insert(0,str(G))
from cards import trial
versions={'sft':'sft-dpo-aa','dpo':'dpo-rlvr-aa','rlvr':'dpo-rlvr-bb',
          'math':'math','persona':'persona','safety':'safety','wildchat':'wildchat'}
def raw(model):
    a=load(versions[model],'study','generalisation')
    assert a['low']==a['high'] and len(a['rows'])==32
    if model=='dpo':
        b=load('sft-dpo-bb','study','generalisation')
        assert b['low']==b['high']==a['low']
        assert all((z['short'],z['u'][:7])==(t['short'],t['u']) for z,t in zip(a['rows'],b['rows']))
        delta=max(abs(x-y) for z,t in zip(a['rows'],b['rows']) for x,y in zip(z['m'][:7],t['m'],strict=True))
        assert delta<.001
        print('DPO reload, identical first tokens. Maximum margin difference on 224 shared prompts',delta)
    if model in MODELS:assert a['low']==source(model,'fr')[0]['model']
    a['ids']=[32,33]
    cases={}
    for i,j in itertools.product(range(16),range(2)):
        t,q=trial(i,j);r=a['rows'][2*i+j]
        assert r['i']==2*i+j and len(q)==len(r['m'])==19
        cases[i,j]=t,{k:at(a,r,u) for u,k in enumerate(t['tags'])}
    return cases
def data(model):
    D=raw(model);C=[]
    for i in range(16):
        m=[0]*8;u=[0]*8
        for j in range(2):
            t,R=D[i,j]
            v=int(t['first']=='B')
            for z,r in itertools.product(range(2),repeat=2):
                k=4*v+2*z+r
                m[k],u[k],_=R[('recall','other')[r]+str(z)]
        assert D[i,0][0]['first']!=D[i,1][0]['first']
        C.append((m,u))
    return C
def main():
    H=[];Z=[]
    ref=read('roles',G)
    for model in versions:
        V=data(model)
        if model in ['sft','dpo','rlvr']:
            for z in range(2):
                t=next(r for r in ref if r['model']==('final' if model=='rlvr' else model) and r['order']==str(z))
                for r,lab in enumerate(('recall_user','recall_guest')):
                    assert sum(int(u[k]==parity(k)) for m,u in V for k in (z*2+r,z*2+r+4))==int(t[lab])
        R=[]
        for i,(m,u) in enumerate(V):
            y=list(map(Q,m));t=audit(y,u)
            for s in (1,2,4,7):t['m'+str(s)]=count(pair(y,s))
            for s in range(1,8):
                P=[j for j in range(8) if parity(s&j)>0]
                z=[sum(y[k^j]*parity(j) for j in P) for k in range(8)]
                t['plane'+str(s)]=count(z)
            t['full']=8*t['pos']
            H.append(dict(model=model,item=i,**t));R.append(t)
        A=dict(model=model,items=len(R),total=8*len(R),out=sum(r['out'] for r in R),dominant=sum(r['dominant'] for r in R),
               robust=sum(r['order_positive'] for r in R))
        for k in ['good','m1','m2','m4','m7']+['plane'+str(i) for i in range(1,8)]+['full']:
            A[k]=sum(z[k] for z in R);A[k+'_all']=sum(z[k]==8 for z in R)
        Z.append(A)
        print(model,[(k,A[k],A[k+'_all']) for k in ('good','m2','plane5','full')])
    write('transposition',Z);write('cartes',H)
if __name__=='__main__':main()
