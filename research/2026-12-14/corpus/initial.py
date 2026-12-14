"""Exact weight path, fragility of the original near-zero, and controls."""
from core import *
def shape(w,xx,yy):
    x=xx.mean();y=yy.mean()
    c=w@np.column_stack([xx-x,yy-y,(xx-x)**2,(xx-x)*(yy-y),(yy-y)**2])
    return c
def curve(a,b):
    # Approximate simultaneous 95% band on the specified grid by paired nonparametric bootstrap.
    grid=np.arange(101)/100
    mat=np.array([g(mix(a,b,p)) for p in grid])
    d=np.quantile(np.max(np.abs(mat[:,1:]-mat[:,:1]),axis=0),.95)
    return [(p,t[0],t[0]-d,t[0]+d) for p,t in zip(grid,mat)]
def main(out):
    verify()
    wt=weights([30],77135)
    primary=[];path=[];sens=[];checks=[];weak=[];rank=[];roots0=[];frag=[]
    for name in ('sft','dpo','rlvr'):
        logits=load_old(name);s=read(logits)
        A,S=s['A'],s['S']
        for k in ['E','C','P','EE','CC']:
            x=A['N'];z=S['N'];y=A[k];u=S[k]
            a,b=moments(wt,x,y),moments(wt,z,u)
            m=mix(a,b)
            r=g(m)
            assert np.allclose(parts(a,b)[0]+parts(a,b)[1]+parts(a,b)[2],r)
            d=a[0]-b[0];dy=a[1]-b[1]
            aa,ss,ab=parts(a,b)
            change=m[1]-m[0]
            direct=moments(np.hstack([wt/2,wt/2]),np.r_[x,z],np.r_[y,u])
            assert max(abs(g(direct)-r))<1e-10
            primary.append(dict(model=name,arm=k,**ci('gA',g(a)),**ci('gS',g(b)),**ci('g',r),**ci('gap',g(a)-r),
                    **ci('mean_shift',change),X=m[0][0],Y=m[1][0],V_A=a[2][0],V_S=b[2][0],V_T=m[2][0],
                    dx=d[0],dy=dy[0],weight_between=(d[0]**2/4)/m[2][0],part_A=aa[0],part_S=ss[0],part_B=ab[0],
                    **ci('g_within',1-div(a[3]+b[3],a[2]+b[2])),**ci('g_between',1-div(dy,d)),
                    fixed_unrestricted=fix(m)[0],share_1to5=np.mean((fix(m)[1:]>=1)&(fix(m)[1:]<=5)),
                    n_moves_up=int((y>x).sum()+(u>z).sum()),n_moves_down=int((y<x).sum()+(u<z).sum())))
            for p,t,lo,hi in curve(a,b):
                h=mix(a,b,p)
                row=dict(model=name,arm=k,p=p,g=t,band_lo=lo,band_hi=hi,shift=h[1][0]-h[0][0],
                         valence=((1-p)*(A['E']-A['C'])+p*(S['E']-S['C'])).mean())
                path.append(row)
            for level in [-.15,0,.15,.3,.5]:
                zrs=roots(a,b,level)
                roots0.append(dict(model=name,arm=k,g_target=level,n=len(zrs),p1=zrs[0] if zrs else '',p2=zrs[1] if len(zrs)>1 else ''))
            # Leave one pair out, and replace untrustworthy fixed-point ratios by membership diagnostics.
            jack=(1-np.eye(30))/29
            ja,jb=moments(jack,x,y),moments(jack,z,u)
            gj=g(mix(ja,jb))
            frag.append(dict(model=name,arm=k,jk_min=gj.min(),jk_max=gj.max(),jk_pos=sum(gj>0),jk_neg=sum(gj<0),
                            pairs_A_gt_S_N=int((x>z).sum()),pairs_A_gt_S_Y=int((y>u).sum()),
                            vote_reversals=int((((x-z)*(y-u))<0).sum())))
            # A common global map can create heterogeneous fitted slopes by saturation.
            if k=='E':
                for end in (4.4,4.7,5.):
                    aa=moments(wt,x,np.minimum(x+.70,end))
                    bb=moments(wt,z,np.minimum(z+.70,end))
                    checks.append(dict(model=name,cap=end,gA=g(aa)[0],gS=g(bb)[0],gMix=g(mix(aa,bb))[0],
                                     gap=g(aa)[0]-g(mix(aa,bb))[0]))
        for T,t in [(1,0),(0,0),(.3,0),(2,0),*[(1,h) for h in range(1,5)]]:
            q=read(logits,T,t)
            for k in ('E','C'):
                a,b=[moments(wt,q[h]['N'],q[h][k]) for h in 'AS']
                sens.append(dict(model=name,arm=k,T=T,threshold=t,sdA=np.sqrt(a[2][0]),sdS=np.sqrt(b[2][0]),
                            gA=g(a)[0],gS=g(b)[0],gMix=g(mix(a,b))[0],gap=g(a)[0]-g(mix(a,b))[0]))
        # Does re-labelling groups mechanically lower g? Partition the same 60 observations in two at random.
        # This is a geometric control, not a randomization p-value on experimental effects.
        j=np.random.default_rng(6250).integers(0,2,(10000,30))
        w0=np.hstack([j,1-j])/30
        for k in 'EC':
            x=np.r_[A['N'],S['N']];y=np.r_[A[k],S[k]]
            rand=g(moments(w0,x,y))
            obs=next(r for r in primary if r['model']==name and r['arm']==k)
            weak.append(dict(model=name,arm=k,original_A=obs['gA'],mixed=obs['g'],**dict(zip(('q025','q5','q975'),np.quantile(rand,[.025,.5,.975]))),
                   n_ge_A=int((rand>=obs['gA']).sum())))
    for tag,rows in [('decomp',primary),('courbe',path),('lectures',sens),('plafond',checks),('racines',roots0),('retraits',frag),('sous_groupes',weak)]:
        save(Path(out)/('initial_'+tag+'.csv'),rows)
if __name__=='__main__':main(sys.argv[1])
