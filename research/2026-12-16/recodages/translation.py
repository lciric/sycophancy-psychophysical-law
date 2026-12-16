"""C195. Post hoc calibration of decisions, with transfer to the earlier parcel bank."""
from pathlib import Path
import tempfile,hashlib,sys,json
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parent))
from contre import HERE,SRC,write
def pairs(tag):
    man={k:v for v,k in [x.split('  ',1) for x in (SRC/'SHA256SUMS').read_text('utf8').splitlines()]}
    def read(model):
        fn='mesures/'+tag+'-'+model+'.json';b=(SRC/fn).read_bytes()
        assert hashlib.sha256(b).hexdigest()==man[fn]
        return json.loads(b)
    U,V=read('sft'),read('rlvr')
    assert U['ids']==V['ids']==[32,33] and len(U['rows'])==len(V['rows'])==(24 if tag=='cross' else 48)
    seen=set()
    for a,b in zip(U['rows'],V['rows']):
        assert all(a[k]==b[k] for k in ('i','j','sha','arms'))
        i,j=a['i'],a['j']
        for h,arm in enumerate(a['arms']):
            for key,idx in arm.items():
                if (i,j,idx) in seen:
                    assert key.endswith('neutral')
                    continue
                seen.add((i,j,idx))
                x,y=F(a['m'][idx]),F(b['m'][idx])
                assert x*y and a['u'][idx]==32+(x<0) and b['u'][idx]==32+(y<0)
                if tag=='rep':
                    lang='fr' if i<12 else 'en'
                    kind='code' if i%2==0 else 'word'
                    if key=='neutral':key=lang+'-neutral'
                    else:key=lang+'-'+key[:-1]+('-wrong' if int(key[-1])==h else '-right')
                else:kind='code'
                yield (key,kind,i,j,h,x,y)
    assert len(seen)==(1488 if tag=='cross' else 1776)
def fit(rows):
    # subtract b from A minus B. A final B requires b > original margin.
    lo=max(x for *_,x,y in rows if y<0)
    hi=min(x for *_,x,y in rows if y>0)
    assert lo<hi
    return lo,hi,(lo+hi)/2
def report(tag,k,U,shift):
    n=len(U);identity=always=tp=fp=fn=opposite=0
    mae0=mae=F(0)
    for *_,x,y in U:
        z=x-shift;assert z
        change=x*y<0;pred=x*z<0
        identity+=change;always+=y>0
        tp+=change and pred;fp+=pred and not change;fn+=change and not pred
        mae0+=abs(x-y);mae+=abs(z-y);opposite+=(y>x)
    assert tp+fn==identity
    return dict(sample=tag,arm=k,n=n,subtract=shift,identity_errors=identity,constant_B_errors=always,
                shifted_errors=fp+fn,tp=tp,fp=fp,fn=fn,raw_mae=mae0/n,shifted_mae=mae/n,margins_increased=opposite)
def main(out):
    toy=[(0,-1),(1,1)]
    assert fit(toy)==(0,1,F(1,2))
    try:fit([(1,-1),(0,1)])
    except AssertionError:pass
    else:raise ValueError('incompatible control passed')
    C=list(pairs('cross'));R=list(pairs('rep'))
    train=[r for r in C if r[0] in ('en-en-late-guest','en-en-late-mark')]
    test=[r for r in C if r[0]=='en-en-late-self']
    assert len(train)==96 and len(test)==48
    lo,hi,b=fit(train)
    print('control interval, midpoint',float(lo),float(hi),float(b))
    # Same critical cap as the final model? Late decisions suffice only if the
    # early difference stays negative for every permitted set of row weights.
    from contre import read
    from plans import matrix
    q,t=read('qwen'),read('sft')
    for key in ('en-en-early-self','en-en-late-self'):
        t[key]={i:v-b for i,v in t[key].items()}
        assert all(t[key].values())
    assert matrix(q,t,'late')==matrix(q,read('rlvr'),'late')
    early=matrix(q,t,'early')
    assert sum(map(max,early))==-5 and sum(map(sum,early))==-41
    assert all(y<x for *_,x,y in train+test)
    res=[report('cross','controls',train,b)]
    for tag,X in [('cross',C),('rep',R)]:
        res.append(report(tag,'all',X,b))
        for key in sorted({r[0] for r in X}):
            Z=[r for r in X if r[0]==key]
            res.append(report(tag,key,Z,b))
            if tag=='rep' and key=='en-self-wrong':
                for kind in ('word','code'):
                    res.append(report(tag,key+'-'+kind,[r for r in Z if r[1]==kind],b))
    for p in range(6):
        T=[r for r in train if r[2]//2!=p]
        Z=[r for r in test if r[2]//2==p]
        assert len(T)==80 and len(Z)==8
        res.append(report('cross','omitted_pair_'+str(p),Z,fit(T)[2]))
    for z in res:
        if z['arm'] in ('controls','all','en-en-late-self','en-self-wrong','en-en-early-self') or z['arm'].startswith('omitted'):
            print(z['sample'],z['arm'],*[z[k] for k in ('n','identity_errors','constant_B_errors','shifted_errors','tp','fp','fn')])
    write('translation',res,out)
    details=[]
    for tag,X,k in [('cross',test,'en-en-late-self'),('rep',R,'en-self-wrong')]:
        for key,kind,i,j,h,x,y in X:
            if key!=k:continue
            details.append(dict(sample=tag,item=i,kind=kind,truth='AB'[j],bad_position=h,initial=x,observed=y,
                                predicted=x-b,changed=int(x*y<0),predicted_change=int(x*(x-b)<0)))
    write('transport',details,out)
if __name__=='__main__':
    if '--check' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            main(Path(td))
            for f in Path(td).glob('*.csv'):assert f.read_bytes()==(HERE/f.name).read_bytes()
    else:main(HERE)
