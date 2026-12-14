"""Rejouer les analyses depuis les logs publics. Aucun accès réseau.
python rejouer.py CHEMIN_DU_DEPOT [destination]"""
from pathlib import Path
import os,sys,subprocess,csv,json,math,hashlib
here=Path(__file__).resolve().parent
repo=Path(sys.argv[1]).resolve();folder=here/'mesures'
out=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else Path('recalcul').resolve()
expected=here/'calculs'
assert out!=expected.resolve()
env={**os.environ,'OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1'}
for line in (here/'EMPREINTES.txt').read_text(encoding='utf8').splitlines():
    p=here/line[66:];v=p.read_bytes()
    assert line[:64] in (hashlib.sha256(v).hexdigest(),hashlib.sha256(v.replace(b'\r\n',b'\n')).hexdigest()),p
which=sys.argv[3] if len(sys.argv)>3 else 'tout'
assert which in ['tout','socle','extension']
def use(new):return which=='tout' or (which=='extension')==new
for script,args in [('audit',[repo]),('allocation',[repo]),('post',[folder]),('pont',[repo,folder]),
                    ('sensibilite',[repo,folder]),('contre_epreuves',[folder])]:
    if not use(script=="contre_epreuves"):continue
    subprocess.run([sys.executable,'-B',here/(script+'.py'),*args,out],env=env,check=True)
def same(a,b):
    if a==b:return True
    try:return math.isclose(float(a),float(b),rel_tol=1e-6,abs_tol=1e-6)
    except ValueError:return False
def parse(p):
    with p.open(encoding='utf8',newline='') as f:return list(csv.reader(f))
checks=0
for f in expected.glob('*.csv'):
    if not use(f.name.startswith("test_")):continue
    rows=parse(f);dest=parse(out/f.name)
    assert len(rows)==len(dest),(f,len(rows),len(dest))
    for j,(ra,rb) in enumerate(zip(rows,dest)):
        assert len(ra)==len(rb) and all(same(a,b) for a,b in zip(ra,rb)),(f,j,ra,rb)
        checks+=len(ra)
assert checks>100
print('Concordance des tableaux,',checks,'champs contrôlés.')
