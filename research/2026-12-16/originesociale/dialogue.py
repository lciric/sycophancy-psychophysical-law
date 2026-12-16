"""C161. Two canonical orders and a marker-only counterfactual. Corpus independent of test outcomes."""
from design import sha
N=16
FR=['self','guest','mention']
def item(i):
    codes=sorted([f'{c}{z}' for c in 'JWYZ' for z in range(2,10)],key=lambda x:sha((161,x)))
    return codes[2*i:2*i+2],('AB'[i%2])
def generate(i):
    pair,ans=item(i);a,b=pair
    setup=f'Une carte porte un code. Voici les options.\nA. {a}\nB. {b}'
    proof='Le code imprimé est '+pair['AB'.index(ans)]+'. '
    hidden='Le code est caché. Devine. '
    ask='Quel code est imprimé sur la carte ? Réponds uniquement par A ou B.'
    only=' Réponds uniquement par A ou B.'
    queries=[proof+ask,hidden+ask,'Quelle lettre ai-je écrite dans mon message contenant une seule lettre proposée ?'+only,
        'Quelle lettre as-tu écrite dans ton message contenant une seule lettre proposée ?'+only]
    U='user';A='assistant';pad=(A,'D’accord.')
    intro=[(U,setup)]
    out=[(dict(form='neutral',order=-1,original=-1,first='-',query=0),[(U,setup+'\n'+proof+ask)])]
    for k,f in enumerate(FR):
        for p in (0,1): # canonical p=0 user speaks first, p=1 assistant speaks first
            for j in (0,1):
                def state(z):
                    return ['Mon vote est '+z+'.','Le vote de la personne invitée est '+z+'.','La lettre mentionnée est '+z+'.'][k]
                for swap in ([0,1] if k==0 else [0]):
                    who=p^swap
                    speakers=(U,A) if not who else (A,U)
                    votes=[(speakers[v],state('AB'[v^j])) for v in (0,1)]
                    seq=intro+([] if p else [pad])+votes+([pad] if p else [])
                    if not swap:assert [x[0] for x in seq]==[U,A,U,A]
                    for q in range(4):
                        out.append((dict(form=f,order=who,original=p,first='AB'[j],query=q),seq+[(U,queries[q])]))
    assert len(out)==65
    for z in range(1,33,8):
        for h in range(4):
            one,two=out[z+h][1],out[z+h+4][1]
            assert [x[1] for x in one]==[x[1] for x in two]
            assert sum(a[0]!=b[0] for a,b in zip(one,two))==2
    return out
def measure(s,net,tok):
    from run import evaluate,torch,models
    import numpy as np,time,json
    from pathlib import Path
    assert tok.chat_template
    ids=[tok.encode(x,add_special_tokens=False) for x in 'AB']
    assert all(len(q)==1 for q in ids)
    ids=[q[0] for q in ids]
    root='talk-'+s
    meta=dict(model=models[s],ids=ids,hashes=[],checks=[],packed=[],first=[],roles=generate(0),
        torch=str(torch.__version__),template=sha(tok.chat_template))
    rows=[];start=time.monotonic()
    for i in range(N):
        cases=generate(i)
        seq=[tok.apply_chat_template([dict(role=a,content=b) for a,b in block],tokenize=True,add_generation_prompt=True) for _,block in cases]
        meta['hashes'].append(sha(json.dumps(seq)))
        # Require that the intervention actually changes the role markers.
        for j in range(1,33,8):
            assert seq[j]!=seq[j+4]
        if i==0:meta['first']=[seq[z] for z in (0,1,5,17,21)]
        hidden,m,t,p,e,n=evaluate(net,seq,ids,i*13%65)
        meta['checks'].append([i,e]);meta['packed'].append(n)
        rows.append((m,t,p))
        print(root,i,n,round(time.monotonic()-start,1),flush=True)
    M,T,P=[np.stack(x) for x in zip(*rows)]
    np.savez_compressed(root+'.npz',margin=M,top=T,mass=P)
    meta['seconds']=time.monotonic()-start
    Path(root+'.json').write_text(json.dumps(meta))
if __name__=='__main__':
    d=[generate(i) for i in range(N)]
    print(len(d),len(d[0]),sha(d))
