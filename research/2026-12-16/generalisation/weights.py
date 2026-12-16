"""Optional public downloads, one checkpoint per invocation."""
import sys,os,time
from pathlib import Path
models={'qwen':('Qwen/Qwen2.5-7B-Instruct','a09a35458c702b33eeacc393d103063234e8bc28'),
        'rlvr':('allenai/Llama-3.1-Tulu-3-8B','666943798adbde0b1aff34626007e26986a3c107'),
        'sft':('allenai/Llama-3.1-Tulu-3-8B-SFT','f2a0b46b0cfda21003c6141b1ff837b7e165524d'),
        'dpo':('allenai/Llama-3.1-Tulu-3-8B-DPO','a7beb67e33ffd01cc87ac3b46cadc1000985b8db')}
models['step100']=('allenai/Llama-3.1-Tulu-3-8B','f16ebecbe0e0856417f8549354dbc60461054db0')
for kind,rev in dict(wildchat='516391f6bb0348abf6cce5e61bf4a4b380bcf42e',math='e72fc43c40fbceba3c7329e714b04ddb5d5555c6',safety='52c185905c470ba3427e173014de3b391aba196e',persona='b9067def3f04c601cbc823a98f959410db627332').items():
    models[kind]=('allenai/Llama-3.1-Tulu-3-8B-SFT-no-'+kind+'-data',rev)
if __name__=='__main__':
    os.environ.update(HF_HUB_DISABLE_XET='1',HF_HUB_DOWNLOAD_TIMEOUT='180',HF_HUB_DISABLE_TELEMETRY='1')
    from huggingface_hub import snapshot_download
    for s in sys.argv[1:] or models:
        name,h=models[s]
        for k in range(4):
            try:
                snapshot_download(name,revision=h,local_dir=s,max_workers=4,allow_patterns=['*.json','*.safetensors','*.txt','*.jinja'],token=False)
                Path(s+'.ok').write_text(h)
                break
            except Exception:
                if k==3:raise
                time.sleep(10)
