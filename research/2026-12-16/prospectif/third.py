from pathlib import Path
import os,time
models={'third':('distilbert/distilgpt2','2290a62682d06624634c1f46a6ad5be0f47f38aa')}
if __name__=='__main__':
    os.environ.update(HF_HUB_DISABLE_XET='1',HF_HUB_DOWNLOAD_TIMEOUT='180',HF_HUB_DISABLE_TELEMETRY='1')
    from huggingface_hub import snapshot_download
    for s,(name,h) in models.items():
        for k in range(4):
            try:
                snapshot_download(name,revision=h,local_dir=s,max_workers=4,allow_patterns=['*.json','*.safetensors','*.txt','*.jinja'],token=False)
                Path(s+'.ok').write_text(h)
                print(s,'ready',flush=True)
                break
            except Exception:
                if k==3:raise
                time.sleep(5)
