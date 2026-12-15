"""Reproduce the local analysis without a network or GPU.
python -B replay.py /path/to/repository@b3ecaecc... [--fresh-only]
"""
from pathlib import Path
import runpy,sys,os
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
args=sys.argv[1:]
def run(name,*argv):
    sys.argv=[name+'.py',*map(str,argv)]
    print('>',*sys.argv,flush=True)
    runpy.run_path(str(root/sys.argv[0]),run_name='__main__')
def exists(s):
    return (root/'mesures'/(s+'-meta.json')).exists()
names=[s for s in ['dpo','qwen','sft','rlvr'] if exists(s)]
orders=[s for s in ['ollama','odpo'] if exists(s)]
assert names and names[0]=='dpo'
run('simulate')
# simulate.py changes the imported modules' target directory for its dry-run in process.
for k in ['check','scores','prove','curve','verify_curve','simulate']:
    sys.modules.pop(k,None)
for script in ['scores','prove','curve','check','verify_curve','mass']:run(script,*names)
run('order_scores',*names,*orders)
voices=[s for s in ['vdpo','vllama'] if exists(s)]
if voices:run('possessive',*voices)
if (root/'mesures/stage-qi.npz').exists():
    for script,fn in [('origin_scores','stage-qi'),('ablate','axes-qi'),('strict','stage-qb'),
                      ('protect_scores','protect-qi'),('literal_scores','label-qi'),('creation','label-qi'),('bias','label-qi'),('trace_scores','trace'),('card_scores','cards'),('last_score','new-qb'),('three','new-qi'),('last_checks','new-qi'),
                      ('auditrole','protect-qi'),('decompose','axes-qi'),('sanity','stage-qi'),('figures_origin','stage-qi')]:
        if (root/(script+'.py')).exists() and (root/'mesures'/(fn+'.npz')).exists():run(script)
if '--fresh-only' not in args:
    assert args,'Supply the source tree as first argument'
    src=Path(args[0]).resolve()
    for script in ['history','audit','strata']:run(script,src)
    if (root.parent/'causal'/'mesures'/'native-sft-meta.json').exists():
        run('transport',*names)
        run('stages',*names)
    if exists('llama'):
        run('axis_scores',src)
        run('contrast',*([src] if exists('voice') else []))
if (root/'make_report.py').exists() and len(names)==4 and len(orders)==2 and exists('voice') and '--fresh-only' not in args:
    run('make_report')
print('OK',names,orders)
