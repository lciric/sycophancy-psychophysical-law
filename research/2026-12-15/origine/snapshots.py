"""Download public revisions; no credential and no repository code."""
import os,hashlib,time,json
from pathlib import Path
os.environ.update(HF_HUB_DISABLE_XET='1',HF_HUB_DOWNLOAD_TIMEOUT='180',HF_HUB_DISABLE_TELEMETRY='1')
from huggingface_hub import hf_hub_download
def digest(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def get():
    for k,obj in json.loads(Path('archives.json').read_bytes()).items():
        for f,checksum in obj['files'].items():
            for n in range(4):
                try:
                    path=hf_hub_download(obj['repo'],f,repo_type='dataset',revision=obj['revision'],local_dir=k,token=False)
                    assert digest(path)==checksum
                    print(k,f,checksum[:12],flush=True);break
                except Exception:
                    if n==3:raise
                    time.sleep(8)
if __name__=='__main__':get()
