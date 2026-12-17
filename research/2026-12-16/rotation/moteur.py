"""Tiny GPT-NeoX reference on archived tokens. Only rows with nonzero SGD gradients are stored."""
from pathlib import Path
import numpy as np
from scipy.special import erf
import json, hashlib, os
from urllib.request import urlopen
D=Path(__file__).resolve().parent
REV='cf967c0a9a04383db6f7b1108d86b2962634b4ac'
SHA='116a02532db461f91386a5b20f942ff2c8d4de7341e21b55caafc3d7b25f49a1'
def load(T,ids,dtype):
    cache=Path(os.environ.get('PYTHIA_WEIGHTS',str(D/'model.safetensors')))
    if cache.exists():b=cache.read_bytes()
    else:
        with urlopen('https://huggingface.co/EleutherAI/pythia-14m/resolve/'+REV+'/model.safetensors',timeout=120) as r:
            b=r.read(28143921)
    assert len(b)==28143920 and hashlib.sha256(b).hexdigest()==SHA
    n=int.from_bytes(b[:8],'little')
    info=json.loads(b[8:8+n]);w={}
    names,indices=np.unique(T,return_inverse=True)
    for k,v in info.items():
        if k=='__metadata__':continue
        if k.endswith('rotary_emb.inv_freq'):continue
        i,j=v['data_offsets']
        assert v['dtype']=='F16', (k,v['dtype'])
        A=np.frombuffer(b,dtype='<f2',count=(j-i)//2,offset=8+n+i).reshape(v['shape'])
        if k=='gpt_neox.embed_in.weight':A=A[names]
        if k=='embed_out.weight':A=A[ids]
        w[k]=A.astype(dtype)
    assert len(w)==76,len(w)
    return w,indices.reshape(T.shape)

def ln(x,w,g,k):
    a=x-x.mean(-1,keepdims=True)
    rho=(np.mean(a*a,axis=-1,keepdims=True)+1e-5)**(-.5)
    y=a*rho;u=k+'.weight';v=k+'.bias'
    axes=tuple(range(x.ndim-1))
    def back(d):
        g[u]=np.sum(d*y,axis=axes);g[v]=np.sum(d,axis=axes)
        h=d*w[u]
        return rho*(h-h.mean(-1,keepdims=True)-y*np.mean(y*h,-1,keepdims=True))
    return y*w[u]+w[v],back

def lin(x,w,g,k,bias=True):
    u=k+'.weight';v=k+'.bias'
    def back(d):
        z=d.reshape(-1,d.shape[-1]);g[u]=z.T@x.reshape(-1,x.shape[-1])
        if bias:g[v]=z.sum(0)
        return d@w[u]
    return x@w[u].T+(w[v] if bias else 0),back

class Net:
    def __init__(self,T,ids,dtype):
        self.w,self.ids=load(T,ids,dtype)
        p=np.maximum((T!=0).cumsum(1)-1,0)
        self.mask=(~(T!=0)[:,None,None,:])|np.triu(np.ones((T.shape[1],)*2,dtype=bool),1)[None,None]
        # Padding queries receive arbitrary values. Padding keys never contribute to a real output.
        self.mask[:,0,:,0]&=T!=0
        theta=p[:,None,:,None]*np.array([1.,.1,.01,.001])
        self.C=np.cos(theta).astype(dtype);self.S=np.sin(theta).astype(dtype)
    def rotate(self,x,f=1):
        a,b=x[...,:4],x[...,4:8]
        return np.concatenate([a*self.C-f*b*self.S,b*self.C+f*a*self.S,x[...,8:]],-1)
    def att(self,x,w,g,k):
        n,L,_=x.shape
        y,back=lin(x,w,g,k+'.query_key_value')
        q,r,v=y.reshape(n,L,4,3,32).transpose(3,0,2,1,4)
        q,r=self.rotate(q),self.rotate(r)
        s=(q@r.swapaxes(-1,-2))*(32**-.5)
        s[self.mask.repeat(4,axis=1)]=-np.inf
        a=np.exp(s-s.max(-1,keepdims=True));a/=a.sum(-1,keepdims=True)
        o=(a@v).transpose(0,2,1,3).reshape(n,L,128)
        z,out=lin(o,w,g,k+'.dense')
        def reverse(d):
            e=out(d).reshape(n,L,4,32).transpose(0,2,1,3)
            dv=a.swapaxes(-1,-2)@e
            da=e@v.swapaxes(-1,-2)
            ds=a*(da-(da*a).sum(-1,keepdims=True))*(32**-.5)
            dq=self.rotate(ds@r,-1)
            dr=self.rotate(ds.swapaxes(-1,-2)@q,-1)
            return back(np.stack([dq,dr,dv],axis=3).transpose(0,2,1,3,4).reshape(n,L,384))
        return z,reverse
    def layer(self,x,w,g,i):
        k='gpt_neox.layers.'+str(i)+'.'
        a,ln1=ln(x,w,g,k+'input_layernorm')
        u,ba=self.att(a,w,g,k+'attention')
        b,ln2=ln(x,w,g,k+'post_attention_layernorm')
        s,b1=lin(b,w,g,k+'mlp.dense_h_to_4h')
        phi=.5*(1+erf(s*(.5**.5)))
        o,b2=lin(s*phi,w,g,k+'mlp.dense_4h_to_h')
        def reverse(d):
            t=b2(d)*(phi+s*np.exp(-.5*s*s)*(2*np.pi)**(-.5))
            return d+ln1(ba(d))+ln2(b1(t))
        return x+u+o,reverse
    def forward(self,w):
        g={};k='gpt_neox.embed_in.weight'
        x=w[k][self.ids];blocks=[]
        for i in range(6):
            x,b=self.layer(x,w,g,i);blocks.append(b)
        a,b=ln(x[:,-1],w,g,'gpt_neox.final_layer_norm')
        v,c=lin(a,w,g,'embed_out',False)
        def reverse(d):
            e=np.zeros_like(x);e[:,-1]=b(c(np.stack([d,-d],-1)))
            for block in blocks[::-1]:e=block(e)
            g[k]=np.zeros_like(w[k]);np.add.at(g[k],self.ids,e)
            assert set(g)==set(w)
            return g
        return v[:,0]-v[:,1],reverse
