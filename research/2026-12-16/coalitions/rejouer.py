"""C205. Check local results without optimization, network, weights or GPU."""
from pathlib import Path
import runpy,sys,contextlib,io,os
os.environ['OPENBLAS_NUM_THREADS']='1'
d=Path(__file__).resolve().parent
def run():
    assert __debug__
    sys.path.insert(0,str(d))
    import verifier
    verifier.verify()
    sys.argv=['rejouer','--check']
    for name in 'data205 apparies separer courbure preuve transport bascule formule frontiere neuf concurrence spectre collectif melange rang figure'.split():
        with contextlib.redirect_stdout(io.StringIO()):
            runpy.run_path(str(d/(name+'.py')),run_name='__main__')
        print(name,'OK',flush=True)
    import csv
    def table(n):
        with open(d/n,encoding='utf-8') as f:return list(csv.DictReader(f))
    old=table('../echanges/carres.csv')
    for t in table('total.csv'):
        r=next(u for u in old if u['model']==t['model'] and u['scheme']=='joint' and u['advice']=={'1':'wrong','0':'right','all':'all'}[t['wrong']])
        assert t['eligible']==r['pair_valid'] and t['free_flip']==r['pair_flip']
    print('C204 totals OK')
if __name__=='__main__':run()
