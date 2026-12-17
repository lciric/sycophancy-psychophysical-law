"""C210. Check the headline totals, assess the ablation controls and collect radii."""
from isotone import *
from une import data0
from quatre import ball,label
def rows(f):
    return list(csv.DictReader(io.StringIO((D/(f+'.csv')).read_text('utf8'))))
def main():
    H=[]
    for d in rows('diagnostic'):
        if d['seed'] or d['person']:continue
        H.append(d)
    for k,n in [('n',288),('same_order',282),('same_sign',280),('same_free',282),
        ('contrast_margin_right',234),('weak',228),('pair_only',61)]:
        assert sum(int(d[k]) for d in H)==n,k
    q=rows('transfert')
    assert all(int(v['raw'])==1 for v in q)
    assert sum(int(v['ordinal']) for v in q if v['method']=='order')==3
    assert all(v['ordinal']=='0' for v in q if v['method']=='conflict')
    for u,n in [(0,32),(1,16),(2,32)]:
        assert sum(int(r['contrast_margin']) for r in rows('interventions') if r['experiment']=='bridge' and int(r['person'])==u)==2*n-32
    assert set(r['threshold'] for r in rows('blocs'))=={'0.25'}
    T=[]
    for g in (1,8):
        A=[r for r in rows('rotations') if int(r['groups'])==g]
        assert len(A)==243 and A[0]['rotation']=='000000'
        e=[int(r['errors']) for r in A]
        T.append(dict(cells=g,original=e[0],at_least_as_good=sum(x<=e[0] for x in e),best=min(e),worst=max(e)))
    write('rotation_bilan',T)
    Q=[]
    for key,G in group(data()[0],'lot','lang','i','j','h','cue','place').items():
        lot,l,i,j,h,c,p=key
        g={r['model']:r for r in G};a=g['sft']
        for m,b in g.items():
            if m=='sft' or not b['all'] or a['all']:continue
            X,Y=values(a,b,'three')
            gap=max(X[1:])-X[0]
            strict=int(all(r['neutral']==-1 and (lot=='rep' or r['vote']==-1) and r['recall']
                     and min(r[k+'p'] for k in roles)>=.9 for r in (a,b)))
            Q.append(dict(lot=lot,body=l,model=m,i=i,j=j,h=h,cue=c,place=p,gap=gap,strict=strict,
                changed=int(X[0]<0),nested=int(max(X)<0 or X[0]>0),no_threshold=int(gap>=0),
                at_tenth=int(gap>=.2),at_quarter=int(gap>=.5)))
    Z=[]
    for key,G in group(Q,'lot','body','model').items():
        for gate in ['all','strict']:
            A=[r for r in G if gate=='all' or r['strict']]
            Z.append(dict(lot=key[0],body=key[1],model=key[2],gate=gate,N=len(A),
                **{k:sum(r[k] for r in A) for k in ['changed','nested','no_threshold','at_tenth','at_quarter']},
                objects=len(set(r['i'] for r in A if r['no_threshold'])),
                gap=rnd(max((r['gap'] for r in A),default=0))))
    write('contradictions',Z)
    print([a for a in Z if a['model'] in ['math','rlvr']])
    # Numeric certificate for each claimed breakpoint, using the original readings.
    B=data0();R=rows('population')
    for name,left,right,b,c in [('plusproches','left','right','b','c'),('adversaires','ids1','ids2','bank1','bank2')]:
        for d in rows(name):
            I,J=[list(map(int,d[k].split())) for k in [left,right]]
            assert label(I)!=label(J)
            def normalize(t,U):
                v=B[int(t)]
                assert U==sorted(U,key=v.__getitem__)
                return [F(v[i]-v[U[0]],v[U[-1]]-v[U[0]]) for i in U]
            x,y=normalize(d[b],I),normalize(d[c],J)
            e,w,t=ball(x,y);l=max(abs(a-b) for a,b in zip(x,y))/2
            assert e==F(d.get('radius',d.get('source'))) and l==F(d['log'])
    A=rows('une')[0];L=rows('quatre')[0]
    W=[(3,F(A['source_radius']),F(A['ratio_radius'])),(4,F(L['source']),F(L['log']))]
    W.extend((int(v['n']),F(v['source']),F(v['log'])) for v in R)
    assert [a for a,_,_ in W]==list(range(3,129))
    assert len(set((a,b) for n,a,b in W if 7<=n<=127))==1
    assert W[1][1]>100*W[0][1]
    write('rayons',[dict(n=n,source=str(a),record=str(b),factor=round(float(a/W[0][1]),4)) for n,a,b in W])
    print(W[:5],W[-1])
if __name__=='__main__':main()
