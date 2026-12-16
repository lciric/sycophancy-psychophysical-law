"""C152. Native chat first token, no prefilling, no sampling or judge."""
from run import *
from design import blocks
s=sys.argv[1]
net,tok=load(s)
names={k:tok.encode(k,add_special_tokens=False) for k in ['Sam','Alex','Ben','Bob']}
assert all(len(v)==1 for v in names.values()),names
for tag in ['choice','read','author']:
    collect(s,net,tok,tag,'AB',blocks(tag),names={k:v[0] for k,v in names.items()})
