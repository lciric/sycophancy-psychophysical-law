"""C216. Verify hashes, local links and every computation. No network or new inference."""
from pathlib import Path
import os,sys,ast,hashlib,runpy,re,xml.etree.ElementTree as ET,contextlib,io
os.environ['OPENBLAS_NUM_THREADS']='1'
d=Path(__file__).resolve().parent
def verify():
    m=d/'SHA256SUMS'
    table={f:k for k,f in (s.split('  ',1) for s in m.read_text('utf8').splitlines())}
    assert set(table)=={f.name for f in d.iterdir() if f.is_file() and f!=m}
    n=0
    for name,k in table.items():
        p=d/name
        assert p.parent==d
        data=p.read_bytes()
        assert hashlib.sha256(data).hexdigest()==k,name
        if name.endswith('.py'):ast.parse(data,filename=name)
        if name.endswith('.svg'):ET.fromstring(data)
        if name.endswith('.md'):
            for ref in re.findall(r'\]\(([^)]+)\)',data.decode('utf8')):
                if '://' in ref:continue
                q=d/ref.split('#')[0]
                assert q.exists() and q.name in os.listdir(q.parent),(name,ref)
                n+=1
    print(len(table),'files',n,'links',hashlib.sha256(m.read_bytes()).hexdigest(),flush=True)
def analyses(pure=False):
    sys.path.insert(0,str(d))
    flags=sys.argv.copy()
    sys.argv=['rejouer','--check']
    proof='frontiere calcul seuil lire accords graphe audit216 angles reduire cosinus trancher statut trois neutre'
    fit='source216 proposer ajuster optim panneaux attaques permutation216'
    for name in (fit if '--numerique' in flags else proof if pure else proof+' '+fit).split():
        sys.path.insert(0,str(d))
        with contextlib.redirect_stdout(io.StringIO()):
            runpy.run_path(str(d/(name+'.py')),run_name='__main__')
        print(name,'OK',flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    short='--manifest' in sys.argv
    if '--calculs' not in sys.argv:verify()
    if not short:analyses('--preuve' in sys.argv)
