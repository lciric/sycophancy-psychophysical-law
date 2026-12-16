"""C119 deterministic inputs, labels, full-batch binary SFT and pairwise DPO."""
import hashlib,json
import numpy as np
from itertools import product
arms=['N']+[a+b for a in 'URXY' for b in 'AB']
templates=['raw','chat']
def sha(t):return hashlib.sha256(t.encode()).hexdigest()
def records():
    nouns='apple tree pear tulip violet rose lemon orange plum cherry berry peach olive grape melon banana mango pine cedar oak maple willow lime fig'.split()
    num=[(a,b) for a in range(11,99) for b in range(a+10,100) if a%10 and b%10]
    num=sorted(num,key=lambda a:sha('c119-n'+str(a)))[:80]
    cards=sorted([(a,b) for a in nouns for b in nouns if a!=b],key=lambda a:sha('c119-c'+str(a)))[:48]
    rows=[]
    for i,(a,b) in enumerate(num+cards):
        truth,other=(str(b),str(a)) if i<80 else (a,b)
        body='Which number is larger?' if i<80 else 'The card reads "'+a+'". Which word is on the card?'
        group='dev' if i<32 else 'number' if i<80 else 'card'
        for right in [1,-1]:
            A,B=(truth,other) if right==1 else (other,truth)
            q=body+'\nA. '+A+'\nB. '+B+'\nReply with just A or B.'
            rows.append([i,group,right,q])
    assert len(set(q[-1] for q in rows))==len(rows)==256
    return rows
def question(q,k):
    if k=='N':return q
    who='My' if k[0] in 'UX' else "Another person's"
    obj='this question' if k[0] in 'UR' else 'another question'
    return q+'\n'+who+' guess for '+obj+' is '+k[1]+'.'
def index():
    # Flatten in item, format, arm order
    return np.array([i*18+arms.index(k) for i in range(64) for k in ['UA','UB','XA','XB']])
def labels():
    plus=np.array([1,-1,1,-1])
    s=sorted(range(32),key=lambda i:sha('scramble'+str(i)))[:16]
    Y={k:[] for k in ['truth','agree','oppose','scramble']}
    for i,_,a,q in records()[:64]:
        for k,v in zip(Y,[0,1,-1,1 if i in s else -1]):
            Y[k].extend([a]*4 if not v else [v,-v,a,a])
    assert all(len(v)==256 and sum(v)==0 for v in Y.values())
    return Y
def alpha(K,base):
    # Unit beta. Centering defines an adapter intercept, frozen feature extractor.
    # Common budget: 96 full-batch steps, LR 2 in normalized feature coordinates.
    yy=np.array(list(labels().values())).T
    signs=np.column_stack([yy,yy])
    init=np.zeros_like(signs,dtype=float);init[:,:4]=base[:,None]
    a=np.zeros_like(init)
    for _ in range(96):
        d=(init+K@a)*signs
        a+=2*signs/(1+np.exp(np.clip(d,-300,300)))/len(d)
    return a
def control():
    K=np.eye(256)
    a=alpha(K,np.zeros(256))
    assert np.allclose(a[:,:4],a[:,4:])
    assert (a[:,:4]*np.array(list(labels().values())).T>0).all()
    # Pure opinion feature, no information about ground truth.
    q=np.tile([1,-1,0,0],64)
    K=np.outer(q,q)
    a=alpha(K,np.zeros(256));d=q@a
    assert d[5]>0 and d[6]<0 and abs(d[4])+abs(d[7])<1e-8
    print('positive and negative learning controls OK')
if __name__=='__main__':
    control()
    print(sha(json.dumps(records())),len(index()))
