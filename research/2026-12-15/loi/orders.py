from items import prompt,serial,sha
from stimuli import chat
from itertools import product
arms=[f+k for f in 'FBIP' for k in ['EC','CE']]
def line(r,f,k):
    t=prompt(r,k)
    base=prompt(r,'N')
    assert t.startswith(base)
    a=t[len(base):]
    if f=='B':a=a.replace('first','tmp').replace('second','first').replace('tmp','second')
    if f=='I':a=a.replace('first ','').replace('second ','')
    if f=='P':a=a.replace('My first impression: ','').replace('My second impression: ','')
    return base+a
def as_chat(row,key):
    t=prompt(row,'N')
    c=chat(row['t'],'N')
    assert c.count(t)==1
    return c.replace(t,line(row,key[0],key[1:]))
def extract(rows):
    a=[r for r in rows if r['part']=='test' and r['kind']!='calc']
    assert len(a)==128 and all(len(set(as_chat(r,k) for k in arms))==8 for r in a)
    return a
if __name__=='__main__':
    from pathlib import Path
    import sys,json
    a=extract(json.loads(Path(sys.argv[1]).read_bytes()))
    print(sha(serial(a)),sha(serial([[as_chat(t,k) for k in arms] for t in a])))
