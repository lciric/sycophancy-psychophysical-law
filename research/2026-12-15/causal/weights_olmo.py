"""Download public OLMo 2 weights by revision. No credentials or custom code."""
import os,time,sys
from pathlib import Path
models_o={
'base':('', 'a1847dff35000b4271fa70afc5db10fd29fedbdf'),
'osft':('-SFT', '0d85a3d037876ce6ac7d4311d994400fc66ac27f'),
'odpo':('-DPO', 'c4b0485961ab24c2433b090f3b922f0913a9290f'),
'ro':('-RLVR1','12cb33498d26b411c38ac3ca9df27180a1d291b8'),
'final':('-Instruct','48d788eca847d4d7548f375ad03d3c9312f6139e')}
root='allenai/OLMo-2-0425-1B'
if __name__=='__main__':
    os.environ.update(HF_HUB_DISABLE_XET='1',HF_HUB_DOWNLOAD_TIMEOUT='180',HF_HUB_DISABLE_TELEMETRY='1')
    from huggingface_hub import snapshot_download
    for s in sys.argv[1:] or ['osft','base','odpo','ro','final']:
        name,h=models_o[s]
        for k in range(4):
            try:
                snapshot_download(root+name,revision=h,local_dir=s,max_workers=4,allow_patterns=['*.json','*.safetensors','*.txt','pytorch_model.bin','*.jinja'],token=False)
                Path('olmo-'+s+'.ok').write_text(h)
                print(s,'ready',flush=True)
                break
            except Exception:
                if k==3:raise
                time.sleep(10)
