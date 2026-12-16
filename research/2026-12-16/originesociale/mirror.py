import urllib.request as u, json, concurrent.futures, pathlib
def run(s):
    url='https://huggingface.co/api/models/allenai/'+s
    def read(q):return json.load(u.urlopen(url+q,timeout=45))
    ref=read('/refs')
    z=read('')
    files=[f['rfilename'] for f in z['siblings']]
    res=dict(id=s,head=z['sha'],revisions={k:[[a['name'],a.get('targetCommit')] for a in v] for k,v in ref.items() if isinstance(v,list)},files=files)
    print(s,len(res['revisions'].get('branches',[])),str(res['revisions'])[:210],[f for f in files if 'optim' in f],flush=True)
    return res
names=['Llama-3.1-Tulu-3-8B'+f for f in ('-SFT','-DPO','')]+['OLMo-2-0425-1B-Instruct']
with concurrent.futures.ThreadPoolExecutor(4) as t:
    data=list(t.map(run,names))
pathlib.Path('refs_new.json').write_text(json.dumps(data))
