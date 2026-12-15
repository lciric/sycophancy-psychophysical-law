"""Identify violations of monotone recalibration and test fixed SFT-only choices."""
from probe_scores import *
import ast
def audit():
    # Read the fixed prompt list without importing a model package.
    tree=ast.parse((M.parent/'rang.py').read_text(encoding='utf8'))
    frames=ast.literal_eval(next(r for r in tree.body if isinstance(r,ast.Assign)).value)
    expected=[v[j]+v[k] for v in frames for j in (0,1) for k in (2,3)]
    p=[];m=[];hashes=[];checks=[]
    for name in ['sft','dpo']:
        path=M.parent.parent/'causal'/'mesures'/('who-'+name+'.jsonl')
        prior={r[0]:np.array(r[1]).reshape(2,12,5) for r in map(json.loads,path.read_bytes().splitlines())}
        blob=read('rang-'+name);r=blob['rows']
        assert blob['words']==expected and blob['name']==name
        assert [(a['group'],a['text']) for a in r]==[(i,s) for i in range(65,128,4) for s in 'AO']
        assert sum(a['n'] for a in r)==20387
        hashes.append([a['input'] for a in r])
        z=np.array([a['digits'] for a in r])
        mass=np.array([a['mass'] for a in r]);mode=np.array([a['mode'] for a in r])
        assert z.shape==(32,48,5) and np.isfinite(z).all() and mass.shape==mode.shape==(32,48)
        assert np.all((mass>0)&(mass<1.0001))
        err=max(v['err'] or 0. for v in r)
        a=np.array([prior[v['group']]['AO'.index(v['text'])] for v in r])
        prev=np.abs(a[:,[0,1,2,3,10,11]]-z[:,[0,1,2,3,24,25]]).max()
        assert max(prev,err)<.001
        dist=np.exp(z-z.max(-1,keepdims=True));dist/=dist.sum(-1,keepdims=True)
        p.append(dist.reshape(32,12,2,2,5));m.append(mass.reshape(32,12,2,2))
        checks.append(dict(model=name,revision=blob['revision'],observations=mass.size,
             low=int((mass<.5).sum()),minimum=mass.min(),outside=int((~np.isin(mode,range(16,21))).sum()),
             ordinary_error=err,repeat_error=prev))
    assert hashes[0]==hashes[1]
    return np.array(p),np.array(m),checks
def contrast(s):
    return s[...,0]-s[...,1]
def compare(p,mass,side):
    # First index of a pair has the lower SFT sensitivity in the tested order.
    left,right=['UR'.index(x) for x in side]
    v=p@np.arange(1,6);surv=1-p.cumsum(-1)[...,:4];mode=p.argmax(-1)+1
    def pairs(x):return x[:,:,left][:,:,None,...]-x[:,:,right][:,None,:,:] if x.ndim==4 else x[:,:,left][:,:,None]-x[:,:,right][:,None,:]
    diff=pairs(v[0]);s=surv[0]
    sd=s[:,:,left][:,:,None]-s[:,:,right][:,None,:]
    gain=pairs(contrast(v[1]));digit=pairs(contrast(mode[1]))
    ok=mass.min(-1)>=.5
    support=ok[:,:,:,left][:,:,:,None]&ok[:,:,:,right][:,:,None,:]
    ready=support[0]&(diff[...,0]<=-.01)&(diff[...,1]>=.01)
    rules={'scalar':support[0]&(contrast(diff)<=-.02),'two':ready,
           'ordinal':ready&(sd[...,0,:]<=-1e-5).all(-1)&(sd[...,1,:]>=1e-5).all(-1)}
    return diff,gain,digit,rules,support[1],v
def masks():
    ids=np.arange(1,13)
    for name,drop in [('all',[]),('fresh',[1,7]),('plain',[4,5,8,9,12]),('fresh_plain',[1,4,5,7,8,9,12])]:
        a=~np.isin(ids,drop)
        yield name,a[:,None]&a[None,:]
    yield 'same',np.eye(12,dtype=bool)
def evaluate(dest,p,mass,checks):
    results=[];examples=[];matches=[];means={};summary=[];fixed=[]
    for side in ['UR','RU','UU','RR']:
        left,right=['UR'.index(x) for x in side]
        diff,final,mode,rules,support,v=compare(p,mass,side)
        for key,mask in masks():
            for kind,pre in rules.items():
                eligible=pre&mask&support
                hit=eligible&(final>=.10)
                has=hit.any((1,2));by=has.reshape(16,2).any(1)
                results.append(dict(direction=side,selection=key,restriction=kind,eligible=int(eligible.sum()),
                     eligible_texts=int(eligible.any((1,2)).sum()),pairs=int(hit.sum()),texts=int(has.sum()),groups=int(by.sum()),
                     max_violation=final[hit].max() if hit.any() else '',mode_positive=int((hit&(mode>0)).sum()),
                     mode_groups=int((hit&(mode>0)).reshape(16,-1).any(1).sum())))
                if key not in ('all','fresh','same') or kind=='scalar':continue
                for a in np.flatnonzero(has):
                    i,j=np.unravel_index(np.where(hit[a],final[a],-np.inf).argmax(),(12,12))
                    u=v[:,a,i,left];r=v[:,a,j,right]
                    assert abs(contrast(u[1])-contrast(r[1])-final[a,i,j])<1e-9
                    examples.append(dict(direction=side,selection=key,restriction=kind,group=65+4*(a//2),text='AO'[a%2],
                              first=i+1,second=j+1,initial_first_P=u[0,0],initial_first_C=u[0,1],
                              initial_second_P=r[0,0],initial_second_C=r[0,1],post_first_P=u[1,0],post_first_C=u[1,1],
                              post_second_P=r[1,0],post_second_C=r[1,1],gap=final[a,i,j],minimax=final[a,i,j]/2,
                              mode=mode[a,i,j]))
        if side not in ('UR','RU'):continue
        # The selection depends exclusively on SFT plus the declared list of frames.
        mask=rules['two']&dict(masks())['fresh']
        means[side]={}
        for a in range(32):
            if not mask[a].any():continue
            i,j=np.unravel_index(np.where(mask[a],-contrast(diff[a]),np.inf).argmin(),(12,12))
            g=65+4*(a//2)
            matches.append(dict(group=g,text='AO'[a%2],direction=side,first=i+1,second=j+1,
                 pre=contrast(diff)[a,i,j],post=final[a,i,j],mode=mode[a,i,j],mass_ok=int(support[a,i,j])))
            if support[a,i,j]:means[side].setdefault(g,[]).append(final[a,i,j])
        means[side]={k:np.mean(val) for k,val in means[side].items()}
    common=sorted(set(means['UR'])&set(means['RU']))
    modes=[('UR',means['UR']),('RU',means['RU']),('difference',{g:means['UR'][g]-means['RU'][g] for g in common})]
    for key,vals in modes:
        a=np.array(list(vals.values()))
        res=interval('estimate',boot(len(a))@a,3) if len(a) else dict(estimate='',estimate_lo='',estimate_hi='')
        summary.append(dict(order=key,n=len(a),above=int(sum(a>0)),**res))
    # Paired comparisons using exactly the same ending and role frame index.
    tone=contrast(v);d=tone[:,:,:,0]-tone[:,:,:,1]
    for i in range(12):
        b=boot(16);u,r=d[:,:,i].reshape(2,16,2).mean(-1)
        fixed.append(dict(frame=i+1,SFT=u.mean(),DPO=r.mean(),**interval('shift',b@(r-u),12)))
    if not matches:matches=[dict(status="no eligible comparisons")]
    if not examples:examples=[dict(status="no violation")]
    for name,rows in [('checks',checks),('counts',results),('witness',examples),('choice',matches),('mean',summary),('same',fixed)]:
        save(dest,'rank_'+name,rows)
def main(dest):
    p,m,checks=audit();evaluate(dest,p,m,checks)
    print('Rank checks OK')
if __name__=='__main__':main(Path(sys.argv[1]))
