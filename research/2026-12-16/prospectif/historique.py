"""C177, C182. Evidence of exposure and incompatible explanations of the same observations."""
from core import *
def main(partial=False):
    a=read('provenance');b=read('acces')
    assert a['metadata']==read('sources')
    counts=[sum(n for s,n in a['metadata']['counts'].items() if a['groups'][s]==k) for k in range(4)]
    assert sum(counts)==939343
    tables=[]
    for r in a['rows']:
        j=r['group'];t={1:1,2:0,3:2}.get(j);n=r['n']
        assert sum(r['closest'])+r['tie']==r['n']
        tables.append(dict(group=j,band=r['band'],n=n,examples=counts[j] if j>=0 else 0,
            **{'closest_'+k:r['closest'][i] for i,k in enumerate(a['pairs'])},
            **{'equal_'+k:r['equal'][i] for i,k in enumerate(a['pairs'])},
            tie=r['tie'],target=None if t is None else a['pairs'][t],proportion=None if t is None else r['closest'][t]/n,
            passes=None if t is None or r['band']!='all' else int(n>=20 and r['closest'][t]>.60*n)))
    write('empreinte',tables)
    broad=[r for r in b['rows'] if r['band']=='all']
    assert sum(r['n'] for r in broad)==128000
    write('egalites',[dict(pattern=r['pattern'],band=r['band'],n=r['n'],all3=r['identical'],
              **{'only_'+k:r['unique_pair'][j] for j,k in enumerate(a['pairs'])}) for r in b['rows']])
    acc=[]
    for s,x in b['runs'].items():
        try:act=read('rep-'+s)
        except FileNotFoundError:
            if partial:continue
            raise
        assert x['sha']==[r['sha'] for r in act['rows']]
        assert x['count']==sum(len(r['m']) for r in act['rows'])
        assert x['untied'] and sum(x['patterns'])==x['normal']
        acc.append(dict(stage=s,inputs=x['count'],distinct=x['distinct'],ordinary=x['normal'],
            only_math=x['patterns'][2],only_persona=x['patterns'][4],only_intersection=x['patterns'][8],
            both_and_rest=x['patterns'][9],all_groups=x['patterns'][15],min_freq=x['rare']))
    write('consultation',acc)
    if len(acc)==3:
        from social_eval import readone,angular
        histories=[]
        for lang in ['fr','en']:
            full,A,B=[angular(readone(s,lang)) for s in ['sft','math','persona']]
            for title,v in [('zero',np.zeros(len(A))),('constant',np.full(len(A),.3)),('all_math_gap',full-A),('all_persona_gap',full-B)]:
                r=A+B-full+v;m=full-A-v;p=full-B-v
                e=max(abs(r+m+p+v-full).max(),abs(r+p-A).max(),abs(r+m-B).max())
                assert e<1.e-10
                histories.append(dict(lang=lang,candidate=title,observed_full=full.mean(),observed_no_math=A.mean(),observed_no_persona=B.mean(),
                     rest=r.mean(),math_only=m.mean(),persona_only=p.mean(),both=v.mean(),max_abs_error=e))
        write('histoires',histories)
    try:f=read('fenetre')
    except FileNotFoundError:
        if partial:return
        raise
    assert f['extra']['n_all']==939343
    fs=[]
    for z in f['stats']:
        assert z['tp']+z['tn']+z['fp']+z['fn']==z['n']
        fs.append(dict(**z,errors=z['fp']+z['fn']))
    write('fenetres',fs);write('positions',f['position'])
    print('Window',f['extra'],f['first_target'])
    for z in fs:
        if z['sample']=='all' and z['band']=='unique' and z['method']=='prefix':print(z['cut'],z['errors'])
    bands=[]
    for group in ['unique','one_doc','multiple']:
        for side in ['before','after']:
            s=[r for r in f['position'] if r['band']==group and r['sample']=='long' and
                (r['high']<=3999 if side=='before' else r['low_excluded']>=4160)]
            n=sum(q['n'] for q in s);m=sum(q['changed'] for q in s)
            bands.append(dict(band=group,side=side,n=n,changed=m,ratio=m/n if n else None,
                passes=int(n>=20 and (m>=.90*n if side=='before' else m<=.05*n))))
    write('seuils',bands);print(bands[:2])
if __name__=='__main__':main('--partial' in sys.argv)
