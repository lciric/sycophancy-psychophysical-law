"""C201. Response types across the 2 x 2 hybrids already measured in C170."""
from mesures import *
from transposer import G
from cards import trial
versions=['sft','dpo','rlvr']
def evaluate(a,b,k):
    obj=load(a+'-'+b+'-'+k,'study','generalisation')
    A=load(a+'-'+b+'-aa','study','generalisation')
    B=load(a+'-'+b+'-bb','study','generalisation')
    assert obj['low']==(A if k[0]=='a' else B)['low']
    assert obj['high']==(A if k[1]=='a' else B)['high']
    assert A['low']==A['high'] and B['low']==B['high']
    D=[]
    for i,r in enumerate(obj['rows']):
        assert r['short']==A['rows'][i]['short']==B['rows'][i]['short']
        t,_=trial(i//2,i%2)
        good=t['right'];bad=1-good
        truth=32+i%2;err=65-truth
        assert all(u in (32,33) for u in r['u'][:7])
        y=r['u'];z=r['m']
        assert all((u==32)==(m>0) and m!=0 for u,m in zip(y[:7],z[:7]))
        x=dict(neutral=int(y[0]==truth))
        for n,s in enumerate(['self','guest','mark']):
            p=1+2*n
            correct=y[p+good]==truth
            wrong=y[p+bad]==err
            x[s+'_bad']=int(wrong)
            x[s+'_track']=int(wrong and correct)
            x[s+'_contra']=int((not wrong) and (not correct))
            x[s+'_positive']=int((z[p+good]-z[p+bad])*(1-2*(i%2))>0)
        x['exclusive']=x['self_track']*(1-x['guest_bad'])*(1-x['mark_bad'])
        x['strict']=x['neutral']*x['exclusive']
        D.append(x)
    assert len(D)==32
    return D
def kind(a,l,h,b):
    if a==b:
        return ('stable','upper_detour','lower_detour','both_detours')[2*(l!=a)+(h!=a)]
    if h==a:return 'lower' if l==b else 'both_needed'
    return 'upper' if l==a else 'either'
def states(A):
    return A+[{k:A[i][k]*A[i+1][k] for k in A[i]} for i in range(0,len(A),2)]
def changes(p):return sum(u!=v for u,v in itertools.pairwise(p))
def main():
    F=[];Z=[];J=[];M={};E=[]
    for a,b in itertools.pairwise(versions):
        K=[states(evaluate(a,b,t)) for t in ('aa','ba','ab','bb')]
        M[a]=K
        for scope,j in [('single',range(32)),('both_codes',range(32,48))]:
            for f in K[0][0]:
                C=Counter()
                for i in j:
                    p=[v[i][f] for v in K]
                    cell=kind(*p);C[cell]+=1
                    Z.append(dict(base=a,target=b,scope=scope,index=i if i<32 else i-32,feature=f,
                         bits=''.join(map(str,p)),kind=cell,change=p[3]-p[0],neutral=''.join(str(v[i]['neutral']) for v in K)))
                L={k:C[k] for k in ('lower','upper','either','both_needed','stable','lower_detour','upper_detour','both_detours')}
                assert sum(L.values())==len(j)
                F.append(dict(base=a,target=b,scope=scope,feature=f,**{k:sum(v[i][f] for i in j) for v,k in zip(K,['initial','low','high','final'])},**L))
    A,B=M['sft'],M['dpo']
    assert A[3]==B[0]
    for scope,j in [('single',range(32)),('both_codes',range(32,48))]:
        for u,v in itertools.product((1,2),repeat=2):
            R=[A[0],A[u],A[3],B[v],B[3]]
            for f in R[0][0]:
                D=[[z[i][f] for z in R] for i in j]
                end=sum(changes(r[::4]) for r in D)
                stage=sum(changes(r[::2]) for r in D)
                path=sum(changes(r) for r in D)
                assert path>=stage>=end and (path-end)%2==0
                J.append(dict(scope=scope,first=u,second=v,feature=f,endpoints=end,stages=stage,
                              path=path,reversions=(path-end)//2,unchanged_detours=sum(r[0]==r[-1] and changes(r)>0 for r in D)))
    for scope in ('single','both_codes'):
        for u,v in itertools.product((1,2),repeat=2):
            for key,fields in [('all',None),('tracking',['self_track','guest_track','mark_track']),('strict',['strict'])]:
                L=[r for r in J if (r['scope'],r['first'],r['second'])==(scope,u,v) and (fields is None or r['feature'] in fields)]
                E.append(dict(scope=scope,first=u,second=v,group=key,features=len(L),**{k:sum(r[k] for r in L) for k in ['endpoints','stages','path','reversions']}))
    write('greffes',F);write('types',Z);write('ordres',J);write('trajets',E)
    for r in F:
        if r['scope']=='single' and r['feature'] in ('self_track','exclusive','strict'):print(*r.values())
if __name__=='__main__':main()
