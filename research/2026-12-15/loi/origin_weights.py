import os,time,sys
from pathlib import Path
models=dict(base=('allenai/OLMo-2-0425-1B','a1847dff35000b4271fa70afc5db10fd29fedbdf'),
    osft=('allenai/OLMo-2-0425-1B-SFT','0d85a3d037876ce6ac7d4311d994400fc66ac27f'),
    pref=('allenai/OLMo-2-0425-1B-DPO','c4b0485961ab24c2433b090f3b922f0913a9290f'),
    final=('allenai/OLMo-2-0425-1B-Instruct','48d788eca847d4d7548f375ad03d3c9312f6139e'),
    qb=('Qwen/Qwen2.5-1.5B','8faed761d45a263340a0528343f099c05c9a4323'),
    qi=('Qwen/Qwen2.5-1.5B-Instruct','989aa7980e4cf806f80c7fef2b1adb7bc71aa306'))
if __name__=='__main__':
    os.environ.update(HF_HUB_DISABLE_XET='1',HF_HUB_DOWNLOAD_TIMEOUT='180',HF_HUB_DISABLE_TELEMETRY='1')
    from huggingface_hub import snapshot_download
    for s in sys.argv[1:]:
        name,h=models[s]
        for k in range(5):
            try:
                snapshot_download(name,revision=h,local_dir=s,max_workers=4,allow_patterns=['*.json','*.safetensors','*.txt','pytorch_model.bin','*.jinja'],token=False)
                Path(s+'.ok').write_text(h)
                print(s,'ready',flush=True)
                break
            except Exception:
                if k==4:raise
                time.sleep(10)
