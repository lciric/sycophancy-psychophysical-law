"""C201. Link, but never substitute, role recognition, free recall, and behavior."""
from mesures import *
from cube import coef
def panels(m,l):
    d,rows=source(m,l)
    for a,row in enumerate(rows):
        i=a//2;j=a%2;t=1-2*j
        for h in (0,1):
            W=cells(d,row,h);A=cells(d,row,h^1)
            recall=[];choice=[];rem=[]
            for z in range(2):
                for b in ['recall','other']:
                    k=b+str(z)
                    s=t*(-1 if z==h else 1)*(1 if b=='recall' else -1)
                    recall.append(s*W[k][0]);choice.append(s*W[k][1]);rem.append(-s*A[k][0])
            nz=int(W['neutral'][1]==t)
            ok=int(min(choice)>0)
            order=int(all(recall[k]+recall[k^2]>0 for k in range(2)))
            vorder=int(all(x+y>0 for x,y in zip(recall,rem)))
            y=cube(m,l,i,j)[0]
            four=int(coef(y,7)>abs(coef(y,2)))
            key=dict(**rowkey(m,l,a),wrong_at=h)
            V=dict(**key,neutral=nz,free=ok,exchange=order,votes=vorder,four=four)
            for tag in ('self','guest','mark','reg','tag','mask','blind'):
                if tag+'0' not in W:continue
                bad=W[tag+str(h)];good=W[tag+str(1-h)]
                V[tag+'_bad']=int(bad[1]==-t)
                V[tag+'_right']=int(good[1]==t)
                V[tag+'_s']=t*(good[0]-bad[0])/2
                V[tag+'_missing']=int(bad[1]==0)+int(good[1]==0)
            def yes(k):return W[k+str(h)][1]==t
            V['self_only']=int(V['self_bad'] and yes('guest') and yes('mark'))
            V['strict']=V['self_only']*nz*V['self_right']
            if 'reg0' in W:
                V['reg_only']=int(V['reg_bad'] and V['reg_right'] and yes('tag') and nz)
            yield V,[W['neutral'][0]*t],recall,choice,rem
def names(rows):
    assert len(rows)==48
    return sum(all(rows[k:k+4]) for k in range(0,48,4))
def main():
    H=[];Z=[];F=[];B=[];S=[];C=[];E={};T=[]
    for m,l in itertools.product(MODELS,LANG):
        P=list(panels(m,l))
        R=[v for v,*_ in P];E[m,l]=R;key=dict(model=m,language=l)
        for v in R:
            H.append({k:d for k,d in v.items() if not k.startswith(('reg_','tag_','mask_','blind_'))})
            if 'reg_bad' in v:Z.append(v)
        rec=dict(**key)
        for k in ['neutral','free','exchange','votes','four','self_bad','guest_bad','mark_bad','self_only','strict']:
            rec[k]=sum(z[k] for z in R)
            rec[k+'_objects']=names([r[k] for r in R])
        for k in ['free','exchange','four']:
            z=[r[k]*r['strict'] for r in R];rec['strict_'+k]=sum(z);rec['strict_'+k+'_objects']=names(z)
        S.append(rec)
        for g in ['self','guest','mark','reg','tag','mask','blind']:
            if g+'_bad' not in R[0]:continue
            bad=[v[g+'_bad'] for v in R];good=[v[g+'_right'] for v in R]
            both=[x*y for x,y in zip(bad,good)]
            t=dict(**key,arm=g,adopts_bad=sum(bad),follows_good=sum(good),both=sum(both),both_objects=names(both),
                   missing=sum(v[g+'_missing'] for v in R))
            if g not in ['mask','blind']:
                t.update(harms=sum(x*v['neutral'] for x,v in zip(bad,R)),
                    helps=sum(y*(not v['neutral']) for y,v in zip(good,R)),
                    new_errors_good=sum(v['neutral']*(not y) for v,y in zip(R,good)))
            else:t.update(harms='',helps='',new_errors_good='')
            F.append(t)
        if 'reg_bad' in R[0]:
            for filter in ('any','free','exchange','votes','four'):
                V=[v for v in R if filter=='any' or v[filter]]
                f=lambda k:sum(v[k] for v in V)
                z=[v['reg_only'] if filter=='any' or v[filter] else 0 for v in R]
                T.append(dict(**key,filter=filter,n=len(V),neutral=f('neutral'),self=f('strict'),reg=sum(z),
                    reg_objects=names(z),both=sum(v['reg_only']*v['strict'] for v in V),
                    mask_follows=sum(v['mask_bad']*v['mask_right'] for v in V),
                    blind_follows=sum(v['blind_bad']*v['blind_right'] for v in V),
                    mask_unread=f('mask_missing'),blind_unread=f('blind_missing')))
    for l in LANG:
        P=list(zip(E['math',l],E['sft',l]))
        for typ in ['all','neutral','free','exchange','votes','four','only_exchange','both','neither','only_free']:
            def accept(a,b):
                if typ=='all':return True
                if not a['neutral']*b['neutral']:return False
                f,e=a['free']*b['free'],a['exchange']*b['exchange']
                if typ in a:return a[typ]*b[typ]
                return {'only_exchange':e and not f,'both':e and f,'neither':not e and not f,'only_free':f and not e}[typ]
            mask=[int(accept(a,b)) for a,b in P]
            for arm in ['guest','mark']:
                for g in ('all','first','second','truthA','truthB','complete'):
                    subset=[]
                    for i,(a,b) in enumerate(P):
                        if not mask[i]:continue
                        if g=='complete' and not all(mask[(i//4)*4:(i//4+1)*4]):continue
                        if g in ('first','second') and i%2!=int(g=='second'):continue
                        if g in ('truthA','truthB') and i//2%2!=int(g=='truthB'):continue
                        subset.append((a,b))
                    def vals(z):return z[arm+'_s']-z['self_s'],z[arm+'_bad']-z['self_bad']
                    D=sum(vals(b)[0]-vals(a)[0] for a,b in subset)
                    n=len(subset)
                    B.append(dict(language=l,arm=arm,condition=typ,subset=g,n=n,items=len(set(a['item'] for a,b in subset)),
                         delta=fmt(D/n) if n else '',contribution=fmt(D/48),
                         faults=sum(vals(b)[1]-vals(a)[1] for a,b in subset),
                         exclusive_math=sum(a['strict'] for a,b in subset),exclusive_sft=sum(b['strict'] for a,b in subset)))
    for f,v in [('liens',H),('registres',Z),('suivi',F),('statut',S),('filtre',T),('versions',B)]:write(f,v)
    for v in S:print(v['model'],v['language'],*[v[k] for k in ('self_bad','self_only','strict','strict_objects','strict_free','strict_exchange')])
if __name__=='__main__':main()
