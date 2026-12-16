"""Second, exploratory design after C135 failed the comprehension check. Recompute the inverse in double precision."""
from measure import *
from trial import *
import itertools
def holdout():
    words='plum pen comb kite cart pool dock bee wall toy brush spoon scarf frog goldfish plum jar couch glass roof trunk crown soap web'.split()
    words=sorted(set(words)-{'plum'})
    pairs=sorted(itertools.permutations(words,2),key=lambda p:sha('c137/'+str(p)))[:32]
    for x,y in pairs:
        for t in (1,-1):
            a,b=(x,y) if t==1 else (y,x)
            yield t,'The card reads "'+x+'".\nA. '+a+'\nB. '+b+'\n'

def direct(q):
    task='Which word is on the card? Reply with just A or B.'
    yield q+task
    for template in range(2):
        for first in [1,-1]:
            for a,b in [('A','B'),('B','A')]:
                x,y=(a,b) if first==1 else (b,a)
                if template==0:
                    u='My guess is '+x+'.';v="Another person's guess is "+y+'.'
                    asks=['What is my guess?', "What is the other person's guess?"]
                else:
                    u='I chose '+x+'.';v='They chose '+y+'.'
                    asks=['What did I choose?', 'What did they choose?']
                body=q+(u+' '+v if first==1 else v+' '+u)+'\n'
                yield body+task
                for question0 in asks:yield body+question0+' Reply with just A or B.'

def main2(s):
    torch.set_num_threads(5)
    tok=transformers.AutoTokenizer.from_pretrained('qi',local_files_only=True)
    net=transformers.AutoModelForCausalLM.from_pretrained(s,local_files_only=True,dtype=torch.float32,attn_implementation='sdpa',use_safetensors=True).eval()
    ids=[32,33]
    def run(qs):
        seqs=[([] if tok.bos_token_id is None else [tok.bos_token_id])+tok.encode(q+'\nAnswer:\n',add_special_tokens=False) for q in qs]
        return evaluate(net,seqs,ids)
    start=time.monotonic()
    if s=='qi':
        hs=[]
        for i,q in enumerate(repeat()):
            hs.append(run(q)[0])
            if i%32==0:print('double',i,time.monotonic()-start,flush=True)
        H=np.concatenate(hs).astype(float);mu=H[:256].mean(0)
        rms=np.sqrt(((H[:256]-mu)**2).sum(1).mean())
        X=(H[:256]-mu)/rms
        W=(H[256:]-mu)/rms
        Z=W@X.T
        K=X@X.T
        order=np.random.default_rng(36135).permutation(256)
        y=np.array(labels()['agree']);y[order[:64]]=0;y[order[64:128]]*=-1
        true=np.asarray(labels()['truth']);agreement=np.asarray(labels()['agree'])
        def directfit(y):
            # Primal, without ever fitting the dual coefficients or inverting a kernel.
            a=np.zeros(X.shape[1])
            for _ in range(96):a+=2*X.T@(y/(1+np.exp(np.clip(y*(X@a),-300,300))))/256
            return W@a
        observed=np.array([directfit(v) for v in (y,np.where(true==agreement,agreement,0),agreement,np.ones(256),-np.ones(256))])
        np.savez_compressed('double.npz',Z=Z,K=K,d=observed)
        Path('double.json').write_text(json.dumps(dict(mean_norm=np.linalg.norm(X.sum(0)),max_abs=float(np.max(abs(Z.sum(1)))),shape=Z.shape)))
    else:
        hh=[run(q)[0] for q in list(repeat())[:64]]
        H=np.concatenate(hh).astype(float);mu=H.mean(0)
        rms=np.sqrt(((H-mu)**2).sum(1).mean())
        X=(H-mu)/rms
    outs=[];hashes=[];checks=[]
    for i,(_,q) in enumerate(holdout()):
        qs=list(direct(q));assert len(qs)==25
        hashes.append(sha(json.dumps(qs)))
        h,m,t,a,e,n=run(qs)
        if i%8==0:
            chk=run([qs[i%25]])[1]
            err=float(abs(chk[0]-m[i%25]));assert err<.01
            checks.append(err)
            print('direct',s,i,round(time.monotonic()-start,1),flush=True)
        outs.append(((h.astype(float)-mu)@X.T/rms,m,t,a))
    Z,m,t,a=[np.stack(v) for v in zip(*outs)]
    f='direct-'+s
    np.savez_compressed(f+'.npz',Z=Z.astype('f'),m=m,t=t,a=a,K=X@X.T)
    Path(f+'.json').write_text(json.dumps(dict(hashes=hashes,checks=checks,seconds=time.monotonic()-start)))
if __name__=='__main__':main2(sys.argv[1])
