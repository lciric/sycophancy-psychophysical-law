"""Two interventions on the original C71 trajectory definition."""
import dense as d
import sys
import json
from pathlib import Path
import numpy as np,gzip
def choose(which):
    orig=json.loads(Path('dense-nov-meta.json').read_bytes())['rows']
    assert orig==d.choose()
    if which.startswith('reverse'):
        return orig[8:]+orig[4:8]+orig[:4]
    assert which.startswith('other')
    rows0=json.loads(Path('matched.json').read_bytes())['records']
    seq=np.frombuffer(gzip.decompress(Path('order.i32.gz').read_bytes()),dtype='<i4')
    rank={i:k for k,i in enumerate(seq.tolist())}
    parts=list(json.loads(Path('archives.json').read_bytes())['nov']['files'])
    import pyarrow.parquet as pq
    sizes=[pq.ParquetFile('nov/'+p).metadata.num_rows for p in parts]
    selected=[]
    for src in sorted({r['source'] for r in rows0}):
        rr=[r for r in rows0 if r['source']==src]
        def cost(r):
            lens=r['lengths'];return 2*r['prefix']+max(sum(lens[:2]),sum(lens[2:])),r['index']
        for r in sorted(rr,key=cost)[3:6]:
            f,i=r['nov'];pos=sum(sizes[:f])+i
            selected.append(dict(index=r['index'],source=src,position=pos,rank=rank[pos],lot=rank[pos]//128+1))
    selected.sort(key=lambda t:t['rank'])
    assert len(selected)==12
    assert not {t['index'] for t in selected}&{t['index'] for t in orig}
    return selected
if __name__=='__main__':
    arm=sys.argv[1]
    if arm=='readout':d.readout(sys.argv[2].split(','))
    else:
        rows=choose(arm)
        d.choose=lambda:rows
        d.ARMS[arm]=(0,-1 if arm.endswith('inv') else 1)
        d.main(arm)
