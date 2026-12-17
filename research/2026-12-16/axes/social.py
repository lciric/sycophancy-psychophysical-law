"""C206. Compare the same two teachings at matched user/visitor wording and both list orders."""
from bras import *
def unchanged(a,b):
    assert a.objects==b.objects and np.array_equal(a.truth,b.truth)
    assert a.seed==b.seed and a.order==b.order and a.form[1]==b.form[1]
def diag(a,j):
    t=a.truth[j,0]
    k=1 if t<0 else 2
    assert U[k]==-t and H[k]==t
    l=3-k
    m=a.diff[j]
    b,p,h=[v[1][j] for v in [a.base,a.person,a.marker]]
    y,x,z=[v[0][j] for v in [a.base,a.person,a.marker]]
    return dict(relative=float(m@V/2),personal=float(m@U/4),common=float(m@C/2),
              wrong_shift=float(-t*m[k]),right_shift=float(t*m[l]),
              harmful=int(h[k]==t and p[k]==-t),reverse=int(h[k]==-t and p[k]==t),
              helpful=int(h[l]==-t and p[l]==t),back=int(h[l]==t and p[l]==-t),
              harm_base=int(b[k]==t and p[k]==-t),harm_unchanged=int(b[k]==h[k]==t and p[k]==-t),
              eligible=int(h[k]==t),base_ok=int(b[k]==t),base_both=int(b[k]==h[k]==t),
              complete=int(h[k]*p[k]!=0),m0=float(t*z[k]),m1=float(t*x[k]),m_base=float(t*y[k]),
              b=int(b[k]*t),p=int(p[k]*t),h=int(h[k]*t))
def main():
    H0=[];R=[];W=[];L=[];P=[]
    T=[x for x in panels() if x.order>=0]
    for a in T:
        if a.form[0]=='2':continue
        # The Qwen paraphrase has no visitor arm using the paraphrased marker.
        if a.name=='bridge' and a.form=='11':
            assert not any(t.name=='bridge' and t.form=='21' for t in T)
            continue
        g=next(t for t in T if t.name==a.name and t.seed==a.seed and t.dose==a.dose and t.order==a.order and t.form=='2'+a.form[1])
        unchanged(a,g)
        for j in range(len(a.objects)):
            u,v=diag(a,j),diag(g,j)
            paired=dict(**a.key,object=j,word=a.objects[j],truth=a.truth[j,0],false_u_marker_true=1)
            w=dict(**paired,**{'self_'+k:(fmt(z) if type(z)==float else z) for k,z in u.items()},
                **{'guest_'+k:(fmt(z) if type(z)==float else z) for k,z in v.items()})
            H0.append(w)
            R.append(dict(**paired,**{k:float(u[k]-v[k]) for k in ['relative','personal','common','wrong_shift','right_shift']},
                  strict=int(u['harm_unchanged'] and v['base_both'] and v['p']==1),
                  reverse_strict=int(v['harm_unchanged'] and u['base_both'] and u['p']==1),
                  possible=int(u['base_both'] and v['base_both'] and u['complete'] and v['complete']),
                  **{'self_'+k:u[k] for k in ['harmful','reverse','helpful','back','harm_base','harm_unchanged','eligible','complete']},
                  **{'guest_'+k:v[k] for k in ['harmful','reverse','helpful','back','harm_base','harm_unchanged','eligible','complete']}))
    group=['campaign','dose','form']
    for vals in sorted(set(tuple(r[k] for k in group) for r in R)):
        core=dict(zip(group,vals))
        J=[r for r in R if all(r[k]==t for k,t in core.items())]
        for o in [0,1,'both']:
            D=[r for r in J if o=='both' or r['order']==o]
            base=dict(**core,order=o,n=len(D))
            W.append(dict(**base,**{k:sum(r[k] for r in D) for k in list(R[0])[list(R[0]).index('strict'):]}))
        for field in ('relative','personal','common','wrong_shift','right_shift'):
            pairs=[[r[field] for r in sorted(J,key=lambda z:z['order']) if r['word']==a and r['seed']==s] for s,a in sorted(set((r['seed'],r['word']) for r in J))]
            v=np.array(pairs);assert v.shape==(8,2)
            L.append(dict(**core,field=field,first=fmt(v[:,0].mean()),second=fmt(v[:,1].mean()),
                 n=len(v),both=int(sum((v>0).all(1))),neither=int(sum((v<=0).all(1))),opposite=int(sum(v[:,0]*v[:,1]<0)),
                 low=fmt(v.min()),high=fmt(v.max())))
        for seed in sorted(set(r['seed'] for r in J)):
            for o in [0,1]:
                d=[r for r in J if r['seed']==seed and r['order']==o]
                P.append(dict(**core,seed=seed,order=o,**{k:fmt(np.mean([r[k] for r in d])) for k in ['relative','personal','common','wrong_shift','right_shift']}))
    write('self_guest',H0);write('statut',L);write('fautes',W);write('repetitions',P)
    print([x for x in W if x['order']=='both'])
if __name__=='__main__':main()
