"""C213. Certify the heuristic upper bounds without re-running a timed search."""
from inverse213 import *
def main():
    H=directions();R=[]
    for b,j in [(0,'00022002101011200201020100020012'),(3,'32332332331311233231323333323313')]:
        u=list(map(int,j))
        tag,h,w=solve(H[np.arange(32),u].tolist())
        assert tag=='collision'
        R.append(dict(base=b,choices=j,changes=sum(costs(b)[u]),support=' '.join(map(str,h)),values=' '.join(map(str,w))))
    emit('temoins',R)
if __name__=='__main__':main()
