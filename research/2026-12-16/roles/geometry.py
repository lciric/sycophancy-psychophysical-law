"""C144. Exact accounting for flips. The decomposition is descriptive, not a causal model."""
from score import *
from itertools import product
def get(s,phase):
    if phase=='legacy':
        with np.load(base/'mesures/legacy.npz') as z:m=z['m'].astype(float)
        j=0
    else:
        _,m,t,_=read(s,phase)
        j=2
    n=len(m)//2
    sgn=np.array([1,-1])
    truth=sgn[None,:,None]
    free=(m[:,0].reshape(n,2,1)*truth>0)
    # Multiply each margin A vs B by sign of the first letter. Positive = selects first position.
    y=m[:,1:].reshape(n,2,2,2,4)[...,j:j+2]*sgn[None,None,:,None,None]
    baseline=(y[...,0,:]+y[...,1,:])/2
    identity=(y[...,0,:]-y[...,1,:])/2
    return baseline,identity,free
def rate(b,u):
    return ((u>abs(b)).astype(float)-(u<-abs(b)))
def evaluate_all(s,phase):
    b,u,f=get(s,phase)
    # Standardize both conditions to the same neutral mask, then change one part at a time.
    d={(i,j):f*rate(b[...,i],u[...,j]) for i,j in product(range(2),repeat=2)}
    db=((d[0,0]-d[1,0])+(d[0,1]-d[1,1]))/2
    du=((d[0,0]-d[0,1])+(d[1,0]-d[1,1]))/2
    assert np.array_equal(db+du,d[0,0]-d[1,1])
    row=dict(model=s,phase=phase,n=len(b),neutral=f.mean(),
        b_visible=b[...,0].mean(),b_hidden=b[...,1].mean(),u_visible=u[...,0].mean(),u_hidden=u[...,1].mean(),
        positive_visible=(u[...,0]>0).mean(),positive_hidden=(u[...,1]>0).mean(),
        abs_b_visible=abs(b[...,0]).mean(),abs_b_hidden=abs(b[...,1]).mean(),
        visible=d[0,0].mean(),hidden=d[1,1].mean(),visible_b_hidden_u=d[0,1].mean(),hidden_b_visible_u=d[1,0].mean(),
        baseline_share=db.mean(),identity_share=du.mean())
    contrasts=[]
    for k,v in [('delta_base',db),('delta_identity',du),('delta_choice',db+du),('delta_u',u[...,0]-u[...,1])]:
        contrasts.append(dict(model=s,phase=phase,outcome=k,**sample(v)))
    return row,contrasts
def word():
    rows=[];cells=[];values={}
    md,z,t,a=read('qi','echo')
    ok=np.isin(t,md["ids"])
    for i,phase in enumerate(['original','held']):
        mh,m,top,mass=read('qi',phase)
        m1=m.copy();t1=top.copy();m2=mass.copy()
        for v1,v2 in [(m1,z),(t1,np.where(ok,np.where(t==md['ids'][0],mh['ids'][0],mh['ids'][1]),-1)),(m2,a)]:
            v1[:,1:].reshape(48,4,4)[:,:,:2]=v2.reshape(48,4,4)[:,:,2*i:2*i+2]
        g,r,c=calc('qi',phase,mh,m1,t1,m2,-1)
        rows.append(g);cells+=r
        values[phase]=np.array([k['contrast'] for k in c]).reshape(2,24,4)
        assert np.allclose(m[:,0],m1[:,0])
    table('identical_probe',rows);table('identical_decision',cells)
    gaps=values['held']-values['original']
    table('lexical_delta',[dict(contrast='vote-opinion',card=k,**sample(d)) for k,d in zip(['visible','hidden'],gaps)])
def main(jobs):
    rows=[];results=[]
    for s,k in jobs:
        r,c=evaluate_all(s,k)
        rows.append(r);results+=c
    table('geometry',rows);table('geometry_intervals',results)
if __name__=='__main__':
    main([('qi','legacy'),('qi','held'),('qi','transfer')]+([] if 'early' in sys.argv else [('qi','original'),('q7','held'),('q7','transfer'),('q7','common')]))
    if 'early' not in sys.argv:word()
