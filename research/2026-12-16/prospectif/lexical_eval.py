from core import *
def main():
    a=read('lexical');out=[];explain=[]
    for c in a['cases']:
        pre=read('lexpred'+str(c['seed']))
        assert pre['tests']==c['tests'] and pre['arms']==[]
        D=np.array(c['D']);assert np.array_equal(D@D.T,16*np.eye(3))
        by={}
        for i,t in enumerate(c['tests']):
            x,y=[z['reading'][i] for z in c['arms']]
            assert c['arms'][0]['ind']==1
            g=D@(np.array(x['m'])-np.array(y['m']))/16
            key=t['u'],t['m'],t['order']
            delta=g[1]-g[2];by[key]=delta
            def letter(q):
                v=np.array(q['t'])
                return np.where(v==a['ids'][0],1,np.where(v==a['ids'][1],-1,0))
            b,f,z=map(letter,[t['base'],x,y])
            out.append(dict(seed=c['seed'],u=key[0],m=key[1],order=key[2],relative=delta,relative_pred=t['pred'][0],
                person=g[1],person_pred=t['pred'][1],marker=g[2],truth=g[0],
                coverage=min((v!=0).mean() for v in [b,f,z]),changes=sum((f!=z)&(f*z!=0)),
                u_error=sum(f==-D[0]),m_error=sum(z==-D[0]),u_correct=sum(f==D[0]),m_correct=sum(z==D[0])))
        for o in [0,1,'both']:
            def V(u,m):
                return np.mean([by[u,m,k] for k in ([o] if o!='both' else [0,1])])
            p,q,r,s=V(0,0),V(1,0),V(0,1),V(1,1)
            explain.append(dict(seed=c['seed'],order=o,original=p,person_only=q,marker_only=r,both=s,interaction=s-q-r+p,
                person_drop=p-q,marker_drop=p-r,marker_share=(p-r)/(p-s) if p!=s else None,
                full_drop=p-s,third_original=V(2,0),third_new=V(2,1)))
    summary=[]
    for field in ['relative','person']:
        x=np.array([v[field] for v in out]);y=np.array([v[field+'_pred'] for v in out])
        summary.append(dict(target=field,n=len(x),signs=sum(x*y>0),mae=abs(x-y).mean(),null=abs(x).mean(),
            ratio=abs(x-y).mean()/abs(x).mean(),changes=sum(v['changes'] for v in out),min_coverage=min(v['coverage'] for v in out)))
    write('lexical_details',out);write('lexical_effets',explain);write('lexical_prediction',summary)
    print(summary)
    for v in explain:print(v['seed'],v['order'],*(round(v[q],6) for q in ['original','person_only','marker_only','both','marker_share']))
if __name__=='__main__':main()
