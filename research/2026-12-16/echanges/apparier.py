"""Audit the ability to match two versions by rank fingerprints without naming the speaker."""
from seuils import *
def distance(x,y):
    return sum(int((a-c)*(b-d)<0) for (a,b),(c,d) in itertools.combinations(zip(x,y),2))
def main():
    H=[]
    for bank,U in raw().items():
        block=4 if bank=='cards' else 2
        n=4 if bank=='cards' else 6
        for a,b in [('P','M'),('P','F'),('M','F')]:
            for label,arms in [('full',range(7)),('no_user',[1,2,4,5,6]),('no_guest',[0,2,3,5,6]),('no_mark',[0,1,3,4,6]),
                               ('votes',[0,1,2,3,4,5]),('wrong',[0,1,2]),('right',[3,4,5])]:
                for v in ['ranks','decisions']:
                    W=Counter()
                    for (i,h,j),t in U.items():
                        for z in range(n):
                            r=U[i%block+z*block,h,j]
                            u=[t[a][int(v=='ranks')][k] for k in arms]
                            w=[r[b][int(v=='ranks')][k] for k in arms]
                            W[i//block,z]+=distance(u,w) if v=='ranks' else sum(x!=y for x,y in zip(u,w))
                    L=[sum(W[i,j] for i,j in enumerate(perm)) for perm in permutations(range(n))]
                    H.append(dict(bank=bank,a=a,b=b,subset=label,criterion=v,n=len(L),id=L[0],best=min(L),no_more=sum(x<=L[0] for x in L),
                            ties=L.count(L[0]),gap=min(L[1:])-L[0]))
                    if a+b=='PM' and label in ('no_user','full'):print(bank,label,v,H[-1]['no_more'],H[-1]['gap'])
    write('apparier',H)
if __name__=='__main__':main()
