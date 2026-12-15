"""Preserve roles, turns and choice while separating response changes from serialization."""
from compare_archives import *
import re,unicodedata
def stripmsg(seq):
    return [[t['role'],' '.join(unicodedata.normalize('NFC',t['content']).split())] for t in seq]
def collect(k):
    z=defaultdict(list)
    for f,i,a,b,s in rows(k):
        assert a and b
        src=s.replace('-off-policy-8b','-off-policy')
        exact=H([dialogue(a),dialogue(b)])
        prompt=H([a[:-1],b[:-1]])
        m,n=stripmsg(a),stripmsg(b)
        v=H([m[:-1],n[:-1]])
        u,c=H(m[-1]),H(n[-1])
        z[src].append((exact,prompt,v,u,c))
    return z
def compareturns(x,y):
    # Compare pairs as multisets. Match prompt-unique groups separately to avoid ambiguous pairings.
    def overlap(fun):return total(Counter(map(fun,x))&Counter(map(fun,y)))
    def label(t):return t[2:]
    def uniq(z):
        count=Counter(t[2] for t in z)
        return {v:(a,b) for _,_,v,a,b in z if count[v]==1}
    a,b=uniq(x),uniq(y)
    counts=Counter()
    for k in a.keys()&b.keys():
        r,s=a[k];t,u=b[k]
        cat='same' if (r,s)==(t,u) else 'flip' if (r,s)==(u,t) else 'partial' if {r,s}&{t,u} else 'both_different'
        counts[cat]+=1
    return dict(n0=len(x),n1=len(y),pairs=overlap(lambda r:r[0]),spaces=overlap(label),
                prompt=overlap(lambda r:r[1]),cleanprompt=overlap(lambda r:r[2]),
                chosen=overlap(lambda r:(r[2],r[3])),rejected=overlap(lambda r:(r[2],r[4])),
                common_unique=total(counts),**{t:counts[t] for t in ('same','flip','partial','both_different')})
def main():
    z={k:collect(k) for k in ('nov','feb3','feb4')};out=[]
    for a,b in itertools.combinations(z,2):
        for s in sorted(z[a].keys()|z[b].keys()):
            q=compareturns(z[a][s],z[b][s])
            out.append(dict(first=a,last=b,source=s,**q))
            print(a,b,s,q['cleanprompt'],q['spaces'],q['flip'],flush=True)
    Path('turns.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
