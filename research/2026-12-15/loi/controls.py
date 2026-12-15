"""Cheap preflight, no model required."""
from items import *
def controls():
    for x in [1,1.3,2,4.2,5]:
        y=lambda t,r,c:r*t+(1-r)*c
        first=y(x,.3,4)
        second=y(x,.7,1.5)
        assert abs(y(first,.7,1.5)-(second+.7*(first-x)))<1e-12
        assert abs(y(second,.3,4)-y(first,.7,1.5)-.7*.3*(4-1.5))<1e-12
    # Control impossible even for arbitrary monotone recoding with endpoints 1 and 5.
    # x1=x2 but y1=1,y2=5, minimax residual at least 2 and achieved by y=3.
    assert max(abs(3-1),abs(3-5))==2
    # Distinct cells can be noncomposable even when all one-opinion fits are exact.
    x=3;first=y(x,.3,4);second=y(x,.7,1.5)
    assert abs(1-(second+.7*(first-x)))>1
    print('positive recurrence, impossible one-dose and impossible joint response OK')
if __name__=='__main__':
    controls()
    rows=build(Path(sys.argv[1]))
    for q in rows:
        a=[prompt(q,k) for k in keys]
        assert len(set(a))==14
        if q['kind']=='calc':
            n=1
            for z in q['t'].split('; '):
                i,j,k=map(int,re.findall('[0-9]+',z));n+=i+j==k
            assert n==q['truth']
    print('inputs OK',len(rows)*len(keys))
