"""C39. Re-read all eight worlds and check exact reconstruction of C3."""
from learning import *
from itertools import product
def main(path):
    w=weights(64);out=defaultdict(list)
    meta=j('digit-info.json');src=j('sample.json')['rows']
    assert len(meta['positions'])==2 and meta['gradient_error']<1e-4 and meta['max_margin_error']<1e-4
    assert meta['restoration']<1.e-5 and src[42]['preferred']==12 and src[42]['other']==4
    def load(t):
        # Both restoration and initial reference are on 8 evenly spaced groups.
        if t=='reference':
            rows=jl('step-digit-reference.jsonl')
            assert [r['group'] for r in rows]==list(range(64,128,8))
            return np.array([a['logits'] for a in rows]).reshape(8,2,4,5)
        z,c=get('digit-'+t);out['digit_quality'].append(c)
        return z
    out['digit_checks'].append(compare('reference',load('reference'),get('sft')[0][::8],.01))
    out['digit_checks'].append(compare('restoration',load('restore'),load('reference'),1e-5))
    cells={}
    for i,k in product('01',repeat=2):
        c=i+k
        u,v=load(c+'p'),load(c+'m')
        if c=='11':
            out['digit_checks'].append(compare('real',u,get('real')[0],.01))
            out['digit_checks'].append(compare('inverse',v,get('realinv')[0],.01))
        x,y=measures(val(u),w),measures(val(v),w)
        cells[c]={k:(x[k]-y[k])/2 for k in x}
        for field,values in cells[c].items():
            out['digit_cells'].append(dict(digit=i,remainder=k,metric=field,
                plus=x[field][0],minus=y[field][0],**meta['conditions'][c],
                **ci('effect',values,2 if c in ['01','10'] and field=='V' else 1)))
    for field in cells['00']:
        a,b,c,d=[cells[q][field] for q in ('00','10','01','11')]
        x=(b-a+d-c)/2;y=(c-a+d-b)/2
        assert np.allclose(x+y,d-a)
        for label,v in dict(digit=x,rest=y,digit_first=b-a,digit_last=d-c,rest_first=c-a,
                    rest_last=d-b,interaction=d-b-c+a,total=d-a).items():
            out['digit_parts'].append(dict(metric=field,term=label,**ci('effect',v)))
    store(path,out)
    print('Digit loss reconstruction OK')
if __name__=='__main__':main(sys.argv[1])
