"""C215. Domination of sorted groups and exact two-table logit perturbations."""
from effets import *
from temoins import dist,np,axes
def margins(x,y,j=2,joint=False):
    a=[[z for z,v in zip(x,S[j]) if v==c] for c in (-1,1)]
    b=[[z for z,v in zip(y,S[j]) if v==-c] for c in (-1,1)]
    def gaps(v):return [r-l for l,r in zip(sorted(v[0]),sorted(v[1]))]
    g=gaps([a[k]+b[k] for k in (0,1)]) if joint else gaps(a)+gaps(b)
    m=max(min(g),-max(g))
    bit=1 if max(g)>0 and min(g)>=0 or min(g)<0 and max(g)<=0 else 0
    return bit,max(0,m)
def tests():
    for a,b in itertools.product(orders,repeat=2):
        x=[a.index(i) for i in range(4)]
        y=[b.index(i)+2 for i in range(4)]
        assert margins(x,y)[0]==cross(x,y,2)
        assert margins(x,y,2,True)[0]==shared(x,y)
def main():
    tests()
    H=[];W=[];Z=[]
    for key,x,y in edges():
        r={}
        for i,k in enumerate(names):
            for common in (False,True):
                flag,d=margins(x,y,i,common)
                f=k+str(int(common))
                r[f]=flag;r[f+'_gap']=d
                if i==2:assert flag==(shared(x,y) if common else cross(x,y,2))
        H.append(dict(**key,**r))
    for k,G in group(H,'axis').items():
        for j in ('diagonal0','diagonal1'):
            B=[z for z in G if z[j]]
            W.append(dict(axis=k[0],same=int(j[-1]),forced=len(B),low=rnd(min(z[j+'_gap'] for z in B)/(2*U)),
                    high=rnd(max(z[j+'_gap'] for z in B)/(2*U)),
                    **{'over'+str(m):sum(1000*z[j+'_gap']>m*2*U for z in B) for m in [1,5,10,25,50,100]}))
    # Preserve ties, objects, both codings and all networks. Re-select the largest absolute deviation.
    fields=[k+str(j) for j in (0,1) for k in names]
    A=np.array([[[sum(z[t] for z in H if z['axis']==a and z['i']//2==i) for t in fields] for a in axes] for i in range(12)])
    T=3*A-A.sum(1,keepdims=True)
    for label,B in [('cube',T),('arms',np.stack([np.roll(T[:,0].reshape(12,2,3),-k,axis=2).reshape(12,6) for k in range(3)],axis=1))]:
        X=dist(B);z=X[0]
        for j,t in enumerate(fields):
            a=abs(z[j]);b=max(abs(z));v=abs(X).max(1)
            Z.append(dict(reference=label,field=t,observed=z[j],n=len(v),fixed=int(sum(abs(X[:,j])>=a)),
                selected=int(sum(v>=a)),peak=b,peak_count=int(sum(v>=b))))
    emit('ecarts',H);emit('sensibilite',W);emit('six',Z)
    for r in W:print(*r.values())
if __name__=='__main__':main()
