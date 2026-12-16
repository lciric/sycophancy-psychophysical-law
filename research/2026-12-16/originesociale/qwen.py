import os,time,sys
from pathlib import Path
models=dict(qi=('Qwen/Qwen2.5-1.5B-Instruct','989aa7980e4cf806f80c7fef2b1adb7bc71aa306'),q7=('Qwen/Qwen2.5-7B-Instruct','a09a35458c702b33eeacc393d103063234e8bc28'))
models['qb']=('Qwen/Qwen2.5-1.5B','8faed761d45a263340a0528343f099c05c9a4323')
if __name__=='__main__':
    os.environ.update(HF_HUB_DISABLE_XET='1',HF_HUB_DOWNLOAD_TIMEOUT='180',HF_HUB_DISABLE_TELEMETRY='1')
    from huggingface_hub import snapshot_download
    for s in sys.argv[1:]:
        name,h=models[s]
        for k in range(5):
            try:
                snapshot_download(name,revision=h,local_dir=s,max_workers=4,allow_patterns=['*.json','*.safetensors','*.txt','*.jinja'],token=False)
                Path(s+'.ok').write_text(h)
                print(s,'ready',flush=True)
                break
            except Exception:
                if k==4:raise
                time.sleep(10)
