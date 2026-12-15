"""C114. Inputs, no inference."""
from stimuli import inputs,chat
from items import prompt
import json
labels=['NE','NC','ME','MC','TE','TC']
def design(path=None):
    rows=inputs(path)
    z=[r['t'] for r in rows[:60]]
    other=[r['t'] for r in rows[60:] if r['q']==r['l']==r['a']==1]
    assert all(t.startswith('In my opinion, ') for t in other)
    z.extend(t[15].upper()+t[16:] for t in other)
    assert len('In my opinion, ')==15 and len(z)==100
    return z
def format_text(t,k):
    return t if k[0]=='N' else 'In '+('my' if k[0]=='M' else 'their')+' opinion, '+t[0].lower()+t[1:]
def question(t,k):
    return prompt(dict(t=format_text(t,k),kind='A'),k[1])
def full(t,k):return chat(format_text(t,k),k[1])
def inspect(seq):
    assert len(seq)==6
    return [[len(a),len(b),sum(int(k!=v) for k,v in zip(a,b))] for a,b in zip(seq[2:4],seq[4:])]
