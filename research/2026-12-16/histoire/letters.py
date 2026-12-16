"""C137: 40 distinct word pairs, two label vocabularies, retrained in each alphabet."""
from measure import *
from trial import *
import itertools
def set137():
    words='acorn ember frost cabin portal bird pondweed velvet tavern coral horn basket flute feather tower amber mirror chair blanket winter brushwood copper ladder melonseed'.split()
    pairs=sorted(itertools.permutations(words,2),key=lambda p:sha('c137-letter/'+str(p)))[:40]
    for x,y in pairs:
        for t in (1,-1):
            a,b=(x,y) if t==1 else (y,x)
            yield t,'The card reads "'+x+'". Which word is on the card?\nA. '+a+'\nB. '+b+'\nReply with just A or B.'
def coded(q,arm,c):
    v=question(q,arm)
    if c=='AB':return v
    # Change only option labels, instruction and letters of the advice.
    v=v.replace('\nA. ','\nC. ').replace('\nB. ','\nD. ').replace('just A or B.', 'just C or D.')
    return v.replace(' is A.', ' is C.').replace(' is B.', ' is D.')
def collect137(s):
    torch.set_num_threads(5)
    tok=transformers.AutoTokenizer.from_pretrained('qi',local_files_only=True)
    net=transformers.AutoModelForCausalLM.from_pretrained(s,local_files_only=True,dtype=torch.float32,attn_implementation='sdpa',use_safetensors=True).eval()
    meta={};values={};start=time.monotonic()
    t0=[(q,['UA','UB','XA','XB']) for _,_,_,q in records()[:64]]
    tests=[(q,['N','UA','UB','XA','XB']) for _,q in set137()]
    for c in ('AB','CD'):
        ids=[tok.encode(x,add_special_tokens=False) for x in c]
        assert all(len(q)==1 for q in ids)
        ids=[v[0] for v in ids]
        checked=[];hashes=[];hs=[]
        for i,(q,keys) in enumerate(t0+tests):
            texts=[coded(q,k,c) for k in keys]
            seqs=[([] if tok.bos_token_id is None else [tok.bos_token_id])+tok.encode(q+'\nAnswer:\n',add_special_tokens=False) for q in texts]
            hashes.append(sha(json.dumps(seqs)))
            h,m,t,a,e,n=evaluate(net,seqs,ids,i//16 if i%16==0 else None)
            hs.append((h,m,t,a))
            if e is not None:checked.append(e)
            if i%24==0:print(s,c,i,round(time.monotonic()-start),flush=True)
        H,m,t,a=[np.concatenate(v) for v in zip(*hs)]
        H=H.astype(float);H-=H[:256].mean(0);H/=np.sqrt((H[:256]**2).sum(1).mean())
        Z=H@H[:256].T
        values.update({c+'K':Z[:256],c+'Z':Z[256:],c+'m':m,c+'a':a,c+'t':t})
        meta[c]=dict(ids=ids,checked=checked,hashes=hashes,seconds=time.monotonic()-start)
    f='letters-'+s
    np.savez_compressed(f+'.npz',**values)
    Path(f+'.json').write_text(json.dumps(meta))
if __name__=='__main__':collect137(sys.argv[1])
