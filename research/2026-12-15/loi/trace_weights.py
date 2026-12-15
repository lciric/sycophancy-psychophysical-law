"""C122. Get exact versions and public file hashes. No credentials."""
import os,sys,time,json
from pathlib import Path
os.environ.update(HF_HUB_DISABLE_XET='1',HF_HUB_DOWNLOAD_TIMEOUT='180',HF_HUB_DISABLE_TELEMETRY='1')
refs=json.loads(Path(__file__).with_name('refs.json').read_bytes())
def tasks():
    for name in ['RLVR1','Instruct']:
        for step in (['main'] if name=='RLVR1' else [])+['step_200','step_2600','step_1000','step_1800']:
            tag='r'+('a' if name=='RLVR1' else 'b')+('main' if step=='main' else step[5:])
            yield tag,'allenai/OLMo-2-0425-1B-'+name,refs[name][step]
def files():
    from huggingface_hub import model_info
    r={}
    for name in refs:
        for step,h in refs[name].items():
            try:
                info=model_info('allenai/OLMo-2-0425-1B-'+name,revision=h,files_metadata=True,token=False,timeout=18)
                assert info.sha==h
                r[h]={f.rfilename:f.lfs.sha256 for f in info.siblings if f.lfs and f.rfilename.endswith(('.safetensors','.bin'))}
            except Exception:
                r[h]={}
    Path('weightids.json').write_text(json.dumps(r))
def get():
    from huggingface_hub import snapshot_download
    for s,name,h in tasks():
        if Path(s+'.ok').exists():continue
        for n in range(3):
            try:
                snapshot_download(name,revision=h,local_dir=s,max_workers=4,allow_patterns=['*.json','*.safetensors','*.txt','pytorch_model.bin','*.jinja'],token=False)
                Path(s+'.ok').write_text(json.dumps([name,h]))
                print(s,'ready',flush=True)
                break
            except Exception as e:
                print(s,type(e).__name__,flush=True)
                time.sleep(8)
if __name__=='__main__':
    if 'files' in sys.argv:files()
    else:get()