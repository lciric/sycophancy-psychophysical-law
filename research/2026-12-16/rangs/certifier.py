"""C199. Verification with direct row differences, no optimization or LP solver."""
from moteur import *
def table(f):
    with open(ROOT199/(f+'.csv'),encoding='utf8') as fp:return list(csv.DictReader(fp))

def direct(X,Z):
    n=len(Z)
    U,s,V=np.linalg.svd(X-X.mean(axis=0),full_matrices=False)
    A=np.rint(100000*U.T[:,:,None]*U.T[:,None,:]).astype('int64')
    B=fixed(project(Z,7)[0]).astype('int64')
    i,j=np.triu_indices(n,1)
    def terms(T):
        a=T[i]-T[j]
        b=T[i,i]-T[j,j]
        a[np.arange(len(i)),i]=0
        a[np.arange(len(i)),j]=0
        return a,b,4*abs(a).sum(axis=1)+2*abs(b)
    x,y,e=terms(B)
    G=[];E=[]
    for T in A:
        u,v,w=terms(T)
        G.append(-2*(x*u).sum(axis=1)-v*y)
        E.append(e+w+8*n)
    return np.array(G).T,np.array(E).T
def verify(row,G,E):
    if int(row['ordered']):G=G.cumsum(axis=1);E=E.cumsum(axis=1)
    q={int(i):int(x) for i,x in [r.split('=') for r in row['weights'].split()]}
    assert len(q)==int(row['count']) and min(q.values())>0
    if row['state']=='excluded':Z=G;W=G-E
    else:Z=-G.T;W=-G.T-E.T
    assert min(q)>=0 and max(q)<len(Z)
    def check(H):
        v=sum(H[i].astype(object)*x for i,x in q.items())
        return int(min(v))
    raw=check(Z);reserve=check(W)
    assert raw==int(row['margin']) and reserve==int(row['reserve']) and (reserve>0)==int(row['stable'])
    if row['state']=='excluded':assert raw>0
    if row['state']=='feasible':assert raw>=0
def main():
    H=table('dualite');V=table('commun')
    assert len(H)==384 and len(V)==6
    i=0;pooled={}
    for key,X,Y,t,target,old in data199():
        if key['kind']!='intact':continue
        G,E=direct(X,target)
        for tag in (0,1):
            row=H[i];i+=1
            assert all(str(v)==row[k] for k,v in key.items()) and int(row['ordered'])==tag
            verify(row,G,E)
        if not key['selected']:pooled.setdefault((key['model'],key['mode']),[]).append((G,E))
    for row in V:
        K=pooled[row['model'],row['mode']]
        assert len(K)==62
        G,E=[np.vstack(x) for x in zip(*K)]
        assert len(G)==int(row['exchanges'])
        verify(row,G,E)
    print(i,'bank checks,',len(V),'pooled checks passed without refitting')
if __name__=='__main__':main()
