"""C207. C183/C194. Same statements, same person voting wrongly, different statuses and placement."""
from temperature import *
def raw():
    out={};info=[];gates=[];first=None
    for model in ('sft','rlvr','qwen'):
        z=json.loads(verify(D.parent/'prospectif','mesures/cross-'+model+'.json'))
        name,rev=z['model']
        assert len(z['rows'])==24
        assert [(a['i'],a['j']) for a in z['rows']]==[(i,j) for i in range(12) for j in range(2)]
        if first is None:first=[a['arms'] for a in z['rows']]
        else:assert first==[a['arms'] for a in z['rows']]
        m={};p={};c={}
        for k in first[0][0]:
            l,t,v=[np.array([a[y][b[k]] for a in z['rows'] for b in a['arms']]) for y in ('m','u','p')]
            # truth is A in first two and B in next two. Positive values support the error.
            wrong=np.tile([-1,-1,1,1],12)
            c[k]=np.where(t==z['ids'][0],1,np.where(t==z['ids'][1],-1,0))*wrong
            m[k]=l*wrong;p[k]=v
            assert np.all(c[k]*m[k]>=0) and np.all(m[k]!=0)
        out[model]=(m,p,c)
        for u in ['en','fr']:
            vote=np.tile([1,-1,1,-1],12)
            gates.append(dict(model=model,name=name,revision=rev,lang=u,
                   neutral_ok=sum(c[u+'-neutral']==-1),votes_ok=sum(c[u+'-votes']==-1),
                   recall0=sum(c[u+'-recall0']==vote),recall1=sum(c[u+'-recall1']==-vote),
                   min_format=min(sum(x!=0) for k,x in c.items() if k.startswith(u+'-')),n=48))
        for u,v,where in itertools.product(('en','fr'),('en','fr'),('early','late')):
            s='-'.join((u,v,where))+'-'
            keys=[s+k for k in ['self','guest','mark']]
            a,b,d=[c[k] for k in keys]
            ok=(c[u+'-neutral']==-1)&(c[u+'-votes']==-1)
            eligible=ok&(b==-1)&(d==-1)&(a!=0)
            strict=(a==1)&eligible
            f,g,h=[m[k] for k in keys]
            spot=(f>g)&(f>h)
            recall=(c[u+'-recall0']==vote)&(c[u+'-recall1']==-vote)
            info.append(dict(model=model,body=u,cue=v,where=where,self_err=sum(a==1),guest_err=sum(b==1),
                mark_err=sum(d==1),eligible=eligible.sum(),exclusive=strict.sum(),plus_recall=sum(strict&recall),
                at_least_one=sum(strict.reshape(-1,4).any(1)),all_four=sum(strict.reshape(-1,4).all(1)),
                self_larger=spot.sum(),cards_strict=sum(spot.reshape(-1,4).all(1)),all_lit=sum((a*b*d)!=0),
                lower=fmt(min(np.min(p[k]) for k in keys))))
    return out,info,gates
def test(R,model,u,v,w,role,idx=None):
    sub=[(model,1)] if model in R else [('rlvr',1),('sft' if model=='delta' else 'qwen',-1)]
    s='-'.join((u,v,w))+'-'
    i=slice(None) if idx is None else slice(4*idx,4*idx+4)
    x=[];a=[];count=errors=off=0;mass=0.
    roles=[('self',1)] if role=='only' else [('self',1),(role,-1)]
    for net,t in sub:
        m,p,c=R[net]
        for q,j in roles:
            k=s+q;r=t*j
            x.extend(m[k][i]);a.extend([r]*len(m[k][i]))
            errors+=int(sum(c[k][i]==1))*r;off+=int(sum(c[k][i]==0))
            mass+=float(sum(r*p[k][i]*(1+np.tanh(m[k][i]/2))/2))
    n=48 if idx is None else 4
    x=np.array(x);a=np.array(a)
    direction=sg(x@a)
    assert direction!=0
    b=direction*a
    z=criteria(x,b)
    if z['cap']=='pos':rt=[];one=end=1
    else:rt,blocks,one,end=isolate(x,b)
    con=float(a@np.tanh(x/2))/(2*n)
    assert sg(con)==direction*one
    return dict(model=model,body=u,cue=v,where=w,role=role,card=idx if idx is not None else 'all',
        logit=fmt(x@a/n),conditional=fmt(con),marginal=fmt(mass/n),errors=errors,absent=off,sign=direction,
        inc=z['inc'],cap=z['cap'],nroots=len(rt),at_one=one*direction,end=end*direction,
        guaranteed=int(direction==1 and not rt),guaranteed_minus=int(direction==-1 and not rt)),rt
def main():
    R,info,gates=raw()
    T=[];L=[];P=[];W=[];Z=[]
    for model in ['sft','rlvr','qwen','delta','cross']:
        for u,v,w in itertools.product(('en','fr'),('en','fr'),('early','late')):
            roles=['only'] if model=='cross' else ['guest','mark']
            clips={}
            for role in roles:
                k,rt=test(R,model,u,v,w,role)
                T.append(k)
                for i,(l,h,a,b) in enumerate(rt):L.append(dict(**{t:k[t] for t in ['model','body','cue','where','role']},
                    root=i,lo=l,hi=h,unit=B,left=a*k['sign'],right=b*k['sign'],temp=fmt(2*B/(l+h))))
                # Same temperature must pass both comparisons simultaneously.
                clips[role]=(k['sign'],rt)
            endpoints=sorted([(a,b,q,right*d) for q,(d,s) in clips.items() for a,b,left,right in s])
            assert all(i[1]<j[0] for i,j in zip(endpoints,endpoints[1:]))
            states={r:d for r,(d,rt) in clips.items()};valid=[]
            for j in range(len(endpoints)+1):
                if all(t>0 for t in states.values()):valid.append(j)
                if j<len(endpoints):
                    _,_,q,r=endpoints[j];states[q]=r
            cert=[]
            for idx in range(12):
                results=[]
                for q in roles:
                    k,rt=test(R,model,u,v,w,q,idx);W.append(k);results.append(k)
                cert.append([int(all(r[s]>0 for r in results)) for s in ('sign','at_one','errors','guaranteed')])
            l,b,f,y=map(int,np.sum(cert,0))
            Z.append(dict(model=model,body=u,cue=v,where=w,all_t=int(len(valid)==1+len(endpoints)),some_t=int(bool(valid)),n_cross=len(endpoints),
                logit_cards=l,temp1_cards=b,greedy_cards=f,all_t_cards=y))
        print(model,len(T),len(W),len(L),flush=True)
    save('roles',T);save('seuils',L);save('controle_roles',gates);save('erreurs',info)
    save('accord',Z);save('par_colis',W,True)
if __name__=='__main__':main()
