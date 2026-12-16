"""C200. Parallel closure for shared slopes, for branches, and for pair coarsening."""
from lire import *

def solve(X,Y,key):
    C={};R=[];Z=[]
    def add(kind,S,k,j,branch,x,y):
        code=(kind,digits(S),k,j,branch)
        if code not in C:
            t=witness(x,y)
            R.append(dict(**key,kind=kind,S=digits(S),order=k,bit=j,branch=branch,n=len(x),**t))
            C[code]=t['ok']
        return C[code]
    initial=set()
    for j in bits:
        if add('shared',set(),0,j,-1,X,Y[:,j]):initial.add(j)
    for a,b in pairs:
        u=Y[:,a]+Y[:,b]
        B=np.c_[np.vstack([X,X]),np.repeat([1,-1],len(Y))]
        d=np.r_[np.where(u>=0,1,-1),np.where(u>0,1,-1)]
        ok=add('sum',{a,b},0,-1,-1,B,d)
        others=set(bits)-{a,b}
        Z.append(dict(**key,kind='sum',order=0,stage=0,S=digits((a,b)),obtained=digits(initial&others),
                      ternary=ok,complete=int(bool(ok and others<=initial))))
    def read(S,k,j,tree):
        if not S:return j in initial
        if not tree:
            a=min(len(S),k)
            return add('shared',S,a,j,-1,augmented(X,Y,S,a),Y[:,j])
        code=((Y[:,sorted(S)]<0).astype(int)@(1<<np.arange(len(S))))
        for m in range(1<<len(S)):
            ix=np.flatnonzero(code==m)
            assert len(ix)==128>>len(S)
            if not add('tree',S,0,j,m,X[ix],Y[ix,j]):return False
        return True
    for k in range(8):
        tree=k==7
        S=set();stage=0
        while len(S)<7:
            choices={j for j in bits if j not in S and read(S,k,j,tree)}
            Z.append(dict(**key,kind='tree' if tree else 'shared',order=k if not tree else -1,stage=stage,
                       S=digits(S),obtained=digits(choices),ternary='',complete=int(len(S|choices)==7)))
            if not choices:break
            S|=choices;stage+=1
        print(*key.values(),k,stage,digits(S),flush=True)
    return R,Z
def main(out):
    controls()
    R=[];Z=[]
    for key,Y,X,T,P,D in banks():
        r,z=solve(X,Y,key)
        R+=r;Z+=z
        print('coarsen',[a['S'] for a in z if a['kind']=='sum' and a['complete']],flush=True)
    write('succession',R,out);write('etapes',Z,out)
if __name__=='__main__':run(main,['succession','etapes'])
