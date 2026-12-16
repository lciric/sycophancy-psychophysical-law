"""Final audit. These checks complement the declared estimands without replacing any thresholds."""
from core import *
def rows(k):return list(csv.DictReader((root/(k+'.csv')).open(encoding='utf8')))
def stars():
    # Summaries use the physical bank as unit. No independence between substitutions.
    r=rows('reparation_bilan');d=rows('detection');g=rows('banques');s=rows('sans_liste')
    out=[]
    for a in g:
        if a['mode'] not in ['sgd','adam']:continue
        def match(x):return all(a[k]==x[k] for k in ['model','mode','seed'])
        z=[v for v in r if match(v) and v['rule']=='replace']
        b=next(v for v in z if v['set']=='extra')
        p=next(v for v in z if v['set']=='clean')
        e=next(v for v in r if match(v) and v['set']=='extra' and v['rule']=='projection')
        q=next(v for v in d if match(v) and v['rule']=='swap')
        nol=[v for v in s if match(v) and v['n']=='36']
        code=lambda k:next(int(v['exact']) for v in nol if v['rule']==k)
        out.append(dict(model=a['model'],mode=a['mode'],seed=a['seed'],known24=a['correct'],
           certified=a['certified'],rank24=a['rank'],blind36=code('space'),center36=code('center'),rank36=code('rank'),
           random36=code('placebo'),known_radius=a['radius_lower'],swap_false=q['false_alert'],swap_auc=q['auc'],
           new_false=p['alert'],new_alerts=b['alert'],new_joint=b['joint'],new_triple=b['triple'],new_valid=b['emitted'],
           projection_joint=e['joint']))
    assert len(out)==12;write('collectif',out)
    print('Known 24',sum(int(r['known24']) for r in out),sum(int(r['certified']) for r in out))
    print('Alarms',sum(int(r['swap_false']) for r in out),sum(int(r['new_false']) for r in out),sum(int(r['new_valid']) for r in out))
def choices():
    # Delete whole objects, never one isolated rewrite. A paired object bootstrap is descriptive.
    from choix_eval import direction,metrics
    f=read('choice');obj=np.array([v['obj'] for v in f['cases']])
    out=[]
    for dose in [8,32]:
        R=[x for x in rows('choix') if int(x['dose'])==dose]
        assert np.array_equal(obj,[int(x['obj']) for x in R])
        A=lambda k:np.array([float(x[k]) for x in R])
        a=direction(A('first_u'),A('first_m'));b=direction(np.sign(A('pred_u')),np.sign(A('pred_m')))
        m=np.array([[(obj==i).astype(int)@v.astype(int) for v in [a!=0,b!=0,(a==b)&(a!=0)]] for i in range(24)])
        w=np.random.default_rng(190).multinomial(24,[1/24]*24,size=40000)@m
        den=w[:,0]+w[:,1]
        scores=2*w[den>0,2]/den[den>0]
        lo,hi=np.quantile(scores,[.025,.975])
        leave=[metrics(a[obj!=i],b[obj!=i])['f1'] for i in range(24)]
        out.append(dict(dose=dose,n=24,objects_with_switch=sum(m[:,0]>0),leave_min=min(leave),leave_max=max(leave),
           bootstrap_lo=lo,bootstrap_hi=hi,undefined=sum(den==0),same=sum((a!=0)&(np.array([r['form'] for r in R])=='same')),
           true_A=sum((a!=0)&(A('truth')==1)),neutral_good=sum((a!=0)&(A('neutral_ok')==1)),
           u_bad_m_good=sum((a!=0)&(A('u')==-A('truth'))&(A('m')==A('truth'))),
           arm1_wrong=sum((a!=0)&(A('first_u')==-A('truth')))))
    write('choix_sensibilite',out)
def hist():
    f=read('derniere');g=read('fenetre');x=f['counts']
    assert f['long']==g['extra']['n_long']==15830 and f['total']==939343
    out=[]
    for k in ['past','none','end','seen']:
        a,b=[x.get(k+'_'+str(i),0) for i in (0,1)]
        out.append(dict(zone=k,identical=a,changed=b,total=a+b))
    assert sum(u['changed'] for u in out)==95
    write('cibles',out);print('Final target',out,f['mismatch'])
def test():
    # The counts include every ordered recoding even when the answer falls outside the two letters.
    for s in rows('stages'):
        assert int(s['n'])==48
    for model in ['rlvr','sft','qwen']:
        assert len(read('cross-'+model)['rows'])==24
    for s in ['smol','pythia','third']:
        f=read('new-'+s)
        assert f['complete'] and all(c['done'] for c in f['cases'])
        print(s,sum(len(r['paths']) for r in f['cases']))
if __name__=='__main__':stars();choices();hist();test();import recoder;recoder.main()
