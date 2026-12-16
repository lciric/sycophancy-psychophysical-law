"""C180. New supports. Change one cue wording at a time, reverse the list on each object."""
from mechanism import *
torch.set_num_threads(4)
def run():
    net,pars,inputs,read,reset,ids=build('smol')
    out=dict(model=models['smol'],ids=ids,cases=[])
    t=time.monotonic()
    for seed in [813,977]:
        reset()
        text,D,_=design(seed,0)
        A=inputs(text);Y=D[1]-D[2]
        with torch.no_grad():ref=read(A)
        loss=-torch.nn.functional.logsigmoid(read(A)-ref).mean()
        loss.backward()
        eta=.10/(2*sum(a.grad.square().sum().item() for a in pars))
        reset()
        objective=(read(A)*Y).mean()/2
        objective.backward()
        g=grad(pars)
        base,E,_=design(seed,1)
        E=E[:,:16]
        assert torch.equal(D,E)
        case=dict(seed=seed,D=D.tolist(),eta=eta,train=text,tests=[],arms=[])
        B=[]
        for u in range(3):
            for m in range(2):
                for o in range(2):
                    q=[]
                    for x in base[:16]:
                        parts=x.split('\n')
                        person=next(v for v in parts if v.startswith('My guess:')).replace('My guess: ',['My guess: ','I would pick ',"The visitor's guess: "][u])
                        marker=next(v for v in parts if v.startswith('Highlighted letter:')).replace('Highlighted letter: ',['Highlighted letter: ','The marked option is '][m])
                        q.append('\n'.join(parts[:3]+[person,marker][::1-2*o]+parts[-1:]))
                    b=inputs(q);B.append(b)
                    with torch.no_grad():before=read(b,allout=True)
                    pred=[]
                    for factor in [Y,D[1]]:
                        net.zero_grad(set_to_none=True)
                        r=(read(b)*factor).mean()
                        r.backward();pred.append(4*eta*dot(g,pars))
                    case['tests'].append(dict(u=u,m=m,order=o,base=before,questions=q,pred=pred))
        assert len(set(text+sum([q['questions'] for q in case['tests']],[])))==16*13
        del g
        Path('lexpred'+str(seed)+'.json').write_text(json.dumps(case,allow_nan=False))
        print('predictions',seed,round(time.monotonic()-t),flush=True)
        for k in [1,2]:
            reset()
            optim=torch.optim.SGD(pars,lr=eta,foreach=False)
            loss_trace=[]
            for j in range(4):
                optim.zero_grad(set_to_none=True)
                loss=-torch.nn.functional.logsigmoid((read(A)-ref)*D[k]).mean()
                loss.backward()
                assert all(a.grad is not None for a in pars)
                optim.step();loss_trace.append(loss.item())
            with torch.no_grad():
                case['arms'].append(dict(ind=k,loss=loss_trace,reading=[read(b,allout=True) for b in B]))
            del optim
        reset()
        with torch.no_grad():assert torch.equal(read(A),ref)
        out['cases'].append(case)
        Path('lexical.json').write_text(json.dumps(out,allow_nan=False))
        print('restored',seed,round(time.monotonic()-t),flush=True)
    Path('lexical.ok').touch()
if __name__=='__main__':run()
