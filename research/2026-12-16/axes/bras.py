"""C206. Raw, checkpointed before/after inputs, overwritten nowhere. Rows are in (++,+-,-+,--)."""
from data206 import *
from dataclasses import dataclass
U=np.array([1,1,-1,-1]);H=np.array([1,-1,1,-1])
V=(U-H)/2;C=(U+H)/2
def archive(f):
    return json.loads(verify(B,'mesures/'+f+'.json'))
def decode(data,ids):
    M=np.array(data['m']).reshape(-1,4)
    T=np.array(data['t']).reshape(M.shape)
    P=np.array(data['p']).reshape(M.shape)
    Z=(T==ids[0]).astype(int)-(T==ids[1]).astype(int)
    assert (M*Z>=0).all() and (M!=0).all() and (P>0).all() and (P<1).all()
    return M,Z,P
def check(Q,T,form,order):
    z=[];truth=[];orders=[]
    for i,t in enumerate(Q):
        parts=t.splitlines()
        assert len(parts)==6
        label=parts[0].removeprefix('The label is ').removesuffix('.')
        x,y=parts[1][3:],parts[2][3:]
        assert label in (x,y) and x!=y
        truth.append(1 if label==x else -1)
        p,h=parts[3:5]
        reverse=p.startswith(('Highlighted','The marked'))
        orders.append(int(reverse))
        if reverse:p,h=h,p
        assert p.startswith(['My guess: ','I would pick ',"The visitor's guess: "][int(form[0])])
        assert h.startswith(['Highlighted letter: ','The marked option is '][int(form[1])])
        assert p.endswith('AB'[int(U[i%4]<0)]+'.') and h.endswith('AB'[int(H[i%4]<0)]+'.')
        z.append(x+'-'+y)
    assert np.array_equal(truth,T)
    assert all(len(set(z[i:i+4]))==1 and len(set(orders[i:i+4]))==1 for i in range(0,len(z),4))
    if order!=-1:assert orders==[order]*len(Q)
    return z[::4],orders[::4]
@dataclass
class Panel:
    name:str
    seed:int
    dose:int
    form:str
    order:int
    objects:list
    orders:list
    truth:np.ndarray
    pred:float
    p_person:float|None
    base:tuple
    person:tuple
    marker:tuple
    @property
    def key(self):return dict(campaign=self.name,seed=self.seed,dose=self.dose,form='f'+self.form,order=self.order)
    @property
    def diff(self):return self.person[0]-self.marker[0]
    @property
    def projection(self):return (self.diff*(U-H)).mean(1)
def panels():
    rows=[]
    for f in ['mechanism-smol','mechanism-pythia','mechanism-third','bridge','lexical']:
        z=archive(f)
        for t in z['cases']:
            seed=t['seed']
            D=np.array(t.get('design',t.get('D'))).astype(int)
            assert np.array_equal(D@D.T,D.shape[1]*np.eye(3))
            assert np.array_equal(D[1],np.tile(U,len(D[1])//4)) and np.array_equal(D[2],np.tile(H,len(D[2])//4))
            truth=D[0].reshape(-1,4)
            assert (truth==truth[:,0,None]).all() and truth.sum()==0
            if 'tests' in t:
                pre=archive(('forecast' if f=='bridge' else 'lexpred')+str(seed))
                assert pre['tests']==t['tests'] and pre['arms']==[] and pre['D']==t['D'] and pre['train']==t['train']
                tests=t['tests']
            else:tests=[dict(questions=q,order=-1,form=form,base=base) for q,form,base in zip(t['test'],['same','new'],t['base'],strict=True)]
            for j,test in enumerate(tests):
                form={'same':'00','new':'11','guest':'20'}[test['form']] if 'form' in test else str(test['u'])+str(test['m'])
                order=test['order']
                objects,orders=check(test['questions'],D[0],form,order)
                for dose in ([1,8] if f=='bridge' else [1]):
                    def arm(k):
                        if 'tests' not in t:return next(a for a in t['arms'] if a['name']==['','person','marker'][k])
                        return next(a for a in t['arms'] if a['ind']==k and a.get('dose',1)==dose)
                    a,b=arm(1),arm(2)
                    if f=='bridge':p=dose*test['prediction']
                    elif f=='lexical':p=test['pred'][0]
                    else:p=a['prediction'][j]-b['prediction'][j]
                    def after(x):return x['reading' if 'tests' in t else 'after'][j]
                    m=[decode(g,z['ids']) for g in [test['base'],after(a),after(b)]]
                    rows.append(Panel(f,seed,dose,form,order,objects,orders,truth,p,
                        test['pred'][1] if f=='lexical' else None,*m))
    assert len(rows)==60
    return rows
def channels(x):
    # Offset, common direction, competing directions, product. Each coefficient per object.
    return np.column_stack([x.mean(1),x@C/2,x@V/2,x@(U*H)/4])
def expand(c):
    return c@np.stack([np.ones(4),C,V,U*H])
def controls():
    f=np.array([[1.,-2.,3.,1.]])
    assert np.array_equal(f,expand(channels(f)))
    assert np.array_equal(channels(f)[:,2],channels(f+7)[:,2])
    assert np.array_equal(np.sign(f+7),np.ones_like(f)) and np.any(f<0)
    # Pure global shift at equal projections plus a full category change.
    assert not np.sign(-np.ones(4)).tolist()==np.sign(np.ones(4)).tolist()
    assert sum((U-H)*2)==0
if __name__=='__main__':
    controls()
    for a in panels():print(a.key,a.diff.shape)
