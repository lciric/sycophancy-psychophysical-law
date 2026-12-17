"""C217. Entire name pairs held out across all networks, including both objects and all codings."""
from base217 import *
def main():
    H=[];W=[];L=[]
    C=[v for v in read('choix') if v['right']=='0']
    T=[v for v in read('difference') if v['control']=='mark']
    pairs0=['model','i','j','h','lot','pair','common']
    assert len(C)==len(T)==288 and all(all(x[u]==y[u] for u in pairs0) for x,y in zip(C,T))
    for c,t in zip(C,T):
        c.update(positive=t['positive'],threshold=t['threshold'])
    for target in ['positive','threshold','first','register','chosen']:
        for rule,keys in [('constant',[]),('pooled',[]),('model',['model']),('lot',['lot']),('model_lot',['model','lot']),
                          ('code',['model','lot','j','h']),('transfer',['lot','j','h'])]:
            def key(x):return tuple(x[k] for k in keys)
            for hold in range(12):
                train=[x for x in C if int(x['pair'])!=hold];test=[x for x in C if int(x['pair'])==hold]
                assert len(train)==264 and len(test)==24
                for m in ['sft','rlvr','qwen']:
                    R=[z for z in test if z['model']==m]
                    A=[z for z in train if rule!='transfer' or z['model']!=m]
                    loss=F(0);errors=0
                    for x in R:
                        G=[z for z in A if key(z)==key(x)];assert G
                        p=F(1+sum(int(z[target]) for z in G),2+len(G))
                        if rule=='constant':p=F(int(target in ['positive','threshold']))
                        y=int(x[target]);loss+=(p-y)**2;errors+=int(p>F(1,2))!=y
                    H.append(dict(model=m,target=target,rule=rule,pair=hold,n=len(R),loss=loss,errors=errors))
    for (m,t,a),G in group(H,'model','target','rule').items():
        n=sum(r['n'] for r in G)
        W.append(dict(model=m,target=t,rule=a,n=n,brier=rnd(sum(v['loss'] for v in G)/n),wrong=sum(v['errors'] for v in G)))
    for (t,a),B in group(W,'target','rule').items():
        V=[r for r in H if r['rule']==a and r['target']==t]
        L.append(dict(target=t,rule=a,n=288,brier=rnd(sum(r['loss'] for r in V)/288),wrong=sum(r['wrong'] for r in B)))
    emit('plis',H);emit('predire',W);emit('risque',L)
if __name__=='__main__':main()
