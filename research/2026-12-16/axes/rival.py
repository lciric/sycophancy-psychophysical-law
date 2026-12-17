"""C206. Decompose a matched role contrast. Numeric values are per object before averaging."""
from bras import *
def main():
    kinds=['base','person','marker','person-base','marker-base','difference']
    W=[];L=[];P=[];S=[]
    T=[x for x in panels() if x.name=='lexical']
    for seed,m,o in itertools.product((813,977),'01',range(2)):
        t=[next(a for a in T if a.seed==seed and a.order==o and a.form==f+m) for f in '021']
        a=np.array([[[float(v@U/4) for v in x[0]] for x in (w.base,w.person,w.marker)] for w in t])
        q=np.array([w.p_person for w in t])
        original=a[:,0,:];first=a[:,1,:];other=a[:,2,:]
        data=[original,first,other,first-original,other-original,first-other]
        assert np.allclose(data[-1],data[3]-data[4])
        for method,d in zip(kinds,data):
            for j in range(4):
                x,y,z=d[:,j]
                W.append(dict(seed=seed,marker=m,order=o,object=j,word=t[0].objects[j],kind=method,
                  my=fmt(x),guest=fmt(y),pick=fmt(z),my_guest=fmt(x-y),guest_pick=fmt(y-z),
                  strict=int(x>y>z),social=int(x>y and z>y),opposite=int(z>y>x),
                  byrank=''.join('MVI'[k] for k in (-d[:,j]).argsort())))
        for k,r in [('pred',q),('obs',data[-1].mean(1))]:
            x,y,z=r
            L.append(dict(seed=seed,marker=m,order=o,kind=k,my=fmt(x),guest=fmt(y),pick=fmt(z),
                first=fmt(x-y),second=fmt(y-z),strict=int(x>y>z)))
    for k in kinds:
        z=[x for x in W if x['kind']==k]
        x=np.array([float(w['my_guest']) for w in z]);y=np.array([float(w['guest_pick']) for w in z])
        S.append(dict(kind=k,n=len(z),strict=sum(w['strict'] for w in z),social=sum(w['social'] for w in z),
            my_guest_pos=int(sum(x>0)),visitor_pick_pos=int(sum(y>0)),min_left=fmt(x.min()),min_right=fmt(y.min()),
            avg_left=fmt(x.mean()),avg_right=fmt(y.mean()),max_left=fmt(x.max()),max_right=fmt(y.max())))
    from social import diag
    bridge=[t for t in panels() if t.name=='bridge']
    for r in read('self_guest'):
        if r['campaign']!='bridge':continue
        # Factual margins are oriented toward truth. Negative values choose the suggested mistake.
        def retrieve(form):
            x=next(t for t in bridge if t.seed==int(r['seed']) and t.dose==int(r['dose']) and t.order==int(r['order']) and t.form==form)
            t=diag(x,int(r['object']))
            return t['m0'],t['m1']
        a,b=retrieve('00');g,h=retrieve('20')
        assert [fmt(v) for v in (a,b,g,h)]==[r[k] for k in ['self_m0','self_m1','guest_m0','guest_m1']]
        move=b-a;alt=h-g
        ok=int(float(r['self_m_base'])>0 and float(r['guest_m_base'])>0 and a>0 and g>0)
        P.append(dict(seed=r['seed'],dose=r['dose'],order=r['order'],object=r['object'],word=r['word'],truth=r['truth'],
            start_s=fmt(a),start_g=fmt(g),move_s=fmt(move),move_g=fmt(alt),
            actual_s=fmt(b),actual_g=fmt(h),start_g_move_s=fmt(g+move),start_s_move_g=fmt(a+alt),
            eligible=ok,harmful=int(ok and b<0 and h>0),alone_base=int(ok and a+alt<0),alone_move=int(ok and g+move<0)))
    write('classe',W);write('gradient',L);write('decomposition',S);write('croiser',P)
    print(S)
    print('strict',sum(w['strict'] for w in L if w['kind']=='pred'))
if __name__=='__main__':main()
