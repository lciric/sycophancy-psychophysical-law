"""C155. Move the last line to immediately before the question. Preserve the evidence and exact bytes of each line."""
from design import *
def ordered(mode):
    for (i,l),batch in blocks('choice'):
        out=[]
        for k in (0,2,3):
            for f in range(3):
                for b in range(2):
                    q=batch[2+k*10+2*f+b][0]
                    lines=q.splitlines()
                    assert '?' in lines[-2] and '?' not in lines[-1]
                    if mode=='before':lines[-2:]=lines[-2:][::-1]
                    elif mode!='repeat':raise ValueError(mode)
                    assert sorted(q.splitlines())==sorted(lines)
                    out.append(('\n'.join(lines),''))
        if mode=='before' or i%6==0:yield (i,l),out
