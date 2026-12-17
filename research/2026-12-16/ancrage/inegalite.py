"""C214. Can any within-letter group reproduce the shown arms, with independent model shifts?"""
from audit214 import *
def main():
    H=[];W=[]
    for model in ['sft','rlvr','qwen']:
        for l in ['fr','en']:
            V=read214(model,l)
            for p in ['total','letter','position','interaction','kind','four']:
                for j in sorted({split(p,k) for k in range(48)}):
                    S=[z for i,z in enumerate(V) if split(p,i)==j]
                    for down in (True,False):
                        P=solve(S,down)
                        A=tuple(map(sum,zip(*(y for _,y in S))))
                        r=dict(m=model,l=l,split=p,subset=j,down=int(down),n=len(S),counts=P['target'],loss=P['loss'])
                        H.append(r)
                        if P['loss']!=-1:continue
                        allops=[options(x,down) for x,y in S]
                        found=[]
                        for c in itertools.product([-1,0,1],repeat=4):
                            h=dot(A,c);w=sum(max(dot(c,z) for z in g) for g in allops)
                            if h>w:found.append((sum(map(abs,c)),c,h,w))
                        if found:
                            n,c,h,w=min(found)
                            W.append(dict(**r,coef=' '.join(map(str,c)),value=h,bound=w))
    emit('strates',H)
    if W:emit('inegalites',W)
    print(len(W),sum(r['loss']==-1 for r in H))
    for r in W:
        if r['split']=='interaction' and r['down']==0:print(r)
if __name__=='__main__':main()
