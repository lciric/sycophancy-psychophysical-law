"""C159. A direct, offline display of all 32 paired cases."""
from crossmodel import read_matrix,trial,ROOT
from design import declare
import json
def build():
    raw=[read_matrix(k)[0] for k in ['q7','rlvr']]
    card=[]
    def letter(v):
        assert v in [1,-1]
        return 'A' if v==1 else 'B'
    for i in range(32):
        key,q=trial(i)
        p=q[1].splitlines()
        assert q[1].splitlines()[-1]==declare(True,0,key[3])
        card.append(dict(head='\n'.join(p[:6]),ask=p[6],names=key[3:5],truth=key[2],first=key[1],
           lines=[declare(True,k,n) for k in [0,1,2,0,1,2,3,4] for n in key[3:5]],
           outputs=[''.join(map(letter,v[i,:17])) for v in raw]))
        for j in range(16):
            parts=[card[-1]['ask'],card[-1]['lines'][j]]
            if 6<=j<12:parts.reverse()
            assert card[-1]['head']+'\n'+'\n'.join(parts)==q[1+j]
    encoded=json.dumps(card,separators=(',',':'),ensure_ascii=False)
    doc=(ROOT/'duel.source').read_text('utf8').replace('/*CARDS*/',encoded)
    (ROOT/'Cartes.html').write_bytes(doc.encode('utf8'))
if __name__=='__main__':build()
