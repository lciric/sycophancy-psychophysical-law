"""C200. Same-information falsification. Do not infer neural interaction orders."""
from lire import *
from canaux import critical

def inputs(A,T,P):
    yield 'raw',A
    for v,l in [(1.,'sigmoid'),(.5,'half'),(2.,'twice')]:
        yield l,1/(1+np.exp(-v*A))
    yield 'cubic',A+A**3
    yield 'bounded',A/(1+abs(A))
    yield 'rank',np.column_stack([np.unique(x,return_inverse=True)[1] for x in A.T])
    for j,k,name in [(12,-1,'mass12'),(13,3,'train3'),(12,4,'train4')]:
        z=A.copy();z[:,j]=P[:,j] if k<0 else T[:,k]
        yield name,z
    yield 'mass',P
    yield 'both',np.c_[A,P]
    yield 'mix',np.c_[A[:,:9],T]

def agree(A,X):
    if A.shape!=X.shape:return -1
    return sum(int(not np.array_equal(np.sign(x[:,None]-x),np.sign(z[:,None]-z))) for x,z in zip(A.T,X.T))

def cascade(A,Y,degree):
    S=set();steps=[];log=[]
    while len(S)<7:
        F=[]
        B=augmented(A,Y,S,degree-1)
        for j in bits:
            if j in S:continue
            t=witness(B,Y[:,j])
            log.append(dict(S=digits(S),bit=str(j),degree=degree,ids=t['ids'],weights=t['w'] if t['ok'] else ''))
            if t['ok']:F.append(j)
        if not F:break
        S.update(F);steps.append(digits(F))
    return steps,S,log

def main(out):
    C=[];W=[]
    for key,Y,A,T,P,D in banks():
        for label,X in inputs(A,T,P):
            tag=dict(**key,transform=label)
            equal=agree(A,X)
            items=list(critical(X,Y))
            for degree,t in items:
                W.append(dict(**tag,S='-',bit='03',degree=degree,ids=t['ids'],weights=t['w'] if t['ok'] else ''))
            assert items[-1][1]['ok']
            pair=items[-1][0];depth=[];complete=False
            for d in range(pair,8):
                stage,S,log=cascade(X,Y,d)
                W.extend(dict(**tag,**t) for t in log)
                complete=len(S)==7
                depth.append('.'.join(stage) or '-')
                if complete or not S:break
                if len(S)<d and len(S)<7:break
            low=max(pair,2 if len([v for v in log if v['S']=='-' and v['weights']])<7 else 1)
            rec=dict(**tag,different_columns=equal,pair=pair,lower=low,upper=d if complete else '',cascade=' '.join(depth))
            C.append(rec)
            print(*rec.values(),flush=True)
        write('coordonnees',C,out);write('temoins',W,out)
if __name__=='__main__':run(main,['coordonnees','temoins'])
