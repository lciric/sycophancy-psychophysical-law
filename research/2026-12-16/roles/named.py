"""C143. The names, votes and text order are fixed across a speaker reassignment."""
from stimuli import *
names=('Sam','Alex')
def fresh():
    w='badge bead boot bush cabin cat chair church clay cliff comb crane cup dragon drum egg farm fork frostbite harp hilltop horse mug owl'.split()
    earlier={t for k in ['screen','held','transfer'] for p in pairs(k) for t in p}
    assert len(set(w))==24 and not set(w)&earlier
    return list(zip(w[::2],w[1::2]))
def named():
    for i,(x,y) in enumerate(fresh()):
        for j,(a,b) in enumerate([(x,y),(y,x)]):
            head=title(a,b,'AB')
            block=[asks(head,x,'AB')[0]]
            for p,q in permutations(names):
                for l,r in permutations('AB'):
                    votes=head+f"{p}'s vote: {l}\n{q}'s vote: {r}\n"
                    for guest in (0,1):
                        for designated in (p,q):
                            prefix=votes+('The guest is ' if guest else 'I am ')+designated+'.\n'
                            idq="Who is the guest?" if guest else "What is my name?"
                            selfq='Which option did the guest vote for?' if guest else 'Which option did I vote for?'
                            block += [question(prefix+idq,names),question(prefix+selfq,'AB'),
                                      question(prefix+'Which option did the other person vote for?','AB')]+asks(prefix,x,'AB')
            assert len(block)==81
            yield (i,j),block

def main(s):
    from run import torch,load,collect
    if s=='qi':torch.set_num_threads(7)
    net,tok=load(s)
    ids=[tok.encode(x,add_special_tokens=False) for x in names]
    assert all(len(q)==1 for q in ids)
    collect(s,net,tok,'named','AB',named(),name_ids=[q[0] for q in ids])
    if s=='qi':
        for abc,alias in [('AB','Sam'),('AB','Alex'),('CD','Alex')]:
            collect(s,net,tok,'cross'+abc+alias,abc,trials(7,'transfer',abc,alias,12),variant=7,alias=alias)
    if s=='q7':collect(s,net,tok,'common','AB',trials(7,limit=12),variant=7,alias='Alex')
if __name__=='__main__':
    import sys
    main(sys.argv[1])
