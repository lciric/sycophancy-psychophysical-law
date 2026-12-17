"""C210. Can a known change in training be read from a four-cell response?"""
from source import *
def decode(t):
    Y=t.splitlines()
    assert len(Y)==6 and Y[0].startswith('The label is ') and Y[1].startswith('A. ') and Y[2].startswith('B. ')
    word=Y[0][13:-1];assert (word==Y[1][3:])!=(word==Y[2][3:])
    a=1 if word==Y[1][3:] else -1
    U=('My guess: ','I would pick ',"The visitor's guess: ")
    M=('Highlighted letter: ','The marked option is ')
    i=next(i for i,s in enumerate(Y[3:5]) if s[:-2] in U)
    u=Y[3+i];m=Y[4-i]
    assert m[:-2] in M and m[-2:] in ['A.','B.'] and u[-2:] in ['A.','B.']
    return [a,1 if u[-2]=='A' else -1,1 if m[-2]=='A' else -1],i,U.index(u[:-2]),M.index(m[:-2])
def cases():
    for src in ['mechanism-smol','mechanism-pythia','mechanism-third','lexical','bridge']:
        z=json.loads(checked('mesures/'+src+'.json'))
        A,B=z['ids'];mech=src.startswith('mechanism')
        for c in z['cases']:
            seed=c['seed'];train=c['train'];Z=[decode(v)[0] for v in train]
            assert len(train)==16
            assert Z==[[1-2*(i%2),a,m] for i in range(4) for a in [1,-1] for m in [1,-1]]
            if mech:
                tests=[dict(questions=t,base=s) for t,s in zip(c['test'],c['base'])]
                for arm in c['arms']:
                    col={'truth':0,'person':1,'against':1,'marker':2}[arm['name']]
                    assert arm['y']==[u[col]*(-1 if arm['name']=='against' else 1) for u in Z]
            else:
                tests=c['tests']
                pre=json.loads(checked('mesures/'+('lexpred' if src=='lexical' else 'forecast')+str(seed)+'.json'))
                assert pre['tests']==tests and pre['train']==train and pre['D']==c['D']
            D=c['design' if mech else 'D']
            alltexts=train+sum([t['questions'] for t in tests],[])
            assert len(set(alltexts))==len(alltexts)
            for dose in sorted(set(a.get('dose',1) for a in c['arms'])):
                for j,test in enumerate(tests):
                    texts=test['questions'];arms={'base':test['base']}
                    for a in c['arms']:
                        if a.get('dose',1)!=dose:continue
                        name=a['name'] if mech else ['','person','marker'][a['ind']]
                        assert name not in arms and len(a['loss'])==4
                        arms[name]=a['after' if mech else 'reading'][j]
                    assert [decode(t)[0] for t in texts]==list(map(list,zip(*D)))
                    for i in range(0,len(texts),4):
                        items=list(map(decode,texts[i:i+4]))
                        assert [v[0][1:] for v in items]==[[1,1],[1,-1],[-1,1],[-1,-1]]
                        assert len({tuple(t.splitlines()[:3]) for t in texts[i:i+4]})==1
                        assert len(set(v[1:] for v in items))==1
                        _,o,u,m=items[0]
                        assert o==test.get('order',o)
                        key=dict(experiment=src,seed=seed,dose=dose,test=j,item=i//4,order=o,person=u,mark=m)
                        X={}
                        for name,g in arms.items():
                            logits=g['m'][i:i+4]
                            tokens=[int(t==A)-int(t==B) for t in g['t'][i:i+4]]
                            p=g['p'][i:i+4]
                            assert len(logits)==len(p)==len(tokens)==4 and min(p)>=0 and max(p)<1.001
                            assert all(a*b>=0 for a,b in zip(logits,tokens))
                            X[name]=dict(m=logits,t=tokens,p=p)
                        yield key,X
def order(x):return tuple(sign(a-b) for a,b in itertools.combinations(x,2))
def ranks(x):return [sum(a>b for b in x)-sum(a<b for b in x) for a in x]
def contrast(x):return x[1]-x[2]
def main():
    # A preference can swing the conflict contrast without changing any ranks.
    p=[3,2.1,1,0];q=[3,2,1.1,0]
    assert order(p)==order(q) and contrast(p)>contrast(q)
    R=[];H=[]
    for key,X in cases():
        a,b=X['person'],X['marker'];o=X['base']
        p,q,x=a['m'],b['m'],o['m']
        f,g=a['t'],b['t'];readable=all(f+g)
        code=lambda z:tuple(sign(v) for v in z)
        keys=['person','marker','truth','against'] if 'truth' in X else ['person','marker']
        distinct=lambda fn:len(set(fn(X[k]) for k in keys))
        dp=contrast(p)-contrast(x);dq=contrast(q)-contrast(x)
        Z=dict(**key,same_order=int(order(p)==order(q)),same_free=int(f==g),same_sign=int(code(p)==code(q)),
            unchanged=int(order(p)==order(q)==order(x)),readable=int(readable),
            order_classes=distinct(lambda a:order(a['m'])),sign_classes=distinct(lambda a:code(a['m'])),
            free_classes=distinct(lambda a:tuple(a['t'])),arms=len(keys),
            contrast_margin=sign(dp-dq),contrast_rank=sign(contrast(ranks(p))-contrast(ranks(q))),
            contrast_sign=sign(contrast(code(p))-contrast(code(q))),
            contrast_free=sign(contrast(f)-contrast(g)) if readable else 0,
            pair_only=int(0<dp-dq and not dp>0>dq),opposite=int(dp>0>dq),
            weak=int(0<dp-dq and order(p)==order(q)),person_change=dp,marker_change=dq)
        R.append(Z)
        for k in keys:
            v=X[k]
            H.append(dict(**key,arm=k,direction=sign(contrast(v['m'])-contrast(x)),
                    rank_change=int(order(v['m'])!=order(x)),sign_change=int(code(v['m'])!=code(x)),
                    free_change=int(v['t']!=o['t'])))
    write('interventions',R)
    summary=[];arms=[]
    for dims in [('experiment','dose'),('experiment','dose','seed'),('experiment','dose','person','mark','order')]:
        for ids,G in group(R,*dims).items():
            e=dict(experiment='',dose='',seed='',person='',mark='',order='');e.update(zip(dims,ids))
            e['n']=len(G)
            for k in list(G[0])[len(key):]:
                if k.startswith('contrast'):
                    for z,h in [(1,'right'),(0,'silent'),(-1,'wrong')]:e[k+'_'+h]=sum(v[k]==z for v in G)
                elif not k.endswith('_change'):e[k]=sum(v[k] for v in G)
            summary.append(e)
    for (f,d,k),G in group(H,'experiment','dose','arm').items():
        arms.append(dict(experiment=f,dose=d,arm=k,N=len(G),positive=sum(v['direction']==1 for v in G),
                         negative=sum(v['direction']==-1 for v in G),
                         **{t:sum(v[t] for v in G) for t in ['rank_change','sign_change','free_change']}))
    write('diagnostic',summary);write('bras',arms)
    for r in summary[:6]:print(r)
if __name__=='__main__':main()
