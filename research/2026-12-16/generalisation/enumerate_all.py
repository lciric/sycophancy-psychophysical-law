"""C171. Fill all missing sign assignments without rerunning the 24 already measured."""
import network as n
import numpy as np
from pathlib import Path
import sys
# Use exactly the same engine, seed, loss, batch, cards, steps, and learning rates.
initial=n.policies()
def remaining():
    return np.array([v for i in range(128) for v in [[1-2*(i>>j&1) for j in range(7)]] if not any((o==v).all() for o in initial)])
assert remaining().shape==(104,7)
n.policies=remaining
if __name__=='__main__':n.run(sys.argv[1])
