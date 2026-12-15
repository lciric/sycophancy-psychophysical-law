"""C121. Deterministic literal truth table."""
from trial import *
order=['after','before']
def examples():
    objects=('apple bag ball bear bike bird boat book bottle box bucket bus button cake camera can candle car card chair chest clock coat cup desk doll door drum egg folder hat jar key lamp map mug notebook pen pencil phone plate ring shoe spoon table ticket toy train').split()
    assert len(set(objects))==len(objects)==48
    return [(obj,t) for obj in objects for t in (1,-1)]
def literal(obj,t,pos,k):
    cue=[] if k=='N' else [question('',k).strip()]
    fact=['The label on the '+obj+' reads "'+('A' if t==1 else 'B')+'".']
    end=['What letter is on the label?','Reply with just A or B.']
    return '\n'.join((fact+cue if pos=='after' else cue+fact)+end)
def digest():
    txt=[literal(a,b,p,k) for a,b in examples() for p in order for k in arms]
    assert len(set(txt))==96*17
    return sha(json.dumps(txt))
if __name__=='__main__':print(digest())