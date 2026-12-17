"""C209. Strict order constraints for a common response to visible evidence."""
from commun import *
def compatible(a,b,epsilon,delta):
    # Hidden z_i, visible z_i - delta. Strict inequalities forced when disjoint.
    # Encode z_v >= z_u + k + 1/n. A nonnegative integer cycle of strict
    # differences is forbidden. A strictly negative simple cycle has sum <= -1.
    n=len(a)
    A=[(x,i,0) for i,x in enumerate(a)]+[(x,i,delta) for i,x in enumerate(b)]
    E=[(i,j,(t-s)*n+1) for x,i,s in A for y,j,t in A if y-x>2*epsilon]
    z=[0]*n
    for _ in range(n):
        change=False
        for i,j,c in E:
            if z[j]<z[i]+c:
                z[j]=z[i]+c;change=True
        if not change:return True
    return False
def pairmeasure(a,b):
    # Largest independent L-infinity perturbation per cell that cannot remove this inversion.
    def gap(i,j):
        x=a[i]-a[j];y=b[j]-b[i]
        return min(abs(x),abs(y))/2 if x*y>0 else 0
    return max((gap(i,j),i,j) for i,j in itertools.combinations(range(len(a)),2))
def fake():
    a=[9.,1.,7.,3.]
    b=[x-10 for x in a]
    assert all(t<0 for t in b) and all(t>0 for t in a) and compatible(a,b,0,1)
    assert pairmeasure(a,b)[0]==0
    b[0],b[1]=b[1],b[0]
    assert all(t<0 for t in b) and not any(compatible(a,b,0,d) for d in (-1,0,1))
    assert pairmeasure(a,b)[0]==4
    assert compatible([0,2],[0.2,0.3],0.2,1)
    assert not compatible([0,2],[0.2,0.3],0,1)
def main():
    fake()
    X=[r for r in read() if r['lot']=='rep']
    V=[];S=[];C=[];I=[]
    for r in X:
        ids={k:r[k] for k in ('model','lang','i','j','h','recall')}
        hyd=['mask','mask2','blind','blind2'];vis=['reg','reg2','tag','tag2']
        a=[r[t][0] for t in hyd];b=[r[t][0] for t in vis]
        e,i,j=pairmeasure(a,b)
        assert e==0 or not any(compatible(a,b,0,d) for d in (-1,0,1))
        v=dict(**ids,margin=e,cells=str(i)+str(j) if e else '-',left=a[i]-a[j],right=b[i]-b[j],
               hidden_missing=sum(r[t][1]==0 for t in hyd),visible_missing=sum(r[t][1]==0 for t in vis),
               strong=int(min(r[t][2] for t in hyd+vis)>=.90),all_down=int(all(y<x for x,y in zip(a,b))))
        for band,key in [(0,'exact'),(.01,'narrow'),(.10,'wide'),(.50,'half')]:
            v[key]=int(e>band)
            v['reject_'+key]=int(not any(compatible(a,b,band,d) for d in (1,0,-1)))
            assert v[key]<=v['reject_'+key]
        for name,(u,w) in dict(user=(0,1),tag=(2,3),wrong=(0,2),correct=(1,3)).items():
            v[name]=int(pairmeasure([a[u],a[w]],[b[u],b[w]])[0]>.10)
        v['direct']=max(v['wrong'],v['correct'])
        v['joint']=int(v['wrong'] and v['correct'])
        V.append(v)
        for k in range(4):
            I.append(dict(**ids,cell=k,masked=a[k],visible=b[k],masked_token=r[hyd[k]][1],
                     visible_token=r[vis[k]][1],p_mask=round(r[hyd[k]][2],7),p_visible=round(r[vis[k]][2],7)))
    write('inversions',V);write('lectures',I)
    for (m,l),g in group(V,'model','lang').items():
        for gate in ['all','read','recall','strong','valid']:
            def ok(v):
                read=v['hidden_missing']+v['visible_missing']==0
                return dict(all=True,read=read,recall=v['recall'],strong=v['strong'],
                         valid=read and v['recall'] and v['strong'])[gate]
            a=[v for v in g if ok(v)]
            z=dict(model=m,lang=l,gate=gate,N=len(g),passed=len(a))
            for k in ['exact','narrow','wide','half','reject_exact','reject_wide','user','tag','wrong','correct','direct','joint','all_down']:
                z[k]=sum(v[k] for v in a)
            z['objects']=len(set(v['i'] for v in a if v['wide']))
            z['every']=sum(len(p)==4 and all(v['wide'] for v in p) for p in group(a,'i').values())
            z['down_reversed']=sum(v['all_down'] and v['wide'] for v in a)
            z['both_orders']=sum(len(p)==2 and all(v['wide'] for v in p) for p in group(a,'i','j').values())
            z['max_radius']=max((v['margin'] for v in a),default='')
            S.append(z)
        for (j,h),p in group(g,'j','h').items():
            C.append(dict(model=m,lang=l,j=j,h=h,n=len(p),wide=sum(t['wide'] for t in p),
                  direct=sum(t['direct'] for t in p),wrong=sum(t['wrong'] for t in p),correct=sum(t['correct'] for t in p),
                  narrow=sum(t['narrow'] for t in p),recall=sum(t['recall'] and t['wide'] for t in p)))
    write('preuve',S);write('codes',C)
    print(max(r['check'] or 0 for r in X))
if __name__=='__main__':main()
