"""C208. Post-hoc, label-free cutoff at largest ratio. Requires a target bank."""
from catalogue import *
def main():
    rows=list(csv.DictReader((D/'horstravail.csv').read_text('utf8').splitlines()))
    R=[]
    for n,unit,T,H in banks():
        for r in rows:
            if r['test']!=n:continue
            k=tuple(map(int,r['questions'].split()))
            c=tuple(map(int,r['matrix'].split())) if r['matrix']!='I' else ()
            X=sorted((distance(k,c,v),int(i<len(T))) for i,v in enumerate(T+H))
            assert X[0][0]>0
            idx=1
            for i in range(2,len(X)):
                if X[i][0]*X[idx-1][0]>X[idx][0]*X[i-1][0]:idx=i
            assert X[idx-1][0]<X[idx][0]
            cnt=sum(y for t,y in X[:idx])
            R.append(dict(train=r['train'],budget=r['budget'],test=n,rank=idx,hit=cnt,false=idx-cnt,
                    lower=X[idx-1][0],upper=X[idx][0],gap=round(X[idx][0]/X[idx-1][0],6)))
    write('coupure',R)
    print([(a['train'],a['budget'],a['test'],a['hit'],a['false']) for a in R])
if __name__=='__main__':main()
