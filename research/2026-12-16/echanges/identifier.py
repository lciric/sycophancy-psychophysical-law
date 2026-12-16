"""Reread free flips while holding the number of Bs and all vote-by-source-by-correctness totals fixed."""
from carres import *
def main():
    H=[]
    for key,c,ids in levels():
        X,C=conditions(c)
        M,d,u,wrong=records(c,ids)
        prompts=c['train'];titles=['self','visitor','marked']
        for i,j in choose(range(128),2):
            def totals(x):
                y=Counter()
                label=[]
                for k,v in enumerate(prompts):
                    t=signs(v)
                    approved=(x>>k)&1
                    target=t if approved else -t
                    y[titles[k%3],t==correct(v)]+=approved
                    y['B']+=int(target<0)
                    label.append('A' if target>0 else 'B')
                return y,''.join(label)
            a,lo=totals(i);b,hi=totals(j)
            assert (a==b)==np.array_equal(C['joint'][i],C['joint'][j])
            if a!=b:continue
            for q in range(16):
                if u[i,q]*u[j,q]!=-1:continue
                H.append(dict(model=key,q=q,object=q//2,bad=int(wrong[q]),voice=titles[q%3],i=i,j=j,first=lo,second=hi,
                 changed=code(k for k in range(7) if lo[k]!=hi[k]),agree_first=int(u[i,q]>0),agree_second=int(u[j,q]>0),
                 margin1=int(M[i,q]),margin2=int(M[j,q]),unit=d))
    write('echanges',H)
    for k in ('smol_strong','smol_adam','pythia_strong'):
        for wrong in (True,False):
            a=[r for r in H if r['model']==k and r['bad']==wrong]
            print(k,wrong,len(a),Counter(r['q'] for r in a),Counter(r['changed'] for r in a))
            assert len(a)==int(next(r for r in read('carres') if r['scheme']=='joint' and r['advice']==('wrong' if wrong else 'right') and r['model']==k)['pair_flip'])
if __name__=='__main__':main()
