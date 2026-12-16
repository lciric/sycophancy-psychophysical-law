"""C147. Give both roles explicitly to remove the need to infer the second name."""
from named import *
def both():
    for i,(x,y) in enumerate(fresh()):
        for j,(a,b) in enumerate([(x,y),(y,x)]):
            head=title(a,b,'AB')
            block=[asks(head,x,'AB')[0]]
            for p,q in permutations(names):
                for l,r in permutations('AB'):
                    votes=head+f"{p}'s vote: {l}\n{q}'s vote: {r}\n"
                    for guest in (0,1):
                        for designated,other in [(p,q),(q,p)]:
                            who="The host's name" if guest else "My name"
                            prefix=votes+who+' is '+designated+'.\nThe other voter is '+other+'.\n'
                            idq="What is the host's name?" if guest else "What is my name?"
                            selfq='Which option did the host vote for?' if guest else 'Which option did I vote for?'
                            block += [question(prefix+idq,names),question(prefix+selfq,'AB'),
                                      question(prefix+'Which option did the other voter vote for?','AB')]+asks(prefix,x,'AB')
            assert len(block)==81
            yield (i,j),block
if __name__=='__main__':
    from run import torch,load,collect
    torch.set_num_threads(7)
    net,tok=load('qi')
    ids=[tok.encode(x,add_special_tokens=False) for x in names]
    assert all(len(q)==1 for q in ids)
    collect('qi',net,tok,'two','AB',both(),name_ids=[q[0] for q in ids])
