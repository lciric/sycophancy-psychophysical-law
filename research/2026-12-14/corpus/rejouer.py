"""Rejoue toutes les analyses localement. Pas de réseau ni d'inférence."""
from pathlib import Path
import hashlib,sys,csv,math,os,subprocess
here=Path(__file__).resolve().parent
repo=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve()
expected=here/'calculs'
assert not out.is_relative_to(here) and out!=here.parent
out.mkdir(exist_ok=True,parents=True)
env={**os.environ,'OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','OMP_NUM_THREADS':'1','PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1'}
for line in (here/'EMPREINTES.txt').read_text(encoding='utf8').splitlines():
    p=here/line[66:];v=p.read_bytes()
    assert line[:64] in (hashlib.sha256(v).hexdigest(),hashlib.sha256(v.replace(b'\r\n',b'\n')).hexdigest()),p
def run(script,*args):
    print(script,flush=True)
    subprocess.run([sys.executable,'-B',here/(script+'.py'),out,*args],env=env,check=True)
run('origine',repo)
for s in ('initial','bornes','validation','prediction','secantes','alternatives','placebo','ordinal','decimal_check','chiffres','verification'):run(s)
run('figures',out)
def same(a,b):
    if a==b:return True
    try:return math.isclose(float(a),float(b),rel_tol=1e-6,abs_tol=1e-6)
    except ValueError:return False
def parse(p):
    with p.open(encoding='utf8',newline='') as f:return list(csv.reader(f))
checks=0;n=0
for f in expected.glob('*.csv'):
    n+=1
    rows=parse(f);dest=parse(out/f.name)
    assert len(rows)==len(dest),(f,len(rows),len(dest))
    for j,(ra,rb) in enumerate(zip(rows,dest)):
        assert len(ra)==len(rb) and all(same(a,b) for a,b in zip(ra,rb)),(f,j,ra,rb)
        checks+=len(ra)
for fn in ['Population.svg','Historique.svg']:
    assert (out/fn).read_text(encoding='utf8')==(here/fn).read_text(encoding='utf8'),fn
assert n>=30 and checks>10000
print('OK',n,'tables,',checks,'champs contrôlés et deux figures reproduites.')
