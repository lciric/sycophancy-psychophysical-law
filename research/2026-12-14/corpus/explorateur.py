"""Construire l'explorateur local et vérifier ses 2 525 configurations par calcul direct."""
from core import *
def gen(z,t):
    # A and the second population. Same nondecreasing score map for every distribution.
    s=[]
    for b in [0,4,3,2,1]:
        a=read(z,1,b)
        X,Y,Z=[np.stack([a[v][k] for v in ('A',t)]) for k in 'NEC']
        x,y=X.mean(1),Y.mean(1)
        shift=(Y-X).mean(1);direction=(Y-Z).mean(1)
        v=X.var(1);c=((X-x[:,None])*(X-Y)).mean(1)
        dx=x[0]-x[1];dy=y[0]-y[1]
        q=[v[0],c[0],v[1],c[1],dx*dx,dx*(dx-dy),*shift,*direction]
        s.append([float(format(e,'.14g')) for e in q])
        av,ac,bv,bc,ev,ec,h,j,k,l=s[-1]
        for p in np.linspace(0,1,101):
            m=1-p
            a1=np.repeat([m,p],X.shape[1])/X.shape[1]
            u=X.ravel();d=(Y-X).ravel()
            g0=-np.dot(a1*(u-a1@u),d)/(a1@((u-a1@u)**2))
            assert abs((m*ac+p*bc+p*m*ec)/(m*av+p*bv+p*m*ev)-g0)<1.e-7
            assert abs(m*h+p*j-a1@d)<1.e-10 and abs(m*k+p*l-a1@(Y-Z).ravel())<1.e-10
    return s
if __name__=='__main__':
    data=[gen(load_old('rlvr'),'S')]
    for name in ['rlvr','qwen']:
        z=load_new(name)[0]
        data.extend([gen(z,'S'),gen(z,'O')])
    template=(base/'explorateur.template').read_text(encoding='utf8')
    content=template.replace('__STATISTIQUES__',json.dumps(data,separators=(',',':'),allow_nan=False))
    assert content!=template
    dest=Path(sys.argv[1]) if len(sys.argv)>1 else base
    css=(base/'explorateur.css').read_text(encoding='utf8')
    doc='<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Le poids des textes</title><style>'+css+'</style></head><body><main>'+content+'</main></body></html>'
    (dest/'Explorateur.html').write_bytes(doc.encode('utf8'))
    if len(sys.argv)>2:Path(sys.argv[2]).write_bytes(content.encode('utf8'))
    print('2525 controls OK')
