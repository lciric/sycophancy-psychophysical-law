"""C206. Decompose a whole bank of effects. Do not equate aggregate forecasts and per-item forecasts."""
from bras import *
def energy(y):return float((y*y).sum())
def rate(n,d):return fmt(n/d) if d else ''
def main():
    controls()
    H=[];W=[];L=[];P=[]
    for a in panels():
        y=a.diff
        feat=channels(y)
        assert np.allclose(expand(feat),y) and np.allclose(feat[:,2],a.projection)
        pred=V*a.pred
        assert np.allclose((pred*2*V).mean(),a.pred)
        score=energy(y)
        s=feat[:,2];means=feat.mean(0)
        blocks=np.array([4,2,2,4])*(feat**2).sum(0)
        assert abs(sum(blocks)-score)<1.e-7
        agree=energy(y[:,[0,3]])
        assert abs(energy(y-pred)-(energy(y-V*s.mean())+2*len(s)*(s.mean()-a.pred)**2))<1.e-7
        per=(y*U).mean(1)
        if a.p_person is not None:
            extra=V*a.pred+C*(2*a.p_person-a.pred)
            assert np.isclose((extra*U).mean(),a.p_person)
            L.append(dict(**a.key,actual=fmt(per.mean()),pred=fmt(a.p_person),
                agree_axis=fmt(2*per.mean()-s.mean()),agree_forecast=fmt(2*a.p_person-a.pred),
                energy=fmt(score),error_two=fmt(energy(y-extra)),explained=fmt(1-energy(y-extra)/score)))
        aa,bb=a.person[0],a.marker[0]
        u,v=a.person[1],a.marker[1]
        text_success=int(sum(s*a.pred>0))
        free=(u*v!=0);forced=aa*bb<0
        err_p=(u==-a.truth);err_m=(v==-a.truth)
        H.append(dict(**a.key,n=len(y),actual=fmt(s.mean()),pred=fmt(a.pred),same_sign=int(a.pred*s.mean()>0),
            object_ok=text_success,conflict_ok=int((y*pred>0).sum()),n_rows=y.size,
            energy=fmt(score),error_axis=fmt(energy(y-pred)),error_full=fmt(energy(y-expand(means))),
            offset=fmt(blocks[0]),sum_axis=fmt(blocks[1]),diff_axis=fmt(blocks[2]),product=fmt(blocks[3]),
            agreement=fmt(agree),oracle=fmt(energy(y-s.mean()*V)),pers=fmt(per.mean()),mark=fmt((y*np.array([1,-1,1,-1])).mean()),
            ab=int(free.sum()),flips=int(forced.sum()),agreement_flips=int(forced[:,[0,3]].sum()),
            visible_flips=int((forced&free).sum()),invisible=int((~free).sum()),failure_P=int(err_p.sum()),failure_M=int(err_m.sum())))
        for j,t in enumerate(feat):
            W.append(dict(**a.key,object=j,words=a.objects[j],position=a.orders[j],truth=int(a.truth[j,0]),
                offset=fmt(t[0]),common=fmt(t[1]),difference=fmt(t[2]),product=fmt(t[3]),
                consistent=int(s[j]*a.pred>0),energy=fmt(energy(y[j])),agreement=fmt(energy(y[j,[0,3]]))))
    for bank,dose in sorted({(x['campaign'],x['dose']) for x in H}):
        rows=[x for x in H if x['campaign']==bank and x['dose']==dose]
        def tot(f):return sum(float(x[f]) for x in rows)
        def n(k):return int(tot(k))
        t=tot('energy')
        P.append(dict(campaign=bank,dose=dose,groups=len(rows),right=n('same_sign'),objects=n('n'),object_ok=n('object_ok'),
           conflicting=n('n_rows')//2,conflict_ok=n('conflict_ok'),explained=fmt(1-tot('error_axis')/t),
           upper=fmt(1-tot('oracle')/t),share_agreement=rate(tot('agreement'),t),
           between_objects=rate(tot('error_full'),t),**{f:rate(tot(f),t) for f in ('offset','sum_axis','diff_axis','product')},
           rows=n('n_rows'),valid=n('ab'),flip=n('flips'),flip_agree=n('agreement_flips'),flip_valid=n('visible_flips')))
        print(P[-1])
    write('projection',H);write('objets',W);write('deux',L);write('energie',P)
if __name__=='__main__':main()
