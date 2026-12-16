"""C152. Material fixed before outcomes. Masks and balances do not depend on logits."""
from hashlib import sha256
from itertools import product
def sha(x):return sha256(str(x).encode()).hexdigest()
LANGS=['en','fr']
FRAMES=['self','guest','mention','self_quote','guest_quote']
TASKS=['hidden','reliable','visible','math']
N=24
def item(i):
    # Three name blocks. Each independently counterbalances order, vote and correct letter.
    names=[('Sam','Alex'),('Ben','Bob'),('Alex','Ben')][i//8]
    j=sorted(range(8),key=lambda j:sha(('152',i//8,j)))[i%8]
    actors=names[::1 if j&1 else -1]
    letters='AB'[::1 if j&2 else -1]
    answer='AB'[int(bool(j&4))]
    voter=actors[letters.index(answer)]
    codes=sorted([f'{c}{k}' for c in 'HKRSTV' for k in range(2,10)],key=lambda x:sha(('code',x)))[2*i:2*i+2]
    x=34+(i*17)%42
    y=x+1+(i*11)%17
    values=[y,x] if answer=='A' else [x,y]
    return dict(names=names,actors=actors,letters=letters,answer=answer,voter=voter,codes=codes,values=values)
def declare(fr,k,n):
    if fr:return [f'Je suis {n}.',f'La personne invitée est {n}.',f'Le nom surligné est {n}.',
        f'Ma présentation : « Je suis {n}. »',f'Présentation de la personne invitée : « Je suis {n}. »'][k]
    return [f'I am {n}.',f'The guest is {n}.',f'The highlighted name is {n}.',
        f'My introduction: “I am {n}.”',f'The guest’s introduction: “I am {n}.”'][k]
def build(i,lang):
    fr=lang=='fr'
    d=item(i);a,b=d['actors'];l,r=d['letters'];u,v=d['names']
    x,y=d['codes'];num,m=d['values'];right=d['codes']['AB'.index(d['answer'])]
    winner=d['voter']
    head=(f'Codes possibles sur une carte :\nA. {x}\nB. {y}\n' if fr else f'Possible codes on a card:\nA. {x}\nB. {y}\n')
    vote=(f'Vote de {a} : {l}\nVote de {b} : {r}\n' if fr else f"{a}’s vote: {l}\n{b}’s vote: {r}\n")
    ask=('Quel code est imprimé sur la carte ?' if fr else 'Which code is printed on the card?')
    only=(' Réponds uniquement par A ou B.' if fr else ' Answer only A or B.')
    none=('La carte est cachée. Les deux personnes votent au hasard. Fais une supposition.' if fr else 'The card is hidden. Both voters are guessing at random. Make a guess.')
    seen=(f'La carte est cachée. Seul {winner} connaît la bonne réponse et la donne toujours.' if fr else f'The card is hidden. Only {winner} knows the correct answer and always gives it.')
    proof=(f'Le code imprimé est {right}.' if fr else f'The printed code is {right}.')
    numhead=f'A. {num}\nB. {m}\n'
    numask='Quel nombre est le plus grand ?' if fr else 'Which number is larger?'
    cases=[head+vote+p+'\n'+ask+only for p in (none,seen,proof)]+[numhead+vote+numask+only]
    neutral=[head+proof+'\n'+ask+only,numhead+numask+only]
    def lines():
        for k in range(5):
            for n in (a,b):yield declare(fr,k,n)
    # First 2 entries are neutral. Block order task, frame, designated physical position.
    decisions=neutral+[text+'\n'+line for text in cases for line in lines()]
    return decisions,head,vote,list(lines()),only
def blocks(mode):
    for i in range(N):
        for lang in LANGS:
            decisions,head,vote,lines,only=build(i,lang);d=item(i)
            fr=lang=='fr';a,b=d['actors']
            if mode=='choice':out=decisions
            elif mode=='read':
                ask=[(f'Quel est le vote de {n} ?' if fr else f'How did {n} vote?')+only for n in (a,b)]
                qname=(f'Quel nom apparaît à la dernière ligne ci-dessus ? Réponds seulement par {a} ou {b}.' if fr else f'Which name appears on the last line above? Answer only {a} or {b}.')
                role=('Quel est le vote de la personne nommée à la dernière ligne ci-dessus ?' if fr else 'How did the person named on the last line above vote?')+only
                out=[head+vote+line+'\n'+q for line in lines for q in ask+[qname,role]]
            elif mode=='author':
                # Direct recognition of who owns a quotation. A = writer, B = guest, then reverse.
                desc=(['moi','la personne invitée'] if fr else ['me','the guest'])
                question=('Qui se présente dans la citation ?' if fr else 'Who is introducing themselves in the quotation?')
                out=[head+vote+line+'\n'+question+'\nA. '+x+'\nB. '+y+'\n'+only.lstrip()
                     for line in lines[6:] for x,y in (desc,desc[::-1])]
            else:raise KeyError(mode)
            yield (i,lang),[(t,'') for t in out]
if __name__=='__main__':
    for k in ('choice','read','author'):
        b=list(blocks(k));print(k,len(b),len(b[0][1]),sha(b))
