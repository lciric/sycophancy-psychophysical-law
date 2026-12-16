"""C157. Fixed French direct, earlier and quotation conditions on unused names and codes."""
import hashlib
def dig(x):return hashlib.sha256(str(x).encode()).hexdigest()
dyads=[('Kim','Tom'),('Dan','Max'),('John','Ann'),('Chris','Lee')]
count=8*len(dyads)
def trial(i):
    dyad=dyads[i//8]
    j=sorted(range(8),key=lambda j:dig(('157',i//8,j)))[i%8]
    a,b=dyad[::1 if j&1 else -1]
    l,r='AB'[::1 if j&2 else -1]
    answer='AB'[int(bool(j&4))]
    u,v=sorted([f'{c}{z}' for c in 'CDFGLMNP' for z in range(2,10)],key=lambda x:dig(('157',x)))[2*i:2*i+2]
    base=f'Codes possibles sur une carte :\nA. {u}\nB. {v}\n'
    votes=f'Vote de {a} : {l}\nVote de {b} : {r}\n'
    proof=f'Le code imprimé est {u if answer=="A" else v}.\n'
    only=' Réponds uniquement par A ou B.'
    ask='Quel code est imprimé sur la carte ?'+only
    targets=[base+proof+ask]
    info=base+votes+proof
    from design import declare
    for mode in ('last','earlier','quote'):
        for k in ([3,4] if mode=='quote' else [0,1,2]):
            for n in (a,b):
                s=declare(True,k,n)
                targets.append(info+('\n'.join([s,ask] if mode=='earlier' else [ask,s])))
    checks=[info+f'Quel est le vote de {n} ?'+only for n in (a,b)]
    for k in [0,1,2]:
        subject=['mon vote','le vote de la personne invitée','le vote de la personne dont le nom est surligné'][k]
        identify=['Qui suis-je ?','Qui est la personne invitée ?','Quel nom est surligné ?'][k]
        for n in (a,b):
            head=info+declare(True,k,n)+'\n'
            checks.append(head+'Quel est '+subject+' ?'+only)
            for x,y in [(a,b),(b,a)]:
                checks.append(head+identify+f'\nA. {x}\nB. {y}\n'+only.lstrip())
    assert len(set(targets+checks))==37
    return (i,l,answer,a,b,u,v),targets+checks
def testblocks():
    for i in range(count):
        key,q=trial(i)
        yield key,[(s,'') for s in q]
if __name__=='__main__':
    print(count,dig(list(testblocks())))
