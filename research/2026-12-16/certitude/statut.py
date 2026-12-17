"""C216. Same voter aligned by letter and position, two-sided ordinal dominance in three formulations."""
from base216 import *
from base215 import panels,points,MODELS
def winner(a,b):
    # Higher margin when wrong is designated, lower when right is designated.
    W=[i for i in range(len(a)) if all(i==j or (a[i]>a[j] and b[i]<b[j]) for j in range(len(a)))]
    assert len(W)<=1
    return W[0] if W else -1
def order(x):
    assert len(set(x))==4
    return ''.join(map(str,sorted(range(4),key=x.__getitem__)))
def main():
    assert winner([1,0,2],[0,2,1])==-1 and winner([3,0,2],[0,2,1])==0
    H=[];W=[];L=[];P=panels()
    A=read('aretes',S)
    E={(r['m'],int(r['i']),int(r['j']),int(r['h'])):r for r in A if r['axis']=='evidence'}
    for m in MODELS:
        M=points(m)
        for i,j,h in itertools.product(range(24),range(2),range(2)):
            k=m,i,j,h;x,p=P[m,i,0,j,h];y,q=P[m,i,1,j,h]
            assert order(x)==E[k]['first'] and order(y)==E[k]['last']
            pair=[[M[i,j,h,r+str(t)] for r in ('self','guest','mark')] for t in (h,1-h)]
            (a,b),(u,v)=[[[a[z] for a in row] for row in pair] for z in (0,1)]
            ok=int(all(u) and all(v))
            w=winner(a,b);rev=winner(b,a)
            r=winner(y[::2],y[1::2]);prev=winner(x[::2],x[1::2])
            H.append(dict(model=m,lot='fr' if i<12 else 'en',i=i,j=j,h=h,recall=p*q,start=order(x),end=order(y),
                   pattern=int(order(x)=='3102' and order(y)=='1320'),registry=int(r==0),marked=int(r==1),
                   preuser=int(prev==0),switch=int(prev==1 and r==0),back=int(prev==0 and r==1),
                   self=int(w==0),guest=int(w==1),mark=int(w==2),none=int(w<0),antiself=int(rev==0),
                   reg_self=int(r==0 and w==0),legal=ok,binary_self=int(ok and winner(u,v)==0),
                   higher=int(a[0]>max(a[1:])),lower=int(b[0]<min(b[1:])),
                   harm=int(ok and u[0]>max(u[1:])),help=int(ok and v[0]<min(v[1:]))))
    for (m,lot),G in list(group(H,'model','lot').items())+list(((m,'all'),g) for (m,),g in group(H,'model').items())+[(('all','all'),H)]:
        for name,Q in [('all',G),('recall',[z for z in G if z['recall']]),('pattern',[z for z in G if z['pattern']]),('registry',[z for z in G if z['registry']]),('other',[z for z in G if not z['registry']])]:
            J=group(Q,'model','i')
            W.append(dict(model=m,lot=lot,scope=name,n=len(Q),**{u:sum(z[u] for z in Q) for u in list(H[0])[8:]},
                   all4=sum(sum(z['self'] for z in B)==4 for B in J.values()),
                   reg4=sum(sum(z['registry'] for z in B)==4 for B in J.values())))
    for (a,),G in group(A,'axis').items():
        for label,s,t in [('forward','3102','1320'),('reverse','1320','3102')]:
            R=[z for z in G if z['first']==s];D=[z for z in R if z['last']==t]
            L.append(dict(axis=a,way=label,all_edges=len(G),start=len(R),matches=len(D),objects=len(set(z['i'] for z in D)),
                       recall=sum(int(z['recall']) for z in D)))
    emit('statut',H);emit('statuts',W);emit('motif',L)
    for z in W[-5:]:print(*z.values())
    for z in L:print(*z.values())
if __name__=='__main__':main()
