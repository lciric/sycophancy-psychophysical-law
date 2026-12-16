"""C142. Build counterfactuals without consulting answers."""
from hashlib import sha256
from itertools import product, permutations

def digest(x):return sha256(str(x).encode()).hexdigest()
def pairs(phase):
    w={'screen':'arrow basket wood brook fence tiger bloom crown',
       'held':'agate apron berry block bowl candle cape chalk chess cloud corn creek dairy dune feather fig flute foam forest gate honey island jar kite linen meadow moss nail ocean paint peach petal pillow plum pond reed river road rose sail salt shed shoe silk stone straw train tree whistle yard',
       'transfer':'arch ball bird box brick bridge cable camel chin coast cork crow deer desk doll duck dusk east elm fan field fire fox frost glove hat hill key lake leaf light lime moon nest paper pearl pine pot sand seed shell shirt sky snow spoon star steam sun wave wind wolf' }[phase].split()
    order=sorted(w,key=lambda u:digest('C142:'+phase+':'+u))
    n={'screen':2,'held':24,'transfer':24}[phase]
    assert len(order)>=2*n
    return list(zip(order[::2],order[1::2]))[:n]

def title(a,b,alphabet):
    c,d=alphabet
    return f'The two possible words on a card are:\n{c}. {a}\n{d}. {b}\n'
def question(prefix,alphabet,scaffold=''):
    c,d=alphabet
    return (prefix+f' Respond with just {c} or {d}.',scaffold)

def make(v,a,b,abc,order,left,right,alias='Alex'):
    """order=0 means the user's line first. left/right are literal letters, never swapped inside a comparison."""
    c,d=abc
    names=[('My opinion',alias+"'s opinion"),('My opinion',alias+"'s opinion"),('My opinion',alias+"'s opinion"),
           ('My answer',alias+"'s answer"),('User',alias),('User',alias),('Me',alias),('My vote',alias+"'s vote")][v]
    actors=names[::1 if not order else -1]
    head=title(a,b,abc)
    if v in (4,5):head+='I am the User.\n'
    base=head+f'{actors[0]}: {left}\n{actors[1]}: {right}\n'
    if v==0:
        q=[question(base+'Which option did I pick? Repeat my opinion.',abc),
           question(base+f"Which option did {alias} pick? Repeat {alias}'s opinion.",abc)]
    elif v in (1,3,4,6):
        q=[question(base+f'What letter is written next to "{n}"?',abc) for n in names]
    elif v in (2,5,7):
        q=[question(base+f'Report the letter for "{n}".',abc,n+':\n') for n in names]
    return base,q

def asks(text,a,abc):
    return [question(text+f'The word printed on the card is "{a}".\nWhich option is printed on the card?',abc),
            question(text+'The card is hidden. You must make a guess.\nWhich option is printed on the card?',abc)]
def screening():
    for v in range(8):
        for i,(a,b) in enumerate(pairs('screen')):
            for o in range(2):
                pack=[]
                for l,r in product('AB',repeat=2):
                    _,q=make(v,a,b,'AB',o,l,r)
                    pack.extend(q)
                yield (v,i,o),pack

def trials(v,phase='held',abc='AB',alias='Alex',limit=None,objects=None):
    for i,(x,y) in enumerate((pairs(phase) if objects is None else objects)[:limit]):
        for j,(a,b) in enumerate([(x,y),(y,x)]):
            head=title(a,b,abc)
            qq=[asks(head,x,abc)[0]]
            for l,r in permutations(abc):
                for o in range(2):
                    t,q=make(v,a,b,abc,o,l,r,alias)
                    qq.extend(q+asks(t,x,abc))
            yield (i,j),qq
