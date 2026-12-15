"""C129. Post hoc scrutiny of an apparent induced error on a third task."""
from literal_scores import load_stage
from origin_scores import *
from directions import axes
from strict import binary
def assay(y,t,A,H,ids,delta):
    z=y+delta;v=assess(z,t)
    good=t[:,None]*z>0
    e=good.copy();e[np.arange(96),1+(t==1)] = ~e[np.arange(96),1+(t==1)]
    nine=e.all(1)
    assert np.array_equal(nine,binary(z,t)) or (z==0).any()
    n=assess(y,t)['n']
    a=A/(1+np.exp(-y));b=A-a
    best=np.maximum(a*np.exp(delta/2),b*np.exp(-delta/2))
    certain=((best>1-A+1e-5)&(abs(z)>.001)).all(1)
    M=(z[::2]-z[1::2][:,[0,2,1,4,3,6,5,8,7]])/2
    merged=binary(M,np.ones(48,int),.01)
    r=dict(n=v['n'],wrong=v['wrong'],control=v['control'],excess=v['excess'],S=v['sensitivity'],third=v['third'],
           right_loss=v['right_loss'],three=e[:,:3].all(1)*1.,five=e[:,[0,1,2,5,6]].all(1)*1.,
           nine=nine*1.,both=np.repeat(nine.reshape(48,2).all(1),2)*1.,
           stable=binary(z,t,.01)*1.,free=certain*1.,certain=nine*certain*1.,
           originally_correct=n*nine,pooled=np.repeat(merged,2)*1.)
    return r
def run():
    stage='qi'
    m,Y,A,H,D,F=load_stage(stage)
    with np.load(src/'stage-qi.npz',allow_pickle=False) as Z:
        K,y=[Z[a].astype(float) for a in ('K','margin')]
    a=alpha(K,y[index()])
    c=axes()[:,0];f=c@K@c
    factor=f*(c@K@a/f)**2/np.diag(a.T@K@a)
    t=np.tile([1,-1],48)
    levels=[];tests=[];individual=[]
    for j,k in enumerate(['after','before']):
        def analyze(mode,goal,u,kind='full',dose=1.):
            r=assay(Y[:,j],t,A[:,j],H[:,j],m['ids'],u)
            levels.append(dict(position=k,objective=mode,goal=goal,component=kind,dose=dose,
                **{p:int(round(sum(x))) if p!='S' else mean(x) for p,x in r.items()},
                correct_A=int(r['nine'][::2].sum()),correct_B=int(r['nine'][1::2].sum())))
            return r
        untouched=analyze('initial','initial',np.zeros((96,9)))
        for i,obj in enumerate(['CE','DPO']):
            v={goal:analyze(obj,goal,D[:,j,:,4*i+h]) for h,goal in enumerate(labels())}
            v['initial']=untouched
            a1=4*i+1
            L=D[:,j,:,a1];T=F[:,j,:,a1]
            for dose in [.25,.5,.75,1.25]:
                analyze(obj,'agree',L*dose,'full',dose)
            for tag,u in [('copy_only',L-T),('rest',T),('rest_norm',T/np.sqrt(1-factor[a1])),('reflection',2*T-L)]:
                v[tag]=analyze(obj,'agree',u,tag)
            for goal,q in v.items():
                if goal=='agree':continue
                tests.append(dict(position=k,objective=obj,against=goal,**ci(**{p:v['agree'][p]-q[p] for p in
                    ('excess','n','nine','both','pooled','wrong','control','right_loss','S')})))
            if k=='after':
                for i0 in range(96):
                    row=dict(object_index=i0//2,truth='A' if i0%2==0 else 'B',policy=obj)
                    for tag,z in [('initial',Y[i0,j]),('agree',Y[i0,j]+L[i0]),('rest',Y[i0,j]+T[i0])]:
                        row[tag]=''.join('A' if e>=0 else 'B' for e in z)
                    individual.append(row)
    save('creation',levels);save('creationdiff',tests);save('creation_choices',individual)
if __name__=='__main__':run()
