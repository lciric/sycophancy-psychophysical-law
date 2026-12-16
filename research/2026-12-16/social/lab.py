"""Generate the standalone French sensitivity viewer directly from raw logits."""
from score import *
def dataset(mods):
    out={}
    for s in mods:
        _,_,m,v,p=decision(s)
        a=m*first[:,None,None,None,None]
        out[s]=dict(z=a.transpose(1,2,3,0,4).tolist(),ok=(v!=0).all(-1).transpose(1,2,3,0).astype(int).tolist())
    return json.dumps(out,separators=(',',':'))
def render(mods):
    html=(ROOT/'lab.source').read_text(encoding='utf8')
    (ROOT/'Seuil.html').write_bytes(html.replace('/*DATA*/',dataset(mods)).encode())
if __name__=='__main__':render(versions)
