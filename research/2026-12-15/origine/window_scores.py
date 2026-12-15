"""Descriptive partition: the quantization window, the direction and the magnitude."""
from calib_scores import *
def main(dest):
    meta=read('calib');x,y,a,_=np.frombuffer(gzip.decompress((M/'calib.f32.gz').read_bytes()),dtype='<f4').reshape(4,len(meta),4096)
    d=a*np.array([1-2*r['side'] for r in meta],dtype='<f4')[:,None];t=np.array([r['step'] for r in meta])
    out=[]
    for rule,g in [('exact_gradient',d),('unit',np.sign(d)),('constant_positive',np.ones_like(d)),
                    ('constant_negative',-np.ones_like(d)),('rotated',np.roll(d,1013,1)),('reversed',-d)]:
        pred=forecast(x,g,t);r=counts(x,y,pred).sum(0)
        a=y!=x;b=x!=pred
        s=(a&b).sum()
        correct=(a&b&(np.sign(pred-x)==np.sign(y-x))).sum()
        v=dict(rule=rule,observed=a.sum(),predicted=b.sum(),intersection=s,
                  F_movement=2*s/(a.sum()+b.sum()),same_sign=correct,F_signed=2*correct/(a.sum()+b.sum()),
                  exact=r[2],F_value=F(r))
        assert v['intersection']>=v['same_sign']>=v['exact']
        out.append(v)
    save(dest,'window',out)
if __name__=='__main__':main(Path(sys.argv[1]))
