"""Secondary high-precision check of all root brackets. Decimal exponentials, not interval arithmetic."""
from depart import *
from decimal import Decimal as E,localcontext
def evaluate(x,a,k,b):
    # Positive scaling cancels the leading exponent in a near-zero tail.
    with localcontext() as ctx:
        ctx.prec=64
        v=Counter()
        for u,w in zip(x,a):
            v[abs(E.from_float(float(u)))]+=sg(u)*int(w)
        v={s:w for s,w in v.items() if w}
        l=sum(v.values());r=E(0) if l else min(v)
        z=E(k)/E(b)
        return E(l)-2*sum(w*(-(s-r)*z).exp()/(1+(-s*z).exp()) for s,w in v.items())
def verify_edges(x,a,t):
    j,k,b=[int(t[f]) for f in ('lo','hi','unit')]
    assert k==j+1 and b==1<<40
    u,v=evaluate(x,a,j,b),evaluate(x,a,k,b)
    assert sg(u)==int(t['left'])==-sg(v)==-int(t['right'])
    return min(abs(u),abs(v))
def main():
    from roles import raw
    edges=read('racines');A=[];K=[];t0=[]
    for i,(meta,x,a) in enumerate(data()):
        z=[v for v in edges if int(v['row'])==i]
        t0.extend(verify_edges(x,a,v) for v in z)
        if len(z)>1:
            for n,m in [(1,10),(1,4),(1,2),(3,4),(1,1),(2,1),(4,1),(8,1)]:
                t=E(n)/E(m);s=np.tanh(np.asarray(x)/(2*float(t)))
                K.append(dict(row=i,**meta,temp=str(t),effect=fmt(a@s/4)))
    assert len(t0)==len(edges)
    R,_,_=raw();t1=[]
    for s in read('seuils'):
        net,role=s['model'],s['role']
        k='-'.join(s[j] for j in ('body','cue','where'))+'-'
        x=[];a=[]
        nets=[net] if net in R else ['rlvr','qwen' if net=='cross' else 'sft']
        for j,q in enumerate(nets):
            for h,z in enumerate(['self'] if role=='only' else ['self',role]):
                x.extend(R[q][0][k+z])
                a.extend([(-1)**(h+j)]*48)
        t1.append(verify_edges(x,a,s))
    for label,t in [('interventions',t0),('statut',t1)]:
        A.append(dict(label=label,brackets=len(t),min_abs=fmt(min(t))))
    save('verification',A);save('doubles',K)
    print(A)
if __name__=='__main__':main()
