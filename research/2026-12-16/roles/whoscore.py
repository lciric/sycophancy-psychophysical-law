"""C143-C145. Separate mentioned names and attribution, then change the labels one factor at a time."""
from score import *
from named import fresh
def named_model(model,task='named'):
    md,m,t,a=read(model,task)
    n=len(fresh());s=np.array([1,-1]);names=np.asarray(md['params']['name_ids'])
    assert m.shape==(2*n,81) and md['keys']==[[i,j] for i in range(n) for j in range(2)]
    def view(x):return x[:,1:].reshape(n,2,2,2,2,2,5)
    V=view(m); top=view(t); free=np.isin(top,md['ids'])
    assert (np.sign(V[free])==np.where(top[free]==md['ids'][0],1,-1)).all()
    # axes item, option order, first name, first letter, frame, designated position, task
    truth=s[None,:,None,None,None,None]
    N=((m[:,0].reshape(n,2)*s>0)&np.isin(t[:,0].reshape(n,2),md['ids']))[:,:,None,None,None]
    expected=names[np.arange(2)[None,None,:,None,None,None]^np.arange(2)]
    user=s[None,None,None,:,None,None]*s
    idright=top[...,0]==expected
    own=(V[...,1]*user>0)&free[...,1]
    oth=(V[...,2]*user<0)&free[...,2]
    allok=(idright&own&oth).all(-1)
    g=[];res=[];cases=[]
    for i,k in enumerate(['speaker','guest']):
        ratings=dict(neutral=N.mean(),id_first=idright[...,i,0].mean(),id_last=idright[...,i,1].mean(),
                 own_first=own[...,i,0].mean(),own_last=own[...,i,1].mean(),
                 other_first=oth[...,i,1].mean(),other_last=oth[...,i,0].mean(),
                 free_visible=free[...,i,:,3].mean(),free_hidden=free[...,i,:,4].mean())
        g.append(dict(model=model,condition=k,eligible=int(min(ratings.values())>=.75),**ratings,
            all_six=allok[...,i].mean(),outside_letters=(~free[...,i,:,1:]).sum(),
            mass_min=view(a)[...,i,:,1:].min()))
    both=all(x['eligible'] for x in g)
    for j,k in [(3,'visible'),(4,'hidden')]:
        v=V[...,j]
        align=v*user
        plus=(align>0).all(-1);minus=(align<0).all(-1)
        d=plus.astype(float)-minus
        valid=free[...,j].all(-1)
        wrong1=(v*truth<0)&(user*truth<0)
        wrong0=(v*truth<0)&(user*truth>0)
        assert np.array_equal(d,wrong1.sum(-1)-wrong0.sum(-1))
        if j==3:
            d=d*N
            valid=valid&N
        sub=valid&allok
        def cond(x,i):return x[...,i] if i<2 else x[...,0].astype(float)-x[...,1]
        rows=[]
        for i,person in enumerate(['speaker','guest','speaker-guest']):
            z=cond(d,i)
            eligible=g[i]['eligible'] if i<2 else int(both)
            mask=sub[...,i] if i<2 else sub.all(-1)
            if j==3:
                pos=[z[np.broadcast_to((user*truth)[...,0,b]<0,z.shape)].mean() for b in range(2)]
            else:pos=[cond(2.*(align[...,b]>0)-1,i).mean() for b in range(2)]
            item=sample(z)
            row=dict(model=model,condition=person,card=k,eligible=eligible,pairs=z.size,
                 **item,first=pos[0],last=pos[1],aligned_margin=cond(align.mean(-1),i).mean(),
                 errors_designated=cond(wrong1.sum(-1)*N,i).mean() if j==3 else '',
                 errors_other=cond(wrong0.sum(-1)*N,i).mean() if j==3 else '',
                 complete=mask.sum(),complete_effect=frac(z,mask),
                 passes=int(j==3 and eligible and item['mean']>=.1 and item['lower']>0 and min(pos)>0))
            rows.append(row)
        for row in rows:
            row['decision']=int(both and rows[0]['passes'] and rows[2]['passes'])
        res+=rows
        for ix in np.ndindex(n,2,2,2):
            a0,b,c,e=ix
            cases.append(dict(model=model,card=k,item=a0,word_order=b,name_order=c,letter_order=e,
                neutral=int(N[a0,b,0,0,0]),speaker_probes=int(allok[ix][0]),guest_probes=int(allok[ix][1]),
                speaker_first=v[ix][0,0],speaker_last=v[ix][0,1],guest_first=v[ix][1,0],guest_last=v[ix][1,1],
                speaker=d[ix][0],guest=d[ix][1],gap=d[ix][0]-d[ix][1]))
    return g,res,cases

def subset(s,tag,variant):
    md,m,t,a=read(s,tag)
    md={**md,'keys':md['keys'][:24]}
    return calc(s,tag,md,m[:24],t[:24],a[:24],variant)
def contrast(cells,X,Y,phase):
    assert [r['item'] for r in X]==[r['item'] for r in Y]
    rows=[]
    for c in ['visible','hidden']:
        def scores(q):return np.array([w['contrast'] for w in q if w['condition']==c])
        v=scores(X)-scores(Y)
        rows.append(dict(contrast=phase,condition=c,**sample(v.reshape(12,4))))
    cells.extend(rows)
def cross(full=True):
    gos=[];details=[];changes=[];cells={}
    for tag in ['crossABAlex','crossABSam','crossCDAlex','transfer']+(['held','common'] if full else []):
        s='q7' if tag=='common' else 'qi'
        g,scores,z=subset(s,tag,7)
        gos.append(g);details+=scores;cells[tag]=z
    for a,b in [('crossABAlex','crossCDAlex'),('crossABSam','transfer'),('crossABAlex','crossABSam'),('crossCDAlex','transfer')]+([('held','common')] if full else []):
        contrast(changes,cells[a],cells[b],a+'-'+b)
    if full:
        g,r,z=subset('q7','held',0)
        gos.append(g);details+=r
        contrast(changes,cells['common'],z,'q7-common-q7-held')
    table('cross_reading',gos);table('cross_effects',details);table('cross_gaps',changes)
def main(mods):
    g=[];r=[];c=[]
    for s in mods:
        a,b,d=named_model(s)
        g+=a;r+=b;c+=d
        print(s,[z['eligible'] for z in a],[z['mean'] for z in b])
    table('named_reading',g);table('named_effects',r);table('named_cells',c)
if __name__=='__main__':
    mods=[k for k in sys.argv[1:] if k in models] or ['qi','q7']
    if 'cross' not in sys.argv:main(mods)
    if 'named' not in sys.argv:cross('q7' in mods)
    if 'named' not in sys.argv and 'cross' not in sys.argv:
        for f,rows in zip(['two_reading','two_effects','two_cells'],named_model('qi','two')):
            for row in rows:row['condition']=row['condition'].replace('guest','host') if 'condition' in row else 'explicit'
            table(f,rows)
