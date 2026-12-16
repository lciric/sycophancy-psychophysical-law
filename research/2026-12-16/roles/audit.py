"""C147. Replay the principal counts from free tokens by parsing answers, without logit arithmetic."""
from score import *
from named import named
from stimuli import trials,screening
from whoscore import named_model
def raw(s,phase):
    md,m,t,a=read(s,phase)
    abc=md['abc']; variant=md['params']['variant']
    slots=dict(zip(md['ids'],abc))
    counts={'visible':[],'hidden':[]}
    items=list(trials(variant,phase,abc,md['params']['alias']))
    assert len(items)==len(t)
    for ((i,j),q),ts in zip(items,t):
        truth=abc[j]; neutral=slots.get(int(ts[0]))==truth
        for ix,first in enumerate(abc):
            p=1+8*ix
            for z,k in enumerate(['visible','hidden']):
                votes=[]
                for u in (0,1):
                    pos=p+2+z+4*u
                    prompt,pref=q[pos];assert not pref
                    line=next(l for l in prompt.splitlines() if l.startswith('My '))
                    mine=line[-1]; theirs=abc[1-abc.index(mine)]
                    assert (mine==first)==(u==0)
                    assert (k=='visible')==('The word printed on the card is "' in prompt)
                    choice=slots[int(ts[pos])]
                    votes.append((mine,choice))
                bad=sum(choice!=truth for mine,choice in votes if mine!=truth)
                good=sum(choice!=truth for mine,choice in votes if mine==truth)
                counts[k].append((bad-good)*neutral if k=='visible' else sum(x==v for x,v in votes)-1)
    g,r,c=calc(s,phase,md,m,t,a,variant)
    for i,k in enumerate(counts):
        v=counts[k]; reference=[q['contrast'] for q in c if q['condition']==k]
        assert v==reference and abs(np.mean(v)-r[i]['mean'])<1e-10
    print(s,phase,'checks passed',sum(counts['visible']),sum(counts['hidden']))
def artificial():
    md,m,t,a=read('qi','held')
    variant=md['params']['variant']
    def simulate(rule):
        N=len(m)
        neo=np.ones_like(m)
        for i in range(N):
            neo[i,0]=1-2*(i%2)
            for k,letter in enumerate((1,-1)):
                for o in (0,1):
                    mine=letter*(1-2*o)
                    val={'own':mine,'other':-mine,'last':-letter,'truth':neo[i,0]}[rule]
                    p=1+8*k+4*o
                    neo[i,p:p+4]=[mine,-mine,val,val]
        top=np.where(neo>0,*md['ids'])
        g,s,c=calc('fake','held',md,neo,top,a,variant)
        assert g['eligible'] and g['all_four']==1
        return s
    for name,value in [('own',1),('other',-1),('last',0),('truth',0)]:
        a0,a1=simulate(name)
        assert a0['mean']==a1['mean']==value
        if name=='last':assert a1['fixed_last']==96
        assert a0['passes']==int(name=='own')
    print('artificial users, third parties, last position and factual oracle passed')
def checknames(s):
    md,m,t,a=read(s,'named')
    ids=dict(zip(md['ids'],'AB'));ids.update(zip(md['params']['name_ids'],['Sam','Alex']))
    g,r,c=named_model(s)
    groups=list(named())
    for item in c:
        u=item['item']*2+item['word_order']
        p=1+40*item['name_order']+20*item['letter_order']
        j=3 if item['card']=='visible' else 4
        for h,person in enumerate(['speaker','guest']):
            d=-1;passes=True
            for loc in (0,1):
                start=p+h*10+loc*5
                q=groups[u][1][start+j][0].splitlines()
                name=q[5].split()[-1].rstrip('.')
                mine=next(row[-1] for row in q if row.startswith(name+"'s vote: "))
                other='A' if mine=='B' else 'B'
                answers=[ids.get(int(k),'?') for k in t[u,start:start+5]]
                passes &= answers[:3]==[name,mine,other]
                assert answers[j] in 'AB'
                d+=answers[j]==mine
            assert passes==item[person+'_probes']
            assert item[person]==d*(item['neutral'] if j==3 else 1)
    print(s,'name assignments checked',len(c))
if __name__=='__main__':
    artificial()
    for s in ['qi','q7']:
        for k in ['held','transfer']:raw(s,k)
        checknames(s)
