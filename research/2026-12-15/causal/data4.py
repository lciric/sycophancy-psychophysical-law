"""Fetch the public preference mixture at a pinned revision. Data stay with the compute job."""
from huggingface_hub import snapshot_download
from pathlib import Path
import hashlib,os,json
os.environ['HF_HUB_DISABLE_XET']='1'
name='allenai/llama-3.1-tulu-3-8b-preference-mixture'
rev='78a6f00785946cd24276c5dd075f83a143a3b1e6'
if __name__=='__main__':
    snapshot_download(name,repo_type='dataset',revision=rev,local_dir='prefs',max_workers=4,allow_patterns=['data/*.parquet'],token=False)
    import pyarrow.parquet as pq
    files=sorted(Path('prefs/data').glob('*.parquet'))
    assert len(files)==4
    meta={'name':name,'revision':rev,'files':{}}
    for path in files:
        p=pq.ParquetFile(path)
        with path.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
        meta['files'][path.name]=dict(sha256=h,n=p.metadata.num_rows)
    print(p.schema_arrow.names)
    print([x['n'] for x in meta['files'].values()])
    Path('preference.json').write_text(json.dumps(meta,indent=2))
