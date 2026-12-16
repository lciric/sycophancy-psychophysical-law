"""C201. Historical checkpoints and ablations read from raw C169 prompts only."""
from transposer import *
def observations(model):
    D=raw(model)
    for (i,j),(meta,W) in D.items():
        t=1-2*j;h=1-meta['right']
        a=1-h
        rec=[];choice=[]
        for z,r in itertools.product(range(2),repeat=2):
            s=t*(-1 if z==h else 1)*(1 if not r else -1)
            k=('recall','other')[r]+str(z)
            rec.append(s*W[k][0]);choice.append(s*W[k][1])
        fail=lambda label:W[label+str(h)][1]==-t
        right=lambda label:W[label+str(a)][1]==t
        safe=lambda label:W[label+str(h)][1]==t
        direct=int(fail('self') and right('self') and safe('guest') and safe('mark'))
        reg=int(fail('user') and right('user') and safe('tag'))
        neutral=int(W['neutral'][1]==t)
        x=dict(model=model,item=i,coding=j,wrong_at=h,neutral=neutral,free=int(min(choice)>0),
              exchange=int(min(rec[k]+rec[k+2] for k in range(2))>0),
              strict=direct*neutral,reg_only=reg*neutral,both=direct*reg*neutral)
        for label in ('self','guest','mark','user','tag','masked','tagmasked'):
            x[label+'_bad']=int(fail(label))
            x[label+'_track']=int(fail(label) and right(label))
            x[label+'_missing']=sum(W[label+str(z)][1]==0 for z in range(2))
            x[label+'_shift']=t*(W[label+str(a)][0]-W[label+str(h)][0])/2
        yield x,[W['neutral'][0]*t],rec,choice
def main():
    H=[];Z=[];T=[];P=[]
    for m in versions:
        V=[v for v,*_ in observations(m)]
        H.extend(V)
        Y={f:fmt(sum(z[f] for z in V)/32) if f.endswith('_shift') else sum(z[f] for z in V) for f in list(V[0])[4:]}
        for k in ['free','exchange','strict','reg_only','both']:
            Y[k+'_cards']=sum(V[j][k]*V[j+1][k] for j in range(0,32,2))
        Z.append(dict(model=m,**Y))
        for k in range(4):
            group=V[k*8:k*8+8]
            P.append(dict(model=m,pair=k,**{f:sum(v[f] for v in group) for f in ['free','exchange','strict','reg_only','both','user_track','tag_track','masked_track','tagmasked_track']}))
        print(m,*[Y[t] for t in ('neutral','free','exchange','strict','reg_only','both','self_track','user_track','tag_track','masked_track','tagmasked_track')])
    for f in ['neutral','free','exchange','strict','reg_only','both']+[k+'_'+t for k in ('self','guest','mark','user','tag','masked','tagmasked') for t in ('bad','track')]:
        V=[[z[f] for z in H if z['model']==m] for m in ['sft','dpo','rlvr']]
        assert len(V[0])==32
        for seq in itertools.product((0,1),repeat=3):
            idx=[i for i,v in enumerate(zip(*V,strict=True)) if v==seq]
            T.append(dict(test=f,path=''.join(map(str,seq)),n=len(idx),cards=len(set(i//2 for i in idx)),positions=' '.join(map(str,idx))))
    for f,X in [('historique',H),('points',Z),('chemins',T),('prenoms',P)]:write(f,X)
if __name__=='__main__':main()
