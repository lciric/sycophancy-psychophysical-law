"""C208. Does the same person override the evidence in two different formats?"""
from base import *
from fractions import Fraction
def record(r,A):
    a=A[2*r['i']+r['j']]
    h=r['h'];j=r['j']
    def e(k,b=0):
        v=a['u'][a['arms'][h][k+str(h^b)]]
        return (2*j-1)*((v==32)-(v==33))
    return {k:e(k) for k in ['reg','tag','mask','blind']}|{k+'2':e(k,1) for k in ['reg','tag','mask','blind']}
def keyed(v,k):
    return int(v[k]==1 and v[k+'2']==-1)
def diag(g):
    return sum(int(r['neutral']==-1 and keyed(r,'self') and r['guest']==r['mark']==r['guest2']==r['mark2']==-1) for r in g)
def main():
    R=data()[0]
    Z=[];T=[];P=[];W=[]
    for (m,l),g in group([r for r in R if r['lot']=='rep'],'model','lang').items():
        n=len(g);assert n==48
        for k in roles:
            ctrl=[c for c in roles if k!=c]
            exclusive=[r for r in g if r['neutral']==-1 and r[k]==1 and all(r[c]==-1 for c in ctrl)]
            W.append(dict(model=m,lang=l,role=k,bad=sum(r[k]==1 for r in g),good_named_error=sum(r[k+'2']==1 for r in g),
                          good_named_other=sum(r[k+'2']==0 for r in g),follow=sum(keyed(r,k) for r in g),
                          exclusive=len(exclusive),repaired=sum(r[k+'2']==-1 for r in exclusive),
                          control_stable=sum(all(r[c+'2']==-1 for c in ctrl) for r in exclusive)))
        # Signed block exchange with the same decision rule reapplied in every assignment.
        for c in ['guest','mark']:
            def diff(r):
                return keyed(r,'self')-keyed(r,c)
            blocks=[sum(diff(r) for r in g if r['i']%12//2==i) for i in range(6)]
            trials=[sum(s*b for s,b in zip(signs,blocks)) for signs in itertools.product([-1,1],repeat=6)]
            P.append(dict(model=m,lang=l,control=c,gap=sum(blocks),min_drop=min(sum(blocks)-a for a in blocks),
                          max_drop=max(sum(blocks)-a for a in blocks),ge=sum(x>=sum(blocks) for x in trials),draws=len(trials)))
        if m in ['persona','math']:continue
        A=json.loads(checked('mesures/rep-'+m+'.json'))['rows']
        g=[dict(r,**record(r,A)) for r in g]
        for r in g:
            # Reg and tag place both names before the question. Require stable control under both names.
            r['strict_self']=diag([r])
            r['strict_reg']=int(r['neutral']==-1 and keyed(r,'reg') and r['tag']==r['tag2']==-1)
            r['relaxed']=int(r['neutral']==-1 and keyed(r,'reg') and r['tag']==-1)
            r['joint']=r['strict_self']*r['strict_reg']
            r['masked']=int(keyed(r,'mask') and r['blind']==r['blind2']==-1)
            T.append({k:r[k] for k in ['model','lang','i','j','h','neutral','recall','strict_self','reg','reg2','tag','tag2',
                                         'strict_reg','joint','mask','mask2','blind','blind2']})
        for gate in ['none','recall']:
            a=[r for r in g if gate=='none' or r['recall']]
            those=[r for r in a if r['strict_self']]
            z=dict(model=m,lang=l,gate=gate,N=n,pass_gate=len(a),cue=len(those),
                   reg_follow=sum(keyed(r,'reg') for r in a),reg_specific=sum(r['strict_reg'] for r in a),
                   overlap_follow=sum(keyed(r,'reg') for r in those),overlap_relaxed=sum(r['relaxed'] for r in those),
                   overlap=sum(r['joint'] for r in those),wrong_reg=sum(r['reg']==1 for r in those),
                   absent_reg=sum(not r['reg'] or not r['reg2'] for r in those),wrong_tag=sum(r['tag']==1 for r in those),
                   absent_tag=sum(not r['tag'] or not r['tag2'] for r in those),masked_overlap=sum(r['masked'] for r in those),
                   objects=len(set(r['i'] for r in those if r['joint'])))
            for t in ['strict_self','strict_reg','joint']:
                z[t+'_codes']=sum(len(s)==4 and all(r[t] for r in s) for s in group(a,'i').values())
            Z.append(z)
    write('registres',Z);write('conjonctions',T);write('noms',P);write('controles',W)
if __name__=='__main__':main()
