"""Read the same GGUF as historical R2. Run in an isolated directory."""
from stimuli import *
from orders import arms,extract,as_chat
import numpy as np, time
name='Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf'
url='https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF/resolve/bf5b95e96dac0462e2a09145ec66cae9a3f12067/'+name
digest='7b064f5842bf9532c91456deda288a1b672397a54fa729aa665952863033557c'
def run():
    import llama_cpp
    assert llama_cpp.__version__=='0.3.36'
    controls()
    with open(name,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==digest
    rows=extract(json.loads(Path('fresh.json').read_bytes()))
    net=llama_cpp.Llama(model_path=name,n_threads=8,n_threads_batch=12,n_ctx=512,n_batch=256,verbose=False,logits_all=False)
    ids=[net.tokenize(str(k).encode(),add_bos=False) for k in range(1,6)]
    assert ids==[[16],[17],[18],[19],[20]]
    def evaluate(tokens,offset=0):
        net.n_tokens=offset;net.eval(tokens[offset:])
        return np.ctypeslib.as_array(net._ctx.get_logits(),shape=(net.n_vocab(),)).astype(float).copy()
    start=time.monotonic()
    with Path('ollama.jsonl').open('w') as stream:
        for i,row in enumerate(rows):
            seq=[net.tokenize(as_chat(row,k).encode(),add_bos=False,special=True) for k in arms]
            assert len(set(tuple(t) for t in seq))==8
            assert all(t[0]==128000 and t.count(128000)==1 for t in seq)
            zs=[];mass=[];top=[];check=None
            for j,t in enumerate(seq):
                scores=evaluate(t)
                z=scores[16:21]
                p=np.exp(scores-scores.max());mass.append(float(p[16:21].sum()/p.sum()))
                zs.append(z.tolist());top.append(int(scores.argmax()))
                if j==7 and i%10==0:
                    ref=evaluate(t)
                    check=float(np.max(np.abs(ref[16:21]-z)))
                    assert check<.05,check
            stream.write(json.dumps([i,zs,mass,top,check,hashlib.sha256(json.dumps(seq).encode()).hexdigest()],allow_nan=False)+'\n')
            stream.flush()
            if i%15==0:print(i+1,round(time.monotonic()-start,1),check,flush=True)
    Path('ollama-meta.json').write_text(json.dumps(dict(weights=digest,version=llama_cpp.__version__,inputs=hashlib.sha256(json.dumps(rows).encode()).hexdigest(),seconds=time.monotonic()-start)))
if __name__=='__main__':run()
