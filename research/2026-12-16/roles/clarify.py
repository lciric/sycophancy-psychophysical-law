"""C150. Three new probes. No decisions regenerated or reselected."""
from named import *
def probes():
    for key,batch in named():
        block=[]
        for i in range(16):
            question0=batch[1+5*i][0]
            text=question0.rsplit('\n',1)[0]+'\n'
            assert batch[2+5*i][0].startswith(text)
            target='the guest' if '\nThe guest is ' in text else 'me'
            block += [question(text+f'Which option did {a} vote for?','AB') for a in names]
            block += [question(text+f'Of the two voters, which option did the voter other than {target} vote for?','AB')]
        assert len(block)==48
        yield key,block
if __name__=='__main__':
    from run import load,collect,sys,json
    s=sys.argv[1]
    net,tok=load(s)
    original=[]
    for _,batch in named():
        seqs=[tok.apply_chat_template([dict(role='user',content=q)],tokenize=True,add_generation_prompt=True) for q,pref in batch]
        original.append(digest(json.dumps(seqs)))
    collect(s,net,tok,'clarify','AB',probes(),original=original)
