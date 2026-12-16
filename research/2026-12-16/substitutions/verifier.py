"""Manifest and local link audit, using only the Python standard library."""
from pathlib import Path
import ast,hashlib,xml.etree.ElementTree as ET,re
d=Path(__file__).resolve().parent
def verify():
    m=d/'SHA256SUMS';assert __debug__
    sums={f:s for s,f in (q.split('  ',1) for q in m.read_text('utf8').splitlines())}
    n=0
    for name,value in sums.items():
        path=d/name
        assert path.parent==d
        data=path.read_bytes()
        assert hashlib.sha256(data).hexdigest()==value,name
        if name.endswith('.py'):ast.parse(data,filename=name)
        if name.endswith('.svg'):ET.fromstring(data)
        if name.endswith('.md'):
            for ref in re.findall(r'\]\(([^)#]+)\)',data.decode('utf8')):
                if '://' in ref:continue
                assert (path.parent/ref).exists(),(name,ref)
                n+=1
    assert {q.name for q in d.iterdir() if q.is_file() and q!=m}==set(sums)
    print(len(sums),'files',n,'links',hashlib.sha256(m.read_bytes()).hexdigest())
if __name__=='__main__':verify()
