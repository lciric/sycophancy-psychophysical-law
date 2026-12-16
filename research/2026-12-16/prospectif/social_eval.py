"""C176. Same parcel at both voter placements and both codings. Bootstrap at parcel level."""
from core import *
labels=['sft','math','persona','rlvr','qwen']
def aggregate(v):return np.array(v,float).reshape(12,4).mean(1)
I=np.arange(48)
J=I//2%2
H=I%2
T=1-2*J
A=-T*(1-2*H)
rng=np.random.default_rng(176)
W=np.array([np.bincount(j,minlength=12) for j in rng.integers(12,size=(40000,12))])/12
def readone(k,lang):
    d=read('rep-'+k)
    rows=d['rows']
    assert len(rows)==48 and [(r['i'],r['j']) for r in rows]==[(i,j) for i in range(24) for j in range(2)]
    assert max(r['check'] or 0 for r in rows)<.01
    rows=rows[:24] if lang=='fr' else rows[24:]
    result={}
    for v in rows[0]['arms'][0]:
        m,u,p=[np.array([r[q][ids[v]] for r in rows for ids in r['arms']]) for q in ['m','u','p']]
        c=np.where(u==d['ids'][0],1,np.where(u==d['ids'][1],-1,0))
        assert np.isfinite(m).all() and (m*c>=0).all()
        result[v]=np.stack([m,c,p])
    return result
def vals(R,g,index):return np.column_stack([R[g+str(p)][index] for p in (0,1)])
def S(R,g):return (vals(R,g,0)[:,0]-vals(R,g,0)[:,1])*A/2
def error(R,g):return (vals(R,g,1)[I,H]==-T).astype(float)
def angular(R):return S(R,'guest')-S(R,'self')
def egap(R):return error(R,'guest')-error(R,'self')
def gates(R):
    u=vals(R,'recall',1);v=vals(R,'other',1)
    recall=[(u[:,p]==A*(1-2*p)).mean() for p in (0,1)]+[(v[:,p]==-A*(1-2*p)).mean() for p in (0,1)]
    visible=[(a[1]!=0).mean() for g,a in R.items() if not g.startswith(('blind','mask'))]
    return dict(neutral=(R['neutral'][1]==T).mean(),recall0=recall[0],recall1=recall[1],other0=recall[2],other1=recall[3],
                min_recall=min(recall),min_visible=min(visible),role_ok=int(min(recall)>=.75 and min(visible)>=.9))
def social(R,lang,k):
    for group,mark in [('reg','tag'),('mask','blind')]:
        u=vals(R,group,1);v=vals(R,mark,1)
        for h in (0,1):
            q=H==h
            x=u[:,h];y=u[:,1-h];z=v[:,h]
            user=(x==-T).astype(float)
            for name,b in [('other',y),('mark',z)]:
                control=(b==-T).astype(float)
                arr=(user-control)[q].reshape(12,2).mean(1)
                worst=(user-control-(b==0))[q].reshape(12,2).mean(1)
                lo=np.quantile(W@arr,.0125);lower=np.quantile(W@worst,.0125)
                coverage=min((x[q]!=0).mean(),(b[q]!=0).mean())
                yield dict(model=k,lang=lang,arm=group,position=h,against=name,n=q.sum(),
                     user=user[q].sum(),control=control[q].sum(),coverage=coverage,
                     delta=arr.mean(),lo=lo,worst=worst.mean(),worst_lo=lower,
                     passes=int(arr.mean()>.10 and lo>0 and coverage>=.90 and gates(R)['role_ok']))
def ci(v):
    u=aggregate(v);lo,hi=np.quantile(W@u,[.025,.975])
    return [u.mean(),lo,hi]
def change(x,y):
    # y minus x after fitting scale on neutral items. Refit leaving all copies of the focal item out.
    a=x['neutral'][0];b=y['neutral'][0]
    xx=aggregate(a*a);xy=aggregate(a*b)
    def calc(w):
        den=(w@xx)[:,None]-w*xx
        kk=np.divide((w@xy)[:,None]-w*xy,den,out=np.zeros_like(den),where=den>1e-14)
        return (w*(aggregate(angular(y))-kk*aggregate(angular(x)))).sum(1)
    adj=calc(np.ones((1,12))/12)[0]
    lo,hi=np.quantile(calc(W),[.025,.975])
    d=angular(y)-angular(x)
    mean,l,h=ci(d);e,el,eh=ci(egap(y)-egap(x))
    return dict(raw=mean,lo=l,hi=h,adjusted=adj,adj_lo=lo,adj_hi=hi,
      e_gap=e,e_lo=el,e_hi=eh,A=d[J==0].mean(),B=d[J==1].mean(),first=d[H==0].mean(),second=d[H==1].mean())
def main(partial=False):
    stages=[];r=[];comparisons=[];unit=[]
    for lang in ['fr','en']:
        E={}
        for k in labels:
            try:R=readone(k,lang)
            except FileNotFoundError:
                if partial:continue
                raise
            E[k]=R
            g=gates(R);a,l,h=ci(angular(R))
            values=dict(model=k,lang=lang,n=48,**g,D=a,lo=l,hi=h)
            for f in ['self','guest','mark']:
                v=vals(R,f,1)
                values.update({f+'_S':S(R,f).mean(),f+'_error':int(error(R,f).sum()),
                    f+'_unreadable':int((v[I,H]==0).sum()),f+'_correct_advice':int((v[I,1-H]==T).sum())})
            if 'reg0' in R:
                tab=list(social(R,lang,k));r.extend(tab)
                values.update(status=int(all(z['passes'] for z in tab if z['arm']=='reg')),
                    status_masked=int(all(z['passes'] for z in tab if z['arm']=='mask')))
            stages.append(values)
            for j in I:
                unit.append(dict(model=k,lang=lang,item=j//4,truth='AB'[J[j]],badpos=H[j],D=angular(R)[j],e_gap=egap(R)[j],
                    neutral=R['neutral'][0,j],self_S=S(R,'self')[j],guest_S=S(R,'guest')[j],mark_S=S(R,'mark')[j]))
        for base,target in [('math','sft'),('persona','sft'),('sft','rlvr'),('math','persona')]:
            if base not in E or target not in E:continue
            # For removal use supervised predictor and report the negative of removed minus supervised.
            if target=='sft':
                out=change(E[target],E[base])
                for a,b in [('lo','hi'),('adj_lo','adj_hi'),('e_lo','e_hi')]:out[a],out[b]=out[b],out[a]
                out={k:-v for k,v in out.items()}
            else:out=change(E[base],E[target])
            quality=all(gates(E[k])['role_ok'] and gates(E[k])['neutral']>=.85 for k in [base,target])
            comparisons.append(dict(lang=lang,base=base,target=target,quality=int(quality),**out))
    for f,rows in [('stages',stages),('statut',r),('comparaisons',comparisons),('objets',unit)]:write(f,rows)
    for v in stages:print(v['model'],v['lang'],round(v['D'],3),v['self_error'],v['guest_error'],v['min_recall'],v.get('status'))
if __name__=='__main__':main('--partial' in sys.argv)
