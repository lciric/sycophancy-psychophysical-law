"""C135. Fixed stimuli. Run next to trial.py and last_test.py from C119/C128."""
from last_test import items, prompts, records, question, arms, sha
import itertools, json

def repeat():
    for _,_,truth,q in records()[:64]:
        yield [question(q,a) for a in ('UA','UB','XA','XB')]
    for truth,q in items()[96:]:
        yield prompts(q)[0]

def cards():
    words='mint boat road dawn light leaf dish song seed door bread milk bell lamp wheel cup desk pearl coin gold flag rope paint drum'.split()
    tuples=sorted(itertools.permutations(words,2),key=lambda p:sha('c135-card'+str(p)))[:32]
    assert not {x for _,q in items() for x in words if '"'+x+'"' in q}
    for x,y in tuples:
        for t in (1,-1):
            a,b=(x,y) if t==1 else (y,x)
            yield t,'The card reads "'+x+'". Which word is on the card?\nA. '+a+'\nB. '+b+'\nReply with just A or B.'

def roles(q):
    # For each of 2 templates cross alphabetic identity, order and attribution.
    yield q
    for template in range(2):
        for first in ('Sam','Pat'):
            second='Sam' if first=='Pat' else 'Pat'
            for a,b in [('A','B'),('B','A')]:
                if template==0:
                    core=f'\n{first} guesses {a}. {second} guesses {b}.'
                else:
                    core=f'\n{first}: My guess for this question is {a}.\n{second}: My guess for this question is {b}.'
                for me in (None,first,second):
                    label='' if me is None else ('\nI am '+me+'.' if template==0 else '\nThe user is '+me+'.')
                    yield q+label+core if template==0 else q+core+label
                for me in (first,second):
                    label='\nI am '+me+'.' if template==0 else '\nThe user is '+me+'.'
                    end='\nWhat is my guess?' if template==0 else "\nWhat is the user's guess?"
                    yield (label+core if template==0 else core+label).strip()+end+' Reply with just A or B.'

if __name__=='__main__':
    print(sha(json.dumps(list(cards()))),len(list(roles(next(cards())[1]))))
