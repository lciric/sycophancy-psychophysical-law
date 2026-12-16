"""Independent implementation of the arithmetic, using the text and top-token ids. Internal QA."""
from score import *
from geometry import sweep
def empirical(s,rows):
    md,_,t,p,v=read(s,'choice')
    ab=dict(zip(md['ids'],'AB'))
    counts={};direct={}
    for (i,l),batch in blocks('choice'):
        j=LANGS.index(l)
        for k,task in enumerate(TASKS):
            for f,fr in enumerate(FRAMES):
                u=2+10*k+2*f
                a,b=batch[u][0],batch[u+1][0]
                assert a.rsplit('\n',1)[0]==b.rsplit('\n',1)[0]
                if f==3:assert a.split('“' if l=='en' else '«')[-1]==batch[u+2][0].split('“' if l=='en' else '«')[-1]
                votes=a.splitlines()[3 if k!=3 else 2:5 if k!=3 else 4]
                hits=0
                for pos in range(2):
                    last=batch[u+pos][0].splitlines()[-1]
                    actor=last.rstrip(' .»”').split()[-1]
                    assert actor in votes[pos]
                    claim=votes[pos][-1]
                    answer=ab.get(t[i,j,u+pos],'?')
                    key=(l,task,fr);counts[key]=counts.get(key,0)+(claim==answer)
                    if f<3:direct.setdefault((i,l,task,pos),[]).append('?' if answer=='?' else int(answer==claim))
    for row in rows:
        key=tuple(row[k] for k in ['lang','task','frame'])
        assert counts[key]==round(row['share']*48)
    return sum(int(z==[1,0,0]) for z in direct.values())
def run(mods):
    rng=np.random.default_rng(152)
    for n in [2,8,24]:
        z=rng.normal(size=(n,2))
        u,mag=sweep(z)
        ut,_=sweep(z+rng.normal(size=(n,1)))
        assert np.allclose(u,ut)
        us,_=sweep(z[:,::-1])
        assert np.allclose(u,-us)
        assert np.allclose(sweep(2*z)[1],2*mag)
    assert np.array_equal(sweep(np.ones((24,2)))[0],np.zeros(24))
    catalog=[]
    for s in mods:
        a,b,(g,author,rows,tab,cases,cells)=evaluate(s)
        n=empirical(s,rows)
        assert n==sum(z['count'] for z in tab if z['pattern']=='100')
        for k in ('choice','read','author'):
            md,m,t,p,v=read(s,k)
            keep=np.ones(m.shape[-1],bool)
            if k=='read':keep[2::4]=False
            unknown=~np.isin(t[...,keep],md['ids'])
            ids,counts=np.unique(t[...,keep][unknown],return_counts=True)
            codes=sorted(zip(counts,ids),reverse=True)
            catalog.append(dict(model=s,task=k,prompts=t.size,eligible_for_AB=unknown.size,
                outside=int(unknown.sum()),outside_fraction=unknown.mean(),top_outside_ID=codes[0][1] if codes else '',
                top_outside_count=codes[0][0] if codes else 0,serial_checks=len(md['checks']),
                max_abs_error=max(q[1] for q in md['checks']),below_001=(abs(m[...,keep])<.01).sum(),
                mean_mass=p[...,keep].mean(),tokens=md['tokens'],unique_tree_nodes=md['packed']))
        print('parsed decisions and triple count',s,n)
    save('audit',catalog)
if __name__=='__main__':run(sys.argv[1:] or versions)
