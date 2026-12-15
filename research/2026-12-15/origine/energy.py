"""Descriptive calibration against squared-norm shares. The energy split is fixed by the two prefixes."""
from probe_scores import *
import csv
def main(dest):
    with (dest/'span_groups.csv').open(encoding='utf8') as f:rows=list(csv.DictReader(f))
    w=boot(16);total=np.array([float(r['full']) for r in rows]);assert (total>0).all()
    results=[]
    for group,k in zip('ABC',read('span-meta')['shares']):
        a=np.array([float(r[group]) for r in rows]);y=w@a/(w@total)
        results.append(dict(group=group,energy=k,**interval('share',y),**interval('excess',y-k,3)))
    save(dest,'energy',results)
if __name__=='__main__':main(Path(sys.argv[1]))
