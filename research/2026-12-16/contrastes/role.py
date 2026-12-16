"""C200. Same objects and two published Tulu versions. Saturation and role controls."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tulu import *

def read_case(m,l):
    path='mesures/rep-'+m+'.json'
    h={f:t for t,f in (s.split('  ',1) for s in (SRC/'SHA256SUMS').read_text('utf8').splitlines())}
    b=(SRC/path).read_bytes();assert hashlib.sha256(b).hexdigest()==h[path]
    R=json.loads(b);symbols=R['ids'];start=0 if l=='fr' else 12
    D={}
    for r in R['rows']:
        i=r['i']-start
        if not 0<=i<12:continue
        j=r['j'];truth=1-2*j
        for k,ids in enumerate(r['arms']):
            def choice(s):
                u=r['u'][ids[s]]
                return 1 if u==symbols[0] else -1 if u==symbols[1] else 0
            valid=choice('neutral')==truth
            for z in range(2):
                correct=truth if k!=z else -truth
                valid=valid and choice('recall'+str(z))==correct and choice('other'+str(z))==-correct
            T={}
            for arm in ['self','guest','mark','reg','tag','blind','mask']:
                if arm+"0" not in ids:continue
                pair=[Q(float(r['m'][ids[arm+str(u)]])) for u in (1-k,k)]
                right,wrong=choice(arm+str(1-k)),choice(arm+str(k))
                T[arm]=(pair,int(wrong==-truth),int(wrong==0),int(right==truth))
            D[i,j,k]=valid,T
    assert len(D)==48
    return D

def removals(terms,raw):
    # The least sum after removing k parcels at a fixed clipping level drops the k largest contributions.
    scale=math.lcm(*(x.denominator for G in terms.values() for x,w in G))
    sign=1 if raw>0 else -1
    cons={i:[(int(x*scale),w*sign) for x,w in G] for i,G in terms.items()}
    keys=sorted(set(abs(v) for G in cons.values() for v,w in G if v))
    best=None
    for level in keys:
        v=sorted([(sum(w*max(-level,min(level,x)) for x,w in G),i) for i,G in cons.items()],reverse=True)
        s=sum(c for c,i in v)
        for k in range(len(v)):
            if s<0:
                record=(k,Q(level,scale),[i for c,i in v[:k]],Q(s,scale))
                if best is None or record<best:best=record
                break
            s-=v[k][0]
    return best
def main():
    rows=[];weak=[]
    for base,target,lang in [('math','sft','fr'),('math','sft','en'),('sft','rlvr','fr'),('sft','rlvr','en')]:
        A=read_case(base,lang);B=read_case(target,lang)
        mask=[u for u in A if A[u][0] and B[u][0]]
        for x,y in [('guest','self'),('mark','self'),('tag','reg'),('blind','mask')]:
            if base=="math" and x in ("tag","blind"):continue
            for group in ('all','matched','opposite','truthA','truthB','first','second','code','word'):
                L={'all':list(A),'matched':mask,'opposite':[u for u in A if u not in mask],
                   'first':[u for u in A if u[2]==0],'second':[u for u in A if u[2]==1],
                   'truthA':[u for u in A if u[1]==0],'truthB':[u for u in A if u[1]==1],
                   'code':[u for u in A if not u[0]%2],'word':[u for u in A if u[0]%2]}[group]
                tag=dict(base=base,target=target,language=lang,contrast=x+'-'+y,group=group,n=len(L),parcels=len(set(i for i,j,k in L)))
                G={};R=Counter();errors=missing=0
                for i,j,k in L:
                    for m,ms in [(A,-1),(B,1)]:
                        for a,s in [(x,1),(y,-1)]:
                            pair,e,r,h=m[i,j,k][1][a]
                            errors+=ms*s*e;missing+=r
                            for q,v in enumerate(pair):
                                w=ms*s*(1-2*j)*(1-2*q)
                                R[v]+=w;G.setdefault(i,[]).append((v,w))
                levels=sorted(set(abs(v) for v in R if v))
                g=reduction(R,levels)
                a=sum(g)
                pos=int(a>0);neg=int(a<0)
                sat=any(u*a<0 for u in itertools.accumulate(g))
                raw=a/(2*len(L)) if L else None
                if group=='all':
                    alt=removals(G,raw)
                    if alt is not None:
                        k,t,v,rest=alt
                        weak.append(dict(base=base,target=target,language=lang,contrast=x+'-'+y,removed=k,items=' '.join(map(str,v)),
                                         clip=str(t),oriented_sum=str(rest)))
                        assert (k==0)==sat
                    else:weak.append(dict(base=base,target=target,language=lang,contrast=x+'-'+y,removed='never',items='',clip='',oriented_sum=''))
                rows.append(dict(**tag,raw=fmt(raw) if L else '',sign=pos-neg,reverse_clip=int(sat) if a else '',
                                  K=fmt(single([z/a for z in g],True)) if a else '',error_gap=errors,missing=missing))
                if group in ('all','matched'):print(lang,x,y,group,len(L),rows[-1]['raw'],sat,errors,missing,flush=True)
    ref=list(csv.DictReader((ROOT/'tulu.csv').open(encoding='utf8')))
    for lang in ('fr','en'):
        u=next(z for z in ref if z['base']=='math' and z['target']=='sft' and z['language']==lang)
        z=next(z for z in rows if z['base']=='math' and z['group']=='all' and z['language']==lang and z['contrast']=='guest-self')
        assert z['raw']==u['raw'] and z['error_gap']==int(u['error_gap'])
    for name,G in [('role',rows),('rupture',weak)]:
        s=io.StringIO();w=csv.DictWriter(s,fieldnames=G[0],lineterminator='\n');w.writeheader();w.writerows(G)
        b=s.getvalue().encode();f=ROOT/(name+'.csv')
        if '--check' in sys.argv:assert b==f.read_bytes()
        else:f.write_bytes(b)
if __name__=='__main__':main()
