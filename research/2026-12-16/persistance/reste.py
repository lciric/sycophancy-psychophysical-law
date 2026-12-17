"""C209. Exact envelope over the gain, for fixed readouts and the full centered vector."""
from matrice import *
def main():
    H=list(csv.DictReader((D/'coefficients.csv').read_text('utf8').splitlines()))
    V=[];S=[]
    for (p,b),g in group(H,'position','omitted').items():
        assert [int(r['index']) for r in g]==[0,1,2]
        M=[[F(r[k]) for k in ('a','b','c')] for r in g]
        for metric,u,v in [('all',0,0),('guest',1,0),('mark',0,1),('mean',F(1,2),F(1,2)),('controls',-1,1)]:
            if metric=='all':
                a,h,c=[2*(x+z-y)/9 for x,y,z in M]
            else:a,h,c=[form(t,u,v) for t in M]
            if c>0:
                x=max(0,-h/c);t=a+2*x*h+c*x*x
                assert t<=a and (x==0 or t*c==a*c-h*h)
                lo=float(t)
            else:
                x='';lo='-inf'
                assert c<0
            V.append(dict(position=p,omitted=b,metric=metric,intercept=str(a),linear=str(2*h),quadratic=str(c),
                          determinant=str(a*c-h*h),positive_definite=int(c>0 and a*c>h*h),
                          optimal_gain=float(x) if x!='' else '',minimum=lo,at_one=float(a+2*h+c),
                          at_three=float(a+6*h+9*c)))
    for (p,k),g in group(V,'position','metric').items():
        r=g[0]
        assert r['omitted']=='-1'
        S.append(dict(position=p,metric=k,optimum=r['optimal_gain'],minimum=r['minimum'],at_one=r['at_one'],at_three=r['at_three'],
                      positive=r['positive_definite'],drop_positive=sum(v['positive_definite'] for v in g[1:]),
                      smallest=min(float(v['minimum']) for v in g[1:]),largest=max(float(v['minimum']) for v in g[1:])))
    print([x for x in S if x['metric']=='all'])
    write('enveloppe',S);write('rationnels',V)
if __name__=='__main__':main()
