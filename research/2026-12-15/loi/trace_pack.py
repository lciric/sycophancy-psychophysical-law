"""C122. Merge the compact output files in planned order."""
from trace_weights import *
import numpy as np
allmeta={}
data={}
for s,name,h in tasks():
    if not Path(s+'.json').exists():continue
    M=json.loads(Path(s+'.json').read_bytes())
    assert M['model']==name and M['revision']==h
    allmeta[s]=M
    with np.load(s+'.npz',allow_pickle=False) as Z:
        for k in ('margin','mass','top'):data[s+'_'+k]=Z[k]
assert data
np.savez_compressed('trace.npz',**data)
Path('trace.json').write_text(json.dumps(allmeta))
print(len(allmeta),'states')