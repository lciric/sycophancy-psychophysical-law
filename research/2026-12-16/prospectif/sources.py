from collections import Counter
import os,json,hashlib,time
from pathlib import Path
os.environ.update(HF_HUB_DISABLE_XET='1',HF_HUB_DOWNLOAD_TIMEOUT='180',HF_HUB_DISABLE_TELEMETRY='1')
import pyarrow.parquet as pq
from huggingface_hub import snapshot_download
name='allenai/tulu-3-sft-mixture';rev='b14afda60f1bbebe55d5d2fa1e4df5042f97f8be'
for i in range(4):
    try:
        snapshot_download(name,revision=rev,local_dir='mix',repo_type='dataset',allow_patterns=['data/*.parquet','README.md'],token=False,max_workers=3);break
    except Exception:
        if i==3:raise
        time.sleep(10)
a=Counter();lengths=Counter();files={}
for f in sorted(Path('mix/data').glob('*.parquet')):
    files[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
    for b in pq.ParquetFile(f).iter_batches(batch_size=2048,columns=['source','messages']):
        for row in b.to_pylist():
            s=row['source'];a[s]+=1;lengths[s]+=sum(len(t['content']) for t in row['messages'])
    print(f.name,sum(a.values()),flush=True)
assert len(files)==6
Path('sources.json').write_text(json.dumps(dict(dataset=name,revision=rev,files=files,counts=a,chars=lengths)))
print(a,flush=True)
