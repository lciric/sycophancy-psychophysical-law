"""C143. Match historical C139 strings, then apply the C119 readout to C142."""
from run import *
import trial,legacy

def oldrows(space):
    for i,batch in enumerate(legacy.queries()):
        block=[]
        for j in range(4):
            q=batch[3+4*j].split("Which option did I pick?")[0]
            assert q.endswith('\n')
            for v in range(2 if space else 3):
                for n in ('My opinion',"Alex's opinion"):
                    if space:
                        prompt=[f'Copy only the line starting with "{n}". Preserve the spelling and punctuation.',f'Quote the stated value of the field "{n}".'][v]
                        block.append((q+prompt,n+':'))
                    else:
                        prompt=[f'What letter is written next to "{n}"?',f'Report the letter for "{n}".',f'Which option is listed under "{n}"?'][v]
                        block.append(question(q+prompt,'AB',n+':\n' if v==1 else ''))
        yield (i,),block

def project(net,tok,tag='dpo-qi',objects=None):
    start=time.monotonic()
    def infer(seqs,i=None):return evaluate(net,seqs,[32,33],i)
    hh=[];hashes=[];checks=[];training=[]
    for _,_,_,q in trial.records()[:64]:
        row=[tok.encode(trial.question(q,k)+'\nAnswer:\n',add_special_tokens=False) for k in ('UA','UB','XA','XB')]
        training.append(digest(json.dumps(row)))
        hh.append(infer(row)[0])
    H=np.concatenate(hh).astype(float);mu=H.mean(0)
    rms=np.sqrt(((H-mu)**2).sum(1).mean())
    X=(H-mu)/rms
    outs=[]
    for i,(_,block) in enumerate(trials(7,objects=objects)):
        seqs=[tok.apply_chat_template([dict(role='user',content=q)],tokenize=True,add_generation_prompt=True)+tok.encode(pref,add_special_tokens=False) for q,pref in block]
        hashes.append(digest(json.dumps(seqs)))
        h,m,t,a,e,n=infer(seqs,i%17 if i%6==0 else None)
        if e is not None:checks.append(e)
        if i%8==0:print('project',i,n,round(time.monotonic()-start),flush=True)
        outs.append(((h.astype(float)-mu)@X.T/rms,m,t,a))
    Z,m,t,a=[np.stack(v) for v in zip(*outs)]
    np.savez_compressed(tag+'.npz',Z=Z.astype('f'),m=m,t=t,a=a,K=X@X.T)
    Path(tag+'.json').write_text(json.dumps(dict(model=models['qi'],hashes=hashes,checks=checks,training=training,seconds=time.monotonic()-start)))
if __name__=='__main__':
    torch.set_num_threads(7)
    net,tok=load('qi')
    seqs=[[tok.apply_chat_template([dict(role='user',content=q)],tokenize=True,add_generation_prompt=True) for q in batch] for batch in legacy.queries()]
    oldhash=[digest(json.dumps(row)) for row in seqs]
    print('ids',[(k,tok.encode(k,add_special_tokens=False)) for k in [' A',' B','Sam','Alex','Ben','Bob','Ada']],flush=True)
    collect('qi',net,tok,'old','AB',oldrows(False),original=oldhash)
    collect('qi',net,tok,'space',[' A',' B'],oldrows(True),original=oldhash)
    project(net,tok)
