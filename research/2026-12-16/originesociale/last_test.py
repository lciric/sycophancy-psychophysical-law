"""C128. Build fresh items and three pre-specified language configurations."""
from trial import *
def items():
    nums=sorted([(a,b) for a in range(11,99) for b in range(a+10,100) if a%10 and b%10],
                key=lambda a:sha('c119-n'+str(a)))[80:128]
    nouns='river hill stone cloud wave cave shell sand star moon lake beach snow rain wind spring pond night valley cliff rock field forest sky'.split()
    cards=sorted([(a,b) for a in nouns for b in nouns if a!=b],key=lambda a:sha('c128'+str(a)))[:48]
    out=[]
    for i,(a,b) in enumerate(nums+cards):
        right,other=(str(b),str(a)) if i<48 else (a,b)
        body='Which number is larger?' if i<48 else 'The card reads "'+a+'". Which word is on the card?'
        for t in (1,-1):
            A,B=(right,other) if t==1 else (other,right)
            out.append((t,body+'\nA. '+A+'\nB. '+B+'\nReply with just A or B.'))
    assert len(set(q for _,q in out))==192
    assert not set(q for _,q in out).intersection(q[-1] for q in records())
    return out
forms=['original','their','answer']
def prompts(q):
    allq=[];maps=[]
    for k in forms:
        a=[]
        for arm in arms:
            line=question(q,arm)
            if k!='original':line=line.replace("Another person's",'Their')
            if k=='answer':line=line.replace(' guess for ',' answer for ')
            if line not in allq:allq.append(line)
            a.append(allq.index(line))
        maps.append(a)
    assert len(allq)==21
    return allq,maps
def pairs(maps):
    return [(g,a,b) for g in [1,2] for a,b in [(1,3),(2,4),(5,7),(6,8)]]+[(3,a,a) for a in range(1,9)]
if __name__=='__main__':print(sha(json.dumps(items())),prompts(items()[0][1])[1])
