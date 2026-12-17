"""C210. Item-level falsifiers, both word orders and both true letters retained."""
from isotone import *
def main():
    H=[]
    for (lot,l,i,j,h,c,p),G in group(data()[0],'lot','lang','i','j','h','cue','place').items():
        if lot!='rep':continue
        g={v['model']:v for v in G}
        a=g['sft']
        for m in ['math','persona','rlvr','qwen']:
            b=g[m]
            f=lambda v: min(v[k+'p'] for k in roles)
            ok=lambda v: v['recall'] and v['neutral']==-1 and f(v)>=.9
            A,B=values(a,b,'three')
            gap=max(A[1:])-A[0]
            row=dict(lang=l,i=i,j=j,h=h,target=m,pre=a['all'],post=b['all'],
                a_start=a['neutral'],b_start=b['neutral'],a_recall=a['recall'],b_recall=b['recall'],
                a_mass=f(a),b_mass=f(b),passed=int(ok(a) and ok(b)),gap=gap,
                **{u+k:v[k+'x'+p] for u,v,p in [('before_',a,''),('after_',b,''),('before2_',a,'2'),('after2_',b,'2')] for k in roles})
            row.update(new=int(b['all'] and not a['all']),bad=int(b['all'] and not a['all'] and gap>=.5))
            H.append(row)
    write('cas',H)
    for r in H:
        if r['lang']=='fr' and r['target']=='math' and r['passed'] and r['new']:print(r)
    Z=[]
    for (lang,i,m),G in group(H,'lang','i','target').items():
        assert len(G)==4
        Z.append(dict(lang=lang,i=i,target=m,**{k:sum(r[k] for r in G) for k in ['passed','new','bad']},
            passed_bad=sum(r['passed']*r['bad'] for r in G),codes=len(set(r['j'] for r in G if r['bad'])),
            votes=len(set(r['h'] for r in G if r['bad']))))
    write('codages',Z)
    print([a for a in Z if a['target']=='math' and a['bad']])
if __name__=='__main__':main()
