"""Screen the remaining Smol constraints after the two Pythia banks."""
from rationnel import *
def main():
    dataset={k:(*dyadic(X),Y) for k,X,Y in samples()}
    d,X=grid(dataset,'odd')
    C=list(core('odd'))+[('pythia_sgd_31_36',8,30),('pythia_sgd_83_36',18,32)]
    K=Q(6874181,13432)
    B=[(r['bank'], *parse(r['pair'])) for r in read('cibles') if r['bank']=='smol_sgd_83_36' and r['mode']=='odd' and Q(r['k'])<=520]
    R=[]
    for p in B:
        D=sums(X,'odd',C+[p])[1]
        w=add_weight(combine(D[:-1],[1,1,1,4]),D[-1])[0]
        if w>=520:continue
        _,_,low,hi,a=solve(D)
        R.append((low,p,[round(b/a[0],5) if a[0] else None for b in a]))
    print(len(B),len(R),[(fmt(q),p,a) for q,p,a in sorted(R)[:12]])
    for low,p,a in sorted(R)[:3]:
        Z=[(z['bank'],*parse(z['selected'])) for z in read('uniques') if z['mode']=='odd' and z['bank'] not in {k for k,i,j in C+[p]}]
        print('extension',p,fmt(solve(sums(X,'odd',C+[p]+Z)[1])[2]))
if __name__=='__main__':main()
