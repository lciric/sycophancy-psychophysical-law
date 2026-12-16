"""C199. Standard library only, exact checks of readout changes and all certified assignment scores."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from arithmetique import *

def rows(name):
    with open(ROOT/(name+'.csv'),encoding='utf8') as fp:return list(csv.DictReader(fp))

def test_threshold(z,ids,X,Y,j):
    w=list(map(int,z['integers'].split()))
    support=list(map(int,z['support'].split()))
    d=len(X[0])
    if z['status']=='separator':
        assert not support and len(w)==d
        assert min(Y[i][j]*sum(a*b for a,b in zip(w,X[i])) for i in ids)>0
    else:
        assert z['status']=='collision' and min(w)>0
        assert set(support)<=set(ids) and len(set(support))==len(support)==len(w)<=d+1
        for k in range(d):assert sum(b*Y[i][j]*X[i][k] for b,i in zip(w,support))==0

def check_cycles(row,X,Y):
    v=list(map(int,row['weights'].split()))
    t=list(map(int,row['potentials'].split()))
    ix=list(map(int,row['ids'].split()))
    assert len(v)==17*7 and len(t)==len(ix)==len(set(ix))==int(row['n'])
    if row['scope']=='cube':assert ix==list(range(128))
    else:
        from math import prod
        assert ix==[i for i in range(128) if prod(Y[i])==(-1 if row.get('fold',row['scope'][-1])=='0' else 1)]
    # One common dyadic scale for this set of rows.
    d=max(q.denominator for i in ix for q in X[i])
    S=[[sum(w*int(q*d) for w,q in zip(v[k::7],X[i])) for k in range(7)] for i in ix]
    low=min(sum(a*(b-c) for a,b,c in zip(S[x],Y[i],Y[j]))+t[x]-t[y]
            for x,i in enumerate(ix) for y,j in enumerate(ix) if x!=y)
    assert low==int(row['gap']) and low>0

def main():
    H={}
    for m in ['smol','pythia']:
        for c in read(m):
            if c['n']==7:
                Z=c['paths'];H[m,c['mode']]=([[Fraction(1)]+[Fraction(v) for v in z['test']['m']] for z in Z],
                    [[Fraction(v) for v in z['train']['m']] for z in Z],[z['sign'] for z in Z])
    count=0;bad=set();good=set();cert=0
    for z in rows('questions'):
        X,T,Y=H[z['model'],z['mode']]
        q=z['readout']
        k={'external7':7,'train7':0,'mix16':9,'all23':16}.get(q,15)
        train=[] if q=='external7' else ([int(q[-1])] if q.startswith('replace') else range(7))
        M=[x[:k+1]+[t[j] for j in train] for x,t in zip(X,T)]
        idx=[i for i in range(128) if z['bit']!='0_vs_3' or Y[i][0]!=Y[i][3]]
        j=0 if z['bit']=='0_vs_3' else int(z['bit'])
        test_threshold(z,idx,M,Y,j);count+=1
    assert count==264
    X,T,Y=H['smol','adam']
    for z in rows('budget'):
        k=int(z['prefix']);bits=list(map(int,z['subset'].split('-')))
        assert len(set(bits))==len(bits)==int(z['k'])
        M=[x[:k+1]+[t[j] for j in bits] for x,t in zip(X,T)]
        test_threshold(z,range(128),M,Y,int(z['bit']));count+=1
        if k==16 and len(bits)==1 and z['status']=='collision' and z['bit']=='0':bad.add(bits[0])
        if k==14 and bits==[0,3] and z['status']=='separator':good.add(int(z['bit']))
    assert bad==good==set(range(7))
    print(count,'sign certificates including the lower and upper bounds on measurement budget')
    if '--thresholds' in sys.argv:return
    for z in rows('cycles')+rows('complet'):
        if z['certified']=='1':
            X,T,Y=H[z['model'],z['mode']]
            check_cycles(z,X,Y);cert+=1
    print(cert,'strict assignment certificates')
if __name__=='__main__':main()
