"""Audit oriented preference pairs without redistributing any message content."""
from pathlib import Path
from collections import Counter,defaultdict
import json,hashlib,itertools,sys
import pyarrow.parquet as pq
from snapshots import digest
def J(x):
    return json.dumps(x,ensure_ascii=True,separators=(',',':'),sort_keys=True)
def H(x):
    return hashlib.sha256(J(x).encode()).hexdigest()
def dialogue(seq):
    return H([[t['role'],t['content']] for t in seq])
archives=json.loads(Path('archives.json').read_bytes())
def rows(k):
    for index,(f,h) in enumerate(archives[k]['files'].items()):
        path=Path(k)/f
        assert digest(path)==h
        file=pq.ParquetFile(path)
        fields=['chosen','rejected']+(['source'] if 'source' in file.schema_arrow.names else [])
        n=0
        for batch in file.iter_batches(batch_size=512,columns=fields):
            for r in batch.to_pylist():
                yield index,n,r['chosen'],r['rejected'],r.get('source',k)
                n+=1
        assert n==file.metadata.num_rows
def pair(a,b):return dialogue(a),dialogue(b)
def total(x):return sum(x.values())
def compare(A,B):
    a=Counter(A);b=Counter(B)
    c=a&b;removed=a-b;added=b-a
    order=sum(t==u for t,u in zip(A,B))
    def rev(co):return Counter({(v,u):n for (u,v),n in co.items()})
    return dict(n_before=len(A),n_after=len(B),overlap=total(c),missing=total(removed),new=total(added),
                reversed_residual=total(removed&rev(added)),same_position=order,
                same_multiset=a==b,duplicates_a=len(A)-len(a),duplicates_b=len(B)-len(b))
def readall():
    data={};sources={};spots={};meta={}
    for k in archives:
        L=[];S=defaultdict(list)
        for f,i,a,b,src in rows(k):
            key=pair(a,b)
            L.append(key);S[src].append(key)
            if k=='feb4':spots[f,i]=(key,src)
        print(k,len(L),{t:len(u) for t,u in S.items()},flush=True)
        data[k]=L;sources[k]=S
        meta[k]=dict(count=len(L),sequence=H(L),multiset=H(sorted(L)),counts={s:len(t) for s,t in S.items()},
                     unique=len(set(L)),identical=sum(a==b for a,b in L))
    return data,sources,spots,meta
def main():
    data,sources,spots,meta=readall()
    pairs=[];by_source=[]
    for a,b in itertools.combinations(archives,2):
        pairs.append(dict(a=a,b=b,**compare(data[a],data[b])))
        if a in ('persona','taxonomy') or b in ('persona','taxonomy'):continue
        for s in sorted(set(sources[a])|set(sources[b])):
            by_source.append(dict(a=a,b=b,source=s,**compare(sources[a][s],sources[b][s])))
    inventory={k:Counter(v) for k,v in data.items()};old=[]
    for run,n in enumerate(['sample','serial-sample']):
        p=json.loads(Path(n+'.json').read_bytes())['rows']
        assert len(p)==64
        for i,r in enumerate(p):
            (x,y),s=spots[r['file'],r['row']]
            assert s==r['source']
            old.append(dict(lot=run+1,index=i,source=s,file=r['file'],row=r['row'],key=H([x,y]),
                signed={k:c[x,y] for k,c in inventory.items()},opposite={k:c[y,x] for k,c in inventory.items()}))
    main=dict(revisions=meta,pairs=pairs,sources=by_source,previous=old)
    Path('comparison.json').write_text(json.dumps(main,indent=1))
    print('done',flush=True)
if __name__=='__main__':main()
