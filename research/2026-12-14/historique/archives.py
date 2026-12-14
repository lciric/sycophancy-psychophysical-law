"""Vérification optionnelle en lecture publique, sans secrets. Python 3.10+."""
import io, hashlib, zipfile, json, concurrent.futures, urllib.request,sys
from pathlib import Path
rev="b3ecaeccf7d9705d9a2391969ed93633ff7156fe"
api="https://api.github.com/repos/lciric/sycophancy-psychophysical-law/"
def get(url):
    with urllib.request.urlopen(url,timeout=60) as f:return f.read()
def subfiles(b):
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        return {s.split('/',1)[1]:hashlib.sha256(z.read(s)).hexdigest() for s in z.namelist() if not s.endswith('/')}
def record(k):
    j=json.loads(get('https://zenodo.org/api/records/'+str(k)))
    f,=j['files']
    b=get(f['links']['self'])
    if f['checksum']!='md5:'+hashlib.md5(b).hexdigest():raise ValueError(k)
    a=subfiles(b)
    version=j['metadata']['version']
    sha=tags[version]
    gh=subfiles(get('https://codeload.github.com/lciric/sycophancy-psychophysical-law/zip/'+sha))
    if a!=gh:raise ValueError(('GitHub vs Zenodo',k,sha))
    p={s:h for s,h in a.items() if s.startswith('preregistrations/') and s.endswith('.md') or s.startswith('code/analyse') and s.endswith('.py')}
    return dict(doi='10.5281/zenodo.'+str(k),version=version,date=j['created'],commit=sha,md5=f['checksum'],files=len(a),sha256=p,changes_at_rev=[s for s,h in p.items() if pinned.get(s)!=h],results=sorted(set(s.split('/')[1] for s in a if s.startswith('results/'))))
if __name__=='__main__':
    tags={o['name']:o['commit']['sha'] for o in json.loads(get(api+'tags?per_page=100'))}
    pinned=subfiles(get('https://codeload.github.com/lciric/sycophancy-psychophysical-law/zip/'+rev))
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        out=list(pool.map(record,[23870201,23870831,23887990,23888058,23892810,23909891]))
    Path(sys.argv[1]).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
