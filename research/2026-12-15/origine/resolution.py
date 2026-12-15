"""Equal-grid comparison of timing hypotheses for C76, including exact BF16 aliases."""
from calib_scores import *
import hashlib
def lattice():
    gradient=np.arange(-16,17)/8
    peak=np.arange(-8,9)/16
    uv=[(float(i),float(j)) for i in gradient for j in peak]
    norm=np.array([i*i+j*j for i,j in uv])
    return np.exp2(gradient),np.exp2(peak),uv,norm
def grid(x,d,t,warm):
    # Each candidate is evaluated on ALL coefficients; no filtering by observed movement.
    a,b,pairs,_=lattice()
    g=(np.float32(2.5/128)*d[None,:])*a.astype('<f4')[:,None]
    m=np.float32(.1)*g;v=np.float32(.001)*g*g
    r=np.broadcast_to(x,(len(a),len(b),4096)).copy()
    update=np.empty_like(r)
    for i in range(2105-t):
        j=t+i
        rate=5.e-7*b*min((j-1)/warm,(2105.-j)/(2104-warm))
        den=np.sqrt(v)/np.float32(math.sqrt(1.-.999**j))+np.float32(1.e-8)
        factor=(rate/(1.-.9**j)).astype('<f4')
        np.multiply((m/den)[:,None,:],factor[None,:,None],out=update)
        if i>=240:
            z=r+update
            if np.array_equal(z,r):break
            r=z
        else:r+=update
        m*=np.float32(.9);v*=np.float32(.999)
    return (rounded(r).view('<u4')>>16).astype('<u2').reshape(len(pairs),-1)
def main(dest):
    meta=read('contact')['early']
    dates=np.array([r['step'] for r in meta])
    assert np.array_equal(dates,np.arange(1,5))
    x,y,a,b=np.frombuffer(gzip.decompress((M/'early.f32.gz').read_bytes()),dtype='<f4').reshape(4,len(meta),4096)
    d=a-b
    _,_,uv,norm=lattice();central=uv.index((0.,0.))
    def bits(p):return (p.view('<u4')>>16).astype('<u2')
    rules={}
    for name,q,g,warm in [('nominal',dates,d,210.),('earlier',np.maximum(dates-1,1),d,210.),
                      ('later',dates+1,d,210.),('accelerate',dates,d,1683/8),
                      ('skip',dates,d*(dates>1)[:,None],210.)]:
        mat=np.stack([grid(x[i],g[i],int(t),warm) for i,t in enumerate(q)],axis=1)
        assert np.array_equal(mat[central],bits(forecast(x,g,q,warm=warm)))
        for k in (.25,.5,2.,4.):
            idx=uv.index((math.log2(k),0.))
            assert np.array_equal(mat[idx],bits(forecast(x,g,q,k,warm)))
        rules[name]=mat
        print('full grid',name,mat.shape)
    actual=bits(y);start=bits(x)
    families={'observed':actual,'generated_nominal':rules['nominal'][central],'generated_later':rules['later'][central]}
    rows=[];cv=[];tuning=[];examples=[]
    for source,target in families.items():
        for name,mat in rules.items():
            error=np.count_nonzero(mat!=target,axis=2)
            totals=error.sum(1)
            def choose(e):return int(np.lexsort((np.arange(len(norm)),norm,e))[0])
            pick=choose(totals)
            win=np.flatnonzero(totals==totals[pick])
            prediction=mat[pick]
            patterns={mat[i].tobytes() for i in win}
            same=np.flatnonzero(np.all(mat==prediction,axis=(1,2)))
            if len(same)>1:
                other=max(same,key=lambda i:(uv[i][0]-uv[pick][0])**2+(uv[i][1]-uv[pick][1])**2)
                assert uv[pick]!=uv[other] and np.array_equal(mat[pick],mat[other])
                examples.append(dict(source=source,clock=name,errors=totals[pick],log2grad=uv[pick][0],log2rate=uv[pick][1],
                            other_grad=uv[other][0],other_rate=uv[other][1],bf16_sha256=hashlib.sha256(prediction.tobytes()).hexdigest()))
            held=0
            for j in range(len(x)):
                idx=choose(totals-error[:,j]);held+=int(error[idx,j])
                cv.append(dict(source=source,clock=name,step=j+1,log2grad=uv[idx][0],log2rate=uv[idx][1],
                        observed=np.count_nonzero(target[j]!=start[j]),errors=error[idx,j],training=totals[idx]-error[idx,j]))
            rows.append(dict(source=source,clock=name,observed=np.count_nonzero(target!=start),
                             initial=totals[central],best=totals[pick],held=held,ties=len(win),patterns=len(patterns),
                             aliases=len(same),log2grad=uv[pick][0],log2rate=uv[pick][1]))
            if source=='observed':
                for i,(l,r) in enumerate(uv):
                    tuning.append(dict(clock=name,log2grad=l,log2rate=r,errors=totals[i],
                              **{'step'+str(j+1):int(k) for j,k in enumerate(error[i])}))
            if source=='generated_'+name:assert totals[pick]==0
    for label,items in [('clock',rows),('hold',cv),('grid',tuning),('witness',examples or [dict(status='no aliases at optimum')])]:
        save(dest,'resolution_'+label,items)
if __name__=='__main__':main(Path(sys.argv[1]))
