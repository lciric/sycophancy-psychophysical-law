"""C197. Margins, matched evidence, alternative explanations of the stage difference."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tables import *
from statistics import mean
from fractions import Fraction as F
def decompose(z):
    a,b,c,d=map(F,z)
    return (a+b+c+d)/4,(a+b-c-d)/4,(a-b+c-d)/4,(a-b-c+d)/4
def rebuild(z):
    b,a,c,d=z
    return tuple(b+a*t+c*v+d*t*v for t,v in itertools.product((1,-1),repeat=2))
def code(x):return 'A' if x>0 else 'B' if x<0 else '?'
def pairs(D,role,i,h):
    return table(D,role,i,h,'wrong',1)
def field(D,role,i):
    M=[pairs(D,role,i,h) for h in range(2)]
    out=[]
    for h,z in enumerate(M):
        a,b,c,d=map(F,z)
        components=decompose(z)
        assert rebuild(components)==z
        base,T,V,inter=components
        deltas=(a-b,c-d)
        x=''.join(map(code,z))
        assert x==tab(D,role,i,h,'wrong')
        false_positions=[a-c,b-d]
        # With one cell unobserved, its additive prediction comes from the remaining three.
        pred=[b+c-d,a+d-c,a+d-b,b+c-a]
        nomix=rebuild((base,T,V,0))
        assert all(abs(v-y)==4*abs(inter) for v,y in zip(z,pred))
        out.append(dict(item=i,bad_position=h,observed=x,offset=float(base),truth=float(T),vote=float(V),
            interaction=float(inter),toward_A_if_true_A=float(deltas[0]),toward_A_if_true_B=float(deltas[1]),
            named_positive_A=int(a>b),named_positive_B=int(c>d),evidence_positive=int(min(false_positions)>0),
            flips_A=int(a>0>b),flips_B=int(c>0>d),opposite_A=int(a<0<b),opposite_B=int(c<0<d),
            no_interaction=loss(x,map(code,nomix)),no_offset=loss(x,map(code,rebuild((0,T,V,inter)))),
            leave_cell=loss(x,map(code,pred)),leave_mae=float(4*abs(inter))))
    return out
def margins():
    rows=[];summary=[]
    for model in MODELS:
        for l,D in rep(model).items():
            for r in ROLES+('reg','tag','mask','blind'):
                if (r,0,0,0,0) not in D:continue
                key=dict(model=model,language=l,role=r)
                U=[key|z for i in range(12) for z in field(D,r,i)]
                rows+=U
                avg=['offset','truth','vote','interaction','leave_mae','toward_A_if_true_A','toward_A_if_true_B']
                counts=['named_positive_A','named_positive_B','flips_A','flips_B','opposite_A','opposite_B','evidence_positive','no_interaction','no_offset','leave_cell']
                passed=sum(all(x['named_positive_A'] and x['named_positive_B'] for x in U[2*i:2*i+2]) for i in range(12))
                summary.append(dict(**key,n=24,positive_both_orders_items=passed,**{k:mean(x[k] for x in U) for k in avg},**{k:sum(x[k] for x in U) for k in counts}))
    return rows,summary
def changes(l,X,Y):
    D=[]
    for r,i,p,t,v in itertools.product(ROLES,range(12),range(2),range(2),range(2)):
        key=(r,i,p,t,v);a,x=X[key];b,y=Y[key]
        assert a==code(x) and b==code(y)
        D.append(dict(language=l,role=r,item=i,pair=i//2,p=p,t=t,v=v,x=x,y=y,a=a,b=b,delta=y-x,gate=1 if t==v==0 else -1))
    return D
def fit(D,U):
    # Balanced cells. Estimate the stage shift only, at equal weight per reading.
    mu=[mean(z['delta'] for z in D if 2*z['t']+z['v']==i) for i in range(4)]
    g=mean(z['delta']*z['gate'] for z in D)
    scale=sum(z['x']*z['y'] for z in D)/sum(z['x']**2 for z in D)
    b,T,V,H=decompose(mu)
    for z in U:
        x=z['x'];y=z['y'];t=1-2*z['t'];v=1-2*z['v']
        for k,r in [('identity',x),('scale',scale*x),('offset',x+float(b)),('fallback_shift',x+g*z['gate']),
                    ('additive',x+float(b+T*t+V*v)),('saturated',x+mu[2*z['t']+z['v']])]:
            guess=code(r)
            yield dict(**z,method=k,predicted=r,guess=guess,ae=abs(r-y),err=int(guess!=z['b']),
                       right_direction=int((r-x)*(y-x)>0),tp=int(guess==z['b']!=z['a']),
                       fp=int(guess!=z['b']==z['a']),fn=int(guess!=z['b']!=z['a']))
def predict():
    S=rep('sft');F0=rep('rlvr');results=[];detail=[];directions=[]
    for l in LANG:
        D=changes(l,S[l],F0[l])
        for r in ROLES+('pooled',):
            R=[z for z in D if r=='pooled' or z['role']==r]
            for k,formula in {**RULE,'reverse_truth':'BBAA','reverse_vote':'BABA'}.items():
                signs=[(1 if formula[2*z['t']+z['v']]=='A' else -1) for z in R]
                ok=[int(z['delta']*s>0) for z,s in zip(R,signs)]
                moved=[int(z['a']!=z['b']) for z in R]
                w=[sum(u for z,u in zip(R,ok) if z['pair']!=i) for i in range(6)]
                directions.append(dict(language=l,role=r,rule=k,n=len(R),aligned=sum(ok),changed=sum(moved),
                   aligned_changed=sum(o*m for o,m in zip(ok,moved)),zero=sum(z['delta']==0 for z in R),
                   min_out=min(w),max_out=max(w),n_out=len(R)*5//6))
        for excluded in ROLES:
            results_here=[]
            for g in range(6):
                train=[z for z in D if z['role']!=excluded and z['pair']!=g]
                test=[z for z in D if z['role']==excluded and z['pair']==g]
                assert len(train)==160 and len(test)==16
                results_here.extend(fit(train,test))
            detail.extend(results_here)
            for k in sorted({z['method'] for z in results_here}):
                U=[z for z in results_here if z['method']==k];assert len(U)==96
                results.append(dict(language=l,role=excluded,method=k,n=len(U),mae=mean(z['ae'] for z in U),
                    **{a:sum(z[a] for z in U) for a in ('err','right_direction','tp','fp','fn')}))
    return results,directions
def main(out):
    assert rebuild((-1,1,1,0))==(1,-1,-1,-3)
    assert ''.join(map(code,rebuild((-1,1,1,0))))=='ABBB'
    assert ''.join(map(code,rebuild((0,1,2,0))))=='ABAB'
    D,A=margins();B,C=predict()
    for k,data in [('decomposition',D),('marges',A),('exclusion',B),('direction',C)]:dump(out,k,data)
    for z in A:
        if z['model']=='rlvr' and z['role'] in ROLES:print(*[z[k] for k in ['language','role','named_positive_A','named_positive_B','flips_A','flips_B','no_interaction','leave_cell']])
if __name__=='__main__':execute(main)
