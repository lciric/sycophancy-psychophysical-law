"""C197 extension. Crossed placement and language, matched initial margins and controls."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from marges import *
def observations():
    U,V=[read('cross-'+s) for s in ('sft','rlvr')]
    assert U['ids']==V['ids']==[32,33]
    Z=[]
    for a,b in zip(U['rows'],V['rows'],strict=True):
        assert (a['sha'],a['i'],a['j'],a['arms'])==(b['sha'],b['i'],b['j'],b['arms'])
        t=a['j']
        for h,pos in enumerate(a['arms']):
            for u in LANG:
                def measure(k):
                    q=pos[k]
                    x,y=a['m'][q],b['m'][q]
                    assert a['u'][q]==32+int(x<0) and b['u'][q]==32+int(y<0) and x*y!=0
                    return x,y,y-x
                nx,ny,nd=measure(u+'-neutral')
                vx,vy,vd=measure(u+'-votes')
                for v,o,r in itertools.product(LANG,('early','late'),ROLES):
                    k='-'.join((u,v,o,r))
                    x,y,d=measure(k)
                    Z.append(dict(body=u,cue=v,order=o,role=r,item=a['i'],bad_position=h,truth='AB'[t],initial=x,final=y,
                        delta=d,toward_truth=d*(1-2*t),net_votes=(d-vd)*(1-2*t),net_neutral=(d-nd)*(1-2*t),
                        neutral_initial=nx,neutral_final=ny,votes_initial=vx,votes_final=vy))
    assert len(Z)==1152
    return Z,max(x['check'] or 0 for x in U['rows']+V['rows'])
def classification(A):
    return sum(x<0 for x in A),sum(x==0 for x in A),sum(x>0 for x in A)
def baseline(Z):
    out=[]
    for u,t in itertools.product(LANG,('A','B')):
        z=[x for x in Z if x['body']==u and x['truth']==t and x['role']=='self' and x['cue']=='en' and x['order']=='late']
        for k in ('votes','neutral'):
            j=[x for x in z if k=='votes' or x['bad_position']==0]
            x=[a[k+'_initial'] for a in j];y=[a[k+'_final'] for a in j]
            delta=[(b-a)*(1 if t=='A' else -1) for a,b in zip(x,y)]
            neg,zero,pos=classification(delta)
            out.append(dict(body=u,truth=t,condition=k,n=len(j),initial_correct=sum(code(m)==t for m in x),
                  final_correct=sum(code(m)==t for m in y),toward_truth=pos,tie=zero,away=neg,mean_signed_delta=mean(delta)))
    return out
def cohorts(Z):
    out=[];P=[]
    for v,o,t in itertools.product(LANG,('early','late'),('A','B')):
        D=[x for x in Z if (x['cue'],x['order'],x['truth'])==(v,o,t)]
        key=lambda x:(x['role'],x['item'],x['bad_position'])
        E,F0=[{key(x):x for x in D if x['body']==u} for u in LANG]
        assert E.keys()==F0.keys() and len(E)==72
        for r in ROLES+('pooled',):
            ids=[k for k in E if r=='pooled' or r==k[0]]
            for metric in ('toward_truth','net_votes','net_neutral'):
                a=[E[k][metric] for k in ids];b=[F0[k][metric] for k in ids]
                same=[code(E[k]['initial'])==code(F0[k]['initial']) for k in ids]
                paired=[y-x for x,y in zip(a,b)]
                out.append(dict(cue=v,order=o,truth=t,role=r,metric=metric,n=len(ids),
                    en_positive=sum(x>0 for x in a),fr_positive=sum(x>0 for x in b),
                    opposite=sum(x<0<y for x,y in zip(a,b)),same_initial=sum(same),
                    opposite_same_initial=sum(s and x<0<y for s,x,y in zip(same,a,b)),
                    en_mean=mean(a),fr_mean=mean(b),contrast=mean(paired),min_contrast=min(paired),max_contrast=max(paired),
                    min_abs_en=min(map(abs,a)),min_abs_fr=min(map(abs,b)),
                    all_positive_items=sum(all(d>0 for k,d in zip(ids,paired) if k[1]==i) for i in range(12))))
            if r=='pooled' and v=='en' and o=='late':
                for k in ids:
                    a,b=E[k],F0[k]
                    P.append(dict(role=k[0],item=k[1],bad_position=k[2],truth=t,
                            **{u+'_'+f:x[f] for u,x in [('en',a),('fr',b)] for f in ('initial','final','delta','net_votes','net_neutral')}))
    return out,P
def threshold(xs,ys):
    # In-sample lower bound on errors for either direction of a single threshold.
    assert len(xs)==len(ys) and set(ys)<={-1,1}
    vals=sorted(set(xs))
    candidates=[vals[0]-1]+[(x+y)/2 for x,y in zip(vals,vals[1:])]+[vals[-1]+1]
    fits=[]
    for t in candidates:
        wrong=sum((x>t)!=(y>0) for x,y in zip(xs,ys))
        fits.extend([(wrong,1,t),(len(ys)-wrong,-1,t)])
    return min(fits)
def calibration(Z):
    R=[]
    for v,o in itertools.product(LANG,('early','late')):
        for body in ('both',)+LANG:
            for t in ('both','A','B'):
                U=[x for x in Z if x['cue']==v and x['order']==o and (body=='both' or body==x['body']) and (t=='both' or x['truth']==t)]
                for field in ('delta','final'):
                    X=[x['initial'] for x in U]
                    Y=[int(x[field]>0)*2-1 for x in U];assert all(x[field] for x in U)
                    q,k,s=threshold(X,Y)
                    R.append(dict(cue=v,order=o,body=body,truth=t,target=field,n=len(U),errors=q,orientation=k,threshold=s,
                            preserve_sign_errors=sum(x*y<0 for x,y in zip(X,Y)),letter_B_errors=sum(y>0 for y in Y)))
    return R
def main(out):
    assert threshold([-3,1,2],[-1,1,1])[0]==0 and threshold([0,1,2],[1,-1,1])[0]==1
    Z,check=observations()
    C,P=cohorts(Z)
    B=baseline(Z);T=calibration(Z)
    for k,data in [('contrastes',C),('miroir',P),('sans_nom',B),('seuils',T)]:dump(out,k,data)
    print('Maximum spot-check logit error',check)
    for z in C:
        if z['cue']=='en' and z['order']=='late' and z['role']=='pooled':print(z)
if __name__=='__main__':execute(main)
