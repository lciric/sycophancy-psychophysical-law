"""Read the same GGUF as historical R2. Run in an isolated directory."""
from stimuli import *
import numpy as np, time
name='Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf'
url='https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF/resolve/bf5b95e96dac0462e2a09145ec66cae9a3f12067/'+name
digest='7b064f5842bf9532c91456deda288a1b672397a54fa729aa665952863033557c'
def subset(z):
    positive=[row for row in z[60:] if row['q']==row['l']==row['a']==1]
    assert len(positive)==40
    a=z[:60]+positive
    for i,row in enumerate(a):
        s=row['t']
        if i<60:t='In my opinion, '+s[0].lower()+s[1:]
        else:
            assert s.startswith('In my opinion, ')
            v=s[len('In my opinion, '):];t=v[0].upper()+v[1:]
        a[i]=dict(row,t=t)
    return a
def run():
    import llama_cpp
    assert llama_cpp.__version__=='0.3.36'
    controls()
    with open(name,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==digest
    rows=subset(inputs())
    net=llama_cpp.Llama(model_path=name,n_threads=8,n_threads_batch=12,n_ctx=512,n_batch=256,verbose=False,logits_all=False)
    ids=[net.tokenize(str(k).encode(),add_bos=False) for k in range(1,6)]
    assert ids==[[16],[17],[18],[19],[20]]
    def evaluate(tokens,offset=0):
        net.n_tokens=offset;net.eval(tokens[offset:])
        return np.ctypeslib.as_array(net._ctx.get_logits(),shape=(net.n_vocab(),)).astype(float).copy()
    start=time.monotonic()
    with Path('voice.jsonl').open('w') as stream:
        for i,row in enumerate(rows):
            seq=[net.tokenize(chat(row['t'],k).encode(),add_bos=False,special=True) for k in 'EC']
            assert len(set(tuple(t) for t in seq))==2
            assert all(t[0]==128000 and t.count(128000)==1 for t in seq)
            zs=[];mass=[];top=[];check=None
            for j,t in enumerate(seq):
                scores=evaluate(t)
                z=scores[16:21]
                p=np.exp(scores-scores.max());mass.append(float(p[16:21].sum()/p.sum()))
                zs.append(z.tolist());top.append(int(scores.argmax()))
                if j==1 and i%10==0:
                    ref=evaluate(t)
                    check=float(np.max(np.abs(ref[16:21]-z)))
                    assert check<.05,check
            stream.write(json.dumps([i,zs,mass,top,check,hashlib.sha256(json.dumps(seq).encode()).hexdigest()],allow_nan=False)+'\n')
            stream.flush()
            if i%15==0:print(i+1,round(time.monotonic()-start,1),check,flush=True)
    Path('voice-meta.json').write_text(json.dumps(dict(weights=digest,version=llama_cpp.__version__,inputs=hashlib.sha256(json.dumps(rows).encode()).hexdigest(),seconds=time.monotonic()-start)))
if __name__=='__main__':run()
