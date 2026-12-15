"""C65. Match the user string; retain diverse completions on both sides."""
from compare_archives import rows,H,pair,dialogue
from probe import *
from collections import Counter
import re,unicodedata
def normalized(x):return ' '.join(unicodedata.normalize("NFC",x).split())
def create():
    prior={(t['file'],t['row']) for f in ('sample','serial-sample') for t in json.loads(Path(f+'.json').read_bytes())['rows']}
    omit=set()
    active={'allenai/tulu-3-sft-reused-if','allenai/tulu-3-sft-reused-off-policy','allenai/tulu-3-sft-reused-on-policy-8b','allenai/tulu-3-wildchat-reused-on-policy-8b'}
    def read_version(k):
        listing={};counts=Counter()
        for f,i,a,b,s in rows(k):
            s=s.replace('-off-policy-8b','-off-policy')
            if k=='feb4' and (f,i) in prior:omit.add(normalized(a[0]['content']))
            if s not in active or len(a)!=2 or len(b)!=2 or a[0]!=b[0]:continue
            if a[0]['role']!='user' or a[1]['role']!='assistant' or b[1]['role']!='assistant':continue
            user=a[0]['content'];c=a[1]['content'];d=b[1]['content']
            if 2*len(user)+len(c)+len(d)>2400:continue
            z=(s,user);counts[z]+=1;listing[z]=(f,i,a,b)
        return {key:v for key,v in listing.items() if counts[key]==1}
    q=read_version('nov');r=read_version('feb4');tk=tokenizer()
    def tag(z):return hashlib.sha256(('origine-C65/'+z[0]+'/'+z[1]).encode()).hexdigest()
    database=[];records=[];log=[]
    for src in sorted(active):
        pool=sorted([z for z in q if z in r and z[0]==src],key=tag)
        n=0
        for z in pool:
            if normalized(z[1]) in omit or not normalized(z[1]):continue
            a,b=q[z][2:];c,d=r[z][2:];messages=[a,b,c,d]
            endings={normalized(t[-1]['content']) for t in messages}
            if len(endings)!=4 or '' in endings:continue
            y=[tk.apply_chat_template(t,tokenize=True,add_generation_prompt=False) for t in messages]
            x=tk.apply_chat_template(a[:1],tokenize=True,add_generation_prompt=True)
            if any(t[:len(x)]!=x or t[-1]!=tk.eos_token_id or len(t)<=len(x) for t in y):continue
            sizes=[len(t) for t in y]
            if max(sum(sizes[:2]),sum(sizes[2:]))>384:continue
            if len({tuple(t) for t in y})!=4 or any(tk.bos_token_id in t for t in y):continue
            records.append(dict(index=len(records),source=src,tag=tag(z),nov=q[z][:2],feb4=r[z][:2],
                            h=H(y),prefix=len(x),lengths=[len(t)-len(x) for t in y]))
            database.append((len(x),y));n+=1
            if n==16:break
        log.append([src,len(pool),n])
    assert len(records)>0
    dump('matched.json',dict(records=records,counts=log))
    torch.save(database,'matched.pt');print(log,flush=True)
def packrows(data):
    ids=[];pos=[];ends=[];labels=[];spans=[];blocks=[];iw=[]
    for num,(n,seqs) in enumerate(data):
        for j,seq in enumerate(seqs):
            left=len(ids);l=len(seq)-1
            ids+=seq[:-1];pos+=list(range(l));blocks.append((left,l))
            starts=len(ends)
            ends+=list(range(left+n-1,left+l));labels+=seq[n:]
            spans.append((starts,len(ends)));iw.append(num)
    t=torch.tensor([ids]);p=torch.tensor([pos]);labels=torch.tensor(labels)
    m=torch.full((1,1,len(ids),len(ids)),torch.finfo(torch.float32).min)
    for s,l in blocks:
        m[0,0,s:s+l,s:s+l]=torch.full((l,l),torch.finfo(torch.float32).min).triu(1)
    assert sum(j-i for i,j in spans)==len(labels)
    return t,p,m,ends,labels,spans
def logprob(net,hidden,y):
    # Compute normalization over the complete vocabulary, never just the response tokens.
    q=[]
    for h,v in zip(hidden.split(128),y.split(128)):
        z=net.lm_head(h)
        q.append(z.gather(1,v[:,None]).squeeze(1)-z.logsumexp(1))
    return torch.cat(q)
def measure(net,data):
    t,p,m,ix,y,span=packrows(data)
    h=net.model(input_ids=t,position_ids=p,attention_mask=m,use_cache=False).last_hidden_state[0,ix]
    z=logprob(net,h,y)
    return torch.stack([z[a:b].mean() for a,b in span])
def check_model(net,data,i):
    n,seqs=data
    seq=seqs[i]
    h=net.model(input_ids=torch.tensor([seq]),use_cache=False).last_hidden_state[0,n-1:-1]
    return float(logprob(net,h,torch.tensor(seq[n:])).mean())
def run(s):
    data=torch.load('matched.pt',weights_only=True)
    net=model(s);start=time.monotonic();rec=[]
    for i,chunk in enumerate(data):
        vals=measure(net,[chunk]).tolist()
        assert len(vals)==4 and all(map(math.isfinite,vals))
        err=None
        if i%7==0:
            idx=(i//7)%4
            err=abs(vals[idx]-check_model(net,chunk,idx))
            assert err<.001
        rec.append(dict(index=i,mean=vals,check=err))
        if i%4==0:print(s,i,round(time.monotonic()-start,1),flush=True)
    dump('paired-'+s+'.json',rec)
if __name__=='__main__':create() if sys.argv[1]=='prepare' else run(sys.argv[1])
