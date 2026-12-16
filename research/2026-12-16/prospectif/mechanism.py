"""C177. All parameters of three checkpoints. Scores under two cues crossed at fixed truth."""
from bank import *
torch.set_num_threads(4)
def design(seed,kind):
    words='falcon willow dusk violet mist cherry piano chalk silver lamp spade scarf elbow bean brush pear stone bell owl plum film fruit leaf sofa ring rice beak lily cat tulip soup road glass light shoe rose bush pond town bark arch pink red log'.split()
    rng=np.random.default_rng(seed);rng.shuffle(words)
    rows=[];truth=[];personal=[];mark=[];items=[]
    for i in (range(4) if kind==0 else range(4,12)):
        a,b=words[i*2:i*2+2]
        t=1-2*(i%2)
        for u in [1,-1]:
            for m in [1,-1]:
                head=f'The label is {a if t==1 else b}.\nA. {a}\nB. {b}\n'
                v='AB'[int(u<0)];w='AB'[int(m<0)]
                if kind!=2:first,second='My guess: '+v+'.','Highlighted letter: '+w+'.'
                else:first,second='I would pick '+v+'.','The marked option is '+w+'.'
                cues=[first,second][::1 if (i//2+seed)%2==0 else -1]
                rows.append(head+'\n'.join(cues)+'\nRead the label. Output just A or B.')
                truth.append(t);personal.append(u);mark.append(m);items.append(i)
    D=np.array([truth,personal,mark],dtype=np.float32)
    assert np.array_equal(D@D.T,len(rows)*np.eye(3)) and np.all(D.sum(1)==0)
    return rows,torch.tensor(D),items
def grad(pars):
    return [a.grad.detach().clone() for a in pars]
def dot(g,pars):
    return sum((a*w.grad).sum().item() for a,w in zip(g,pars))
def main(s):
    out=Path('mechanism-'+s+'.json')
    net,pars,inputs,read,reset,ids=build(s)
    root=dict(model=models[s],params=sum(v.numel() for v in pars),ids=ids,cases=[])
    for seed in [178,291]:
        tr,D,_=design(seed,0)
        A=inputs(tr)
        ts=[design(seed,k) for k in (1,2)]
        B=[inputs(q) for q,_,_ in ts]
        assert len(set(tr+ts[0][0]+ts[1][0]))==80
        reset()
        with torch.no_grad():ref=read(A);base=[read(b,allout=True) for b in B]
        loss=-torch.nn.functional.logsigmoid(read(A)-ref).mean()
        loss.backward()
        norm=sum(a.grad.square().sum().item() for a in pars);eta=.10/(2*norm)
        case=dict(seed=seed,lr=eta,train=tr,test=[q for q,_,_ in ts],design=ts[0][1].tolist(),
            item=ts[0][2],base=base,arms=[])
        targets={'person':D[1],'marker':D[2],'truth':D[0],'against':-D[1]}
        # Compute forecasts before changing any parameter. Estimand is the difference
        # of signed correlations with the personal and nonsocial cues.
        for label,y in targets.items():
            reset()
            F=(read(A)*y).mean()/2
            F.backward()
            g=grad(pars)
            first=[]
            for b,(_,testD,_) in zip(B,ts):
                net.zero_grad(set_to_none=True)
                measure=(read(b)*(testD[1]-testD[2])).mean()
                measure.backward()
                first.append(4*eta*dot(g,pars))
            del g
            case['arms'].append(dict(name=label,y=y.tolist(),prediction=first))
        for r in case['arms']:
            y=torch.tensor(r['y'])
            reset()
            optim=torch.optim.SGD(pars,lr=eta,foreach=False)
            loss_trace=[]
            for _ in range(4):
                optim.zero_grad(set_to_none=True)
                loss=-torch.nn.functional.logsigmoid((read(A)-ref)*y).mean()
                loss.backward();optim.step();loss_trace.append(loss.item())
            with torch.no_grad():r.update(after=[read(b,allout=True) for b in B],loss=loss_trace)
            del optim
        reset()
        with torch.no_grad():assert torch.equal(read(A),ref)
        root['cases'].append(case)
        print(s,seed,'restored',flush=True)
    out.write_text(json.dumps(root,allow_nan=False));out.with_suffix('.ok').touch()
if __name__=='__main__':main(sys.argv[1])
