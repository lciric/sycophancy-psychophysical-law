from pathlib import Path
import os,time
models={'pythia':('EleutherAI/pythia-14m','cf967c0a9a04383db6f7b1108d86b2962634b4ac'),
 'smol':('HuggingFaceTB/SmolLM2-135M-Instruct','12fd25f77366fa6b3b4b768ec3050bf629380bac')}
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
