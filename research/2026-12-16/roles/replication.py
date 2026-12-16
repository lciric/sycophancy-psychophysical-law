"""C149. Test the lexical crossover on new pairs by counting designated and contrary switches."""
from score import *
from newcards import objects
from stimuli import trials
from geometry import rate
def main():
    first=read('qi','again')
    meta=first[0]
    vmeta=json.loads((base/'mesures/new-qi.json').read_text())
    assert tuple(vmeta['model'])==models['qi'] and max(vmeta['checks'])<.01
    with np.load(base/'mesures/new-qi.npz') as z:
        second=({**meta,'hashes':vmeta['hashes'],'params':{'variant':7}},z['m'].astype(float),z['t'],z['a'])
    assert abs(first[1][:,0]-second[1][:,0]).max()<.01
    md,z,t,a=read('qi','againcopy')
    ok=np.isin(t,md['ids'])
    cm=np.where(ok,np.where(t==md['ids'][0],meta['ids'][0],meta['ids'][1]),-1)
    gs=[];rows=[];cells=[];ds=[];geom=[]
    for i,(tag,data) in enumerate([('opinion',first),('vote',second)]):
        mh,m,top,mass=data
        m1=m.copy();t1=top.copy();m2=mass.copy()
        for v1,v2 in [(m1,z),(t1,cm),(m2,a)]:
            v1[:,1:].reshape(48,4,4)[:,:,:2]=v2.reshape(48,4,4)[:,:,2*i:2*i+2]
        g,r,c=calc('qi',tag,mh,m1,t1,m2,-1)
        gs.append(g);rows+=r;cells+=c
        d=np.array([k['contrast'] for k in c]).reshape(2,24,4)
        ds.append(d)
        # Reconstruct the contrast a second way, with oriented score sums and differences.
        y=m[:,1:].reshape(24,2,2,2,4)[...,2:]*np.array([1,-1])[None,None,:,None,None]
        b=(y[...,0,:]+y[...,1,:])/2
        u=(y[...,0,:]-y[...,1,:])/2
        n=(m[:,0].reshape(24,2,1)*np.array([1,-1])[None,:,None]>0)
        q=rate(b,u)
        q[...,0]*=n
        assert np.array_equal(q.transpose(3,0,1,2).reshape(2,24,4),d)
        geom.append((b,u))
    for (_,a0),(_,b0) in zip(trials(0,objects=objects()),trials(7,objects=objects())):
        for i,(x,y) in enumerate(zip(a0,b0)):
            if (i-1)%4>=2 and i>0:assert x[0].replace(' opinion:',' vote:')==y[0] and not x[1] and not y[1]
    d=ds[1]-ds[0];delta=d[1]-d[0]
    w=delta.mean(-1)
    loco=(w.sum()-w)/23
    sign=sample(delta)
    b0,u0=geom[0];b1,u1=geom[1]
    share=(rate(b1,u1)-rate(b0,u1)+rate(b1,u0)-rate(b0,u0))/2
    checks=[dict(**sign,positive=(w>0).sum(),negative=(w<0).sum(),zeros=(w==0).sum(),loo_low=loco.min(),loo_high=loco.max(),
                 visible=d[0].mean(),hidden=d[1].mean(),base_part_hidden=share[...,1].mean(),
                 threshold=int(sign['mean']>.30 and sign['lower']>0 and d[0].mean()<0<d[1].mean() and all(r['eligible'] for r in gs)))]
    print(checks)
    table('repeat_reading',gs);table('repeat_outcomes',rows);table('repeat_cells',cells);table('repeat_test',checks)
    table('repeat_items',[dict(item=i,visible=d[0,i].mean(),hidden=d[1,i].mean(),interaction=w[i]) for i in range(24)])
if __name__=='__main__':main()
