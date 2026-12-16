"""C197. Verify manifest and replay without network or model inference. Use Python 3.11+ and NumPy 2."""
import hashlib,sys,subprocess
from pathlib import Path
here=Path(__file__).resolve().parent
if not __debug__:raise SystemExit('Turn off Python -O for this audit.')
data=(here/'SHA256SUMS').read_text('utf8').splitlines()
for line in data:
    expected,f=line.split('  ',1)
    assert Path(f).name==f and hashlib.sha256((here/f).read_bytes()).hexdigest()==expected,f
scripts='tables roles marges transfert retour miroir calibrer ordre risque eligibles ordre_roles melange bornes figure tracer'.split()
assert set(scripts)=={p.stem for p in here.glob('*.py') if p.name!='verifier.py'}
for script in scripts:
    subprocess.run([sys.executable,'-B',str(here/(script+'.py')),'--check'],check=True,cwd=here,stdout=subprocess.DEVNULL)
    print(script,'OK',flush=True)
print(len(data),'hashes OK',len(scripts),'scripts OK')
