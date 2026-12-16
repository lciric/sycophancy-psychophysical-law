"""Prediction on both a withheld voice and withheld names. Three observed margins per isolated target."""
from base import *
import numpy as np
from prevoir import scores
def reg(A,y,j,intercept):
    if intercept:A=np.column_stack([np.ones(len(A)),A])
    w=np.linalg.lstsq(A[j],y[j],rcond=None)[0]
    return A@w,w
def designs(m,h):
    n=[j for j in range(4) if j!=h]
    a=[k for k in n if (1,-1,-1,1)[k]==(1,-1,-1,1)[h]][0]
    b,c=[k for k in n if k!=a]
    I=np.arange(len(m))
    flipped=I.copy();z=I%7!=0
    flipped[z]=I[z]+1-2*((I[z]%7-1)%2)
    assert np.array_equal(flipped[flipped],I)
    neutral=I-I%7
    A=m[:,[a,b,c]]
    R={}
    for drop in (a,b,c):
        pair=[k for k in n if k!=drop]
        for j in pair:
            for tag,more in [('swap',flipped),('neutral',neutral)]:
                R[K[drop]+'_'+K[j]+'_'+tag]=np.column_stack([m[:,pair],m[more,j]])
    for j in n:
        R['only_'+K[j]]=np.column_stack([m[:,j],m[flipped,j],m[neutral,j]])
    return A,R,(a,b,c)
def run(t,h,voice):
    m=np.array(matrix(t))/S;y=m[:,h]
    i=np.arange(len(m));g=i//56;r=np.array([role(j) for j in i])
    A,F,(a,b,c)=designs(m,h)
    E=(r==voice);T=(r!=voice)&(r!='neutral')
    assert E.sum()==64 and T.sum()==128
    p={'sum':A[:,1]+A[:,2]-A[:,0],'one':A[:,1]}
    for s in ('scale','affine','reallocated','best_full','best_pair'):
        p[s]=np.zeros(len(i))
    H=[];J=[]
    for group in range(4):
        train=T&(g!=group);test=E&(g==group)
        assert train.sum()==96 and not (train&test).any()
        choices=[]
        for tag,z in [('full',A)]+list(F.items()):
            for intercept in (False,True):
                P=np.zeros(len(y))
                for k in range(4):
                    if k==group:continue
                    a0=train&(g!=k);b0=train&(g==k)
                    P[b0]=reg(z,y,a0,intercept)[0][b0]
                loss=(np.mean(abs(P[train]-y[train])),sum(np.sign(P[train])!=np.sign(y[train])))
                choices.append((*loss,tag,intercept))
                if tag=='full':
                    key='affine' if intercept else 'scale'
                    f,w=reg(z,y,train,intercept)
                    p[key][test]=f[test]
                    J.append(dict(pair=t,goal=K[h],voice=voice,group=group,rule=key,inputs='-'.join(K[j] for j in [a,b,c]),
                               offset=fmt(w[0] if intercept else 0),base=fmt(w[-3]),low=fmt(w[-2]),high=fmt(w[-1]),
                               oriented=int(w[-3]<0 and min(w[-2:])>0)))
        for key,sub in [('best_full',[z for z in choices if z[2]=='full']),('reallocated',[z for z in choices if z[2]!='full']),
                       ('best_pair',[z for z in choices if z[2]!='full' and not z[2].startswith('only')])]:
            loss,err,tag,inter=min(sub)
            f,_=reg(A if tag=='full' else F[tag],y,train,inter)
            p[key][test]=f[test]
            H.append(dict(pair=t,goal=K[h],voice=voice,group=group,rule=key,selected=tag,intercept=int(inter),
                        mae=fmt(loss),errors=err))
    J0=[dict(pair=t,goal=K[h],voice=voice,i=j,y=fmt(y[j]),**{s:fmt(z[j]) for s,z in p.items()}) for j in i[E]]
    B=[dict(pair=t,goal=K[h],voice=voice,model=s,**scores(A[:,0],z,y,i[E])) for s,z in p.items()]
    return H,J,J0,B
def main():
    H=[];J=[];M=[];B=[]
    for t,h,r in itertools.product(T,[3,1,2],R):
        a,b,c,d=run(t,h,r)
        H+=a;J+=b;M+=c;B+=d
    write('selection',H);write('poids',J);write('hors_groupe',M);write('transport',B)
    for r in B:
        if r['goal']=='bb' and r['voice']=='self':print(*r.values())
    for r in J:
        if r['goal']=='bb' and r['voice']=='self' and r['rule']=='scale':print(*r.values())
if __name__=='__main__':main()
