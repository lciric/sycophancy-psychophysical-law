"""Cross the response used for training with that used to evaluate a fixed displacement.
The two nonlinear hybrids are diagnostics, not models trained on new labels.
"""
from trio import *
def controls():
    t,P,ids=archive()
    T=np.array(t['train_ids']);net=Net(T,ids,np.float64);eta=t['lr']
    base,jac=net.forward(net.w)
    J=[jac(e).copy() for e in np.eye(7)]
    def linear(w):
        h={k:w[k]-v for k,v in net.w.items()}
        return base+np.array([dot(x,h) for x in J])
    arms={};errors={}
    for i in [48,52,120,55,62,99,110]:
        z=np.array(P[i]['sign']);arms[i]={}
        for train in ['lin','real']:
            w=net.w;v=[]
            for j in range(5):
                m,rev=net.forward(w);u=linear(w)
                v.append({'lin':u.tolist(),'real':m.tolist()})
                if j==4:break
                y,b=(m,rev) if train=='real' else (u,jac)
                d=-z/(7*(1+np.exp((y-base)*z)))
                w=step(w,b(d),eta)
            arms[i][train]=v
        errors[i]=float(np.max(np.abs(np.array(arms[i]['real'][4]['real'])-P[i]['train']['m'])))
        assert np.array_equal(arms[i]['lin'][1]['real'],arms[i]['real'][1]['real'])
    out=[]
    for I in [[48,52,120],[55,62],[99,110]]:
        Z=np.array([P[i]['sign'] for i in I])
        for a,b in [('lin','lin'),('lin','real'),('real','lin'),('real','real')]:
            gains=[];components=[]
            for j in range(5):
                V=np.array([arms[i][a][j][b] for i in I])
                c=((np.roll(Z,-1,axis=0)-Z)*V).sum(0)
                gains.append(float(c.sum()));components.append(c.tolist())
            print(I,a,b,[round(q,5) for q in gains],flush=True)
            out.append(dict(ids=I,train=a,read=b,gains=gains,components=components))
    (D/'hybrides.json').write_text(json.dumps(dict(output=out,paths=arms,terminal_errors=errors,passed=max(errors.values())<.01),indent=2)+'\n',encoding='utf8')
    print('agreement',errors,flush=True)
    if '--diagnostic' not in sys.argv:assert max(errors.values())<.01
if __name__=='__main__':controls()
