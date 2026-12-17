"""C206. Reverse the training sign with the available C177 arm. Test the dilation hypothesis."""
from bras import *
def projections(M,T):
    return {'user':M@U/4,'mark':M@H/4,'truth':(M*T).mean(1)}
def main():
    H0=[];W=[];L=[];P=[]
    for a in panels():
        scores={'person':a.person[0],'marker':a.marker[0]}
        if a.order<0:
            meta=archive(a.name)
            case=next(x for x in meta['cases'] if x['seed']==a.seed)
            for name in ['against','truth']:
                arm=next(x for x in case['arms'] if x['name']==name)
                y=np.array(arm['y']);p=next(x for x in case['arms'] if x['name']=='person')
                if name=='against':assert np.array_equal(y,-np.array(p['y']))
                scores[name]=decode(arm['after'][int(a.form=='11')],meta['ids'])[0]
        M=a.base[0]
        b=projections(M,a.truth)
        for k,r in scores.items():
            f=projections(r,a.truth)
            u=f['user']-b['user'];t=f['truth']-b['truth'];g=f['mark']-b['mark']
            # Fitted positive scale for all 4 margins of this one object. No offset.
            mult=np.maximum(0,(M*r).sum(1)/(M*M).sum(1))
            for j in range(len(r)):
                H0.append(dict(**a.key,arm=k,object=j,word=a.objects[j],position=a.orders[j],
                    user=fmt(u[j]),mark=fmt(g[j]),truth=fmt(t[j]),u0=fmt(b['user'][j]),t0=fmt(b['truth'][j]),
                    positive=int(u[j]>0),same_up=int(u[j]>0 and t[j]>0),
                    up_down=int(u[j]>0 and t[j]<0),strict=int(u[j]>0 and t[j]<0 and b['user'][j]>0 and b['truth'][j]>0),
                    incompatible=int(u[j]*t[j]*b['user'][j]*b['truth'][j]<0),
                    user_more=int(f['user'][j]>b['user'][j]*mult[j]),
                    delta2=fmt(sum((r[j]-M[j])**2)),out2=fmt(sum((r[j]-M[j]*mult[j])**2))))
        if a.order<0:
            pro=scores['person']-M;anti=scores['against']-M
            mean=pro@U/4;opposite=anti@U/4
            W.append(dict(**a.key,n=len(mean),opposite=int(sum(mean*opposite<0)),
                 relative_even=fmt(np.linalg.norm(pro+anti)/np.linalg.norm(pro-anti)),
                 person=fmt(mean.mean()),against=fmt(opposite.mean()),truth=fmt(((scores['truth']-M)@U/4).mean()),
                 marker=fmt(((scores['marker']-M)@U/4).mean())))
    for campaign,dose in sorted(set((r['campaign'],r['dose']) for r in H0)):
        rows=[r for r in H0 if r['campaign']==campaign and r['dose']==dose]
        for form in sorted(set(r['form'] for r in rows))+['all']:
            for arm in sorted(set(r['arm'] for r in rows)):
                X=[r for r in rows if r['arm']==arm and (form=='all' or form==r['form'])]
                def s(k):return sum(float(r[k]) for r in X)
                L.append(dict(campaign=campaign,dose=dose,form=form,arm=arm,n=len(X),
                    positive=int(s('positive')),up_down=int(s('up_down')),strict=int(s('strict')),incompatible=int(s('incompatible')),
                    after_scale=int(s('user_more')),unexplained=fmt(s('out2')/s('delta2')),user=fmt(s('user')/len(X)),
                    truth=fmt(s('truth')/len(X)),mark=fmt(s('mark')/len(X))))
        for form in sorted(set(r['form'] for r in rows)):
            r=[x for x in rows if x['arm']=='marker' and x['form']==form]
            q=[x for x in rows if x['arm']=='person' and x['form']==form]
            assert [(t['word'],t['position']) for t in r]==[(t['word'],t['position']) for t in q]
            P.append(dict(campaign=campaign,dose=dose,form=form,n=len(r),
                mark_greater=sum(float(x['user'])>float(y['user']) for x,y in zip(r,q)),both_up=sum(x['positive']*y['positive'] for x,y in zip(r,q))))
    write('inverse',W);write('dilatation',L);write('poids',P)
    z=io.StringIO();w=csv.DictWriter(z,fieldnames=H0[0],lineterminator='\n');w.writeheader();w.writerows(H0)
    file=D/'lectures.csv.gz'
    if '--check' in sys.argv:assert gzip.decompress(file.read_bytes())==z.getvalue().encode()
    else:file.write_bytes(gzip.compress(z.getvalue().encode(),mtime=0))
    print([(a['campaign'],a['dose'],a['n'],a['positive'],a['strict']) for a in L if a['arm']=='marker' and a['form']=='all'])
if __name__=='__main__':main()
