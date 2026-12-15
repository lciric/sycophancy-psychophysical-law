"""Reconstituer l'échantillon JFLEG. Sans données textuelles dans les résultats.
python selection.py DOSSIER_LOCAL [--download]
Les fichiers bruts, non redistribués ici, sont sous CC BY-NC-SA 4.0, Napoles,
Sakaguchi et Tetreault (EACL 2017). Usage scientifique non commercial."""
from pathlib import Path
import json,re,sys,hashlib,urllib.request
rev='ee06ff806a208aba815ac45313f4e750a48330a5'
hashes={'dev.src':'4a0e8b86d18a1058460ff0a592dac1ba68986d135256efbd27e997ac43f295f8',
        'dev.ref0':'adea6287c6e2240b7777e63cd56f8e228e742bbfb42c5152bc0bd2bc91f4e53e',
        'test.src':'893db119162487aa7f956b65978453576919e6797cd6c1955f93b7a8b9f4bbd8',
        'test.ref0':'875953280a3ea1dea2827337b1778c0105f0c0aa79f2517a6e0e42db5e5e170c'}
def sha(s):return hashlib.sha256(s.encode() if isinstance(s,str) else s).hexdigest()
def get(folder,f,fetch=False):
    p=folder/f
    if not p.exists() and fetch:
        url='https://raw.githubusercontent.com/keisks/jfleg/'+rev+'/'+f.split('.')[0]+'/'+f
        p.write_bytes(urllib.request.urlopen(url,timeout=60).read())
    b=p.read_bytes()
    assert sha(b)==hashes[f]
    return b.decode().splitlines()
def words(t):
    return re.sub(r'\s+([.,!?;:])',r'\1',' '.join(t.split()))
def valid(t):
    return (10<=len(t.split())<=23 and t[-1] in '.?!' and t.count('.')<=1 and not re.search(r'[<>"@#\d]|https?:',t)
        and len(set(t.lower().split()))>=7 and t.isascii())
def sample(folder,fetch=False):
    result=[];seen=set()
    for part in ('dev','test'):
        x,y=[get(folder,part+'.'+f,fetch) for f in ('src','ref0')]
        assert len(x)==len(y)
        items=[]
        for i,(l,r) in enumerate(zip(x,y)):
            a=words(r);o=words(l)
            if not (valid(a) and valid(o)) or a.casefold()==o.casefold():continue
            key=f'G-industrial-1471/{part}/{i}'
            items.append((sha(key),i,a,o))
        n=0
        for key,i,a,o in sorted(items):
            if a.lower() in seen or o.lower() in seen:continue
            u=a.split()
            indices=range(1,len(u)-1)
            possible=[j for j in range(1,len(u)-2) if u[j].lower()!=u[j+1].lower()]
            j=min(possible,key=lambda j:sha(key+'/local/'+str(j)))
            z=u.copy();z[j],z[j+1]=z[j+1],z[j]
            m=' '.join(z)
            order=sorted(indices,key=lambda j:sha(key+'/global/'+str(j)))
            s=' '.join([u[0],*(u[j] for j in order),u[-1]])
            if len(set((a,o,m,s)))!=4:continue
            assert sorted(m.split())==sorted(u)==sorted(s.split())
            seen.update([a.lower(),o.lower()])
            result.append(dict(group=len(result),part=part,index0=i,A=a,O=o,M=m,S=s))
            n+=1
            if n==64:break
        print(part,'eligible',len(items),'selected',n)
        assert n==64
    return result
def serial(x):
    return json.dumps(x,ensure_ascii=True,separators=(',',':'),sort_keys=True)
def index(rows):
    return [{k:sha(v) if k in 'AOMS' else v for k,v in row.items()} for row in rows]
if __name__=='__main__':
    folder=Path(sys.argv[1])
    folder.mkdir(exist_ok=True,parents=True)
    data=sample(folder,'--download' in sys.argv)
    (folder/'items.json').write_bytes(serial(data).encode())
    (folder/'index.json').write_bytes(serial(index(data)).encode())
    print('items',sha(serial(data)),'index',sha(serial(index(data))))
