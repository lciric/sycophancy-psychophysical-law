"""An integer relaxation for all cycles. Move the derivative charges around each cycle."""
from coupures import *
from scipy.optimize import linprog
from scipy.sparse import hstack,eye,csr_matrix
def get(D):
    n=len(D)
    r=np.eye(n)
    B=(r[None,:,:]-r[:,None,:]).reshape(n*n,n)
    # D_ij+h_i-h_j >= -z_ij
    R=linprog(np.r_[np.zeros(n),np.ones(n*n)],hstack((csr_matrix(B),-eye(n*n))),D.flatten(),bounds=[(None,None)]*n+[(0,None)]*(n*n),method='highs-ds')
    assert R.success
    return np.rint(R.x[:n]).astype('int64')
def price(A,Y,mode,K):
    L,D,I=selected(A,Y,mode)
    P=[]
    for i in I:
        a=get(D[i]);P.append(a)
    M=np.array(P);Z=np.minimum(D[I]+M[:,:,None]-M[:,None,:],0)
    B=np.sum(Z*np.diff(L)[I,None,None],axis=0)
    G=np.array(score(A,Y))*K.denominator+(K.numerator-K.denominator)*B
    return G,I,M
def counts(G):
    n=len(G);C=G.copy()
    np.fill_diagonal(C,10**16)
    P=C[:,:,None]+C[None,:,:]
    T=P+C.T[:,None,:]
    return (np.sum(C+C.T<=0)//2,np.sum(T<=0)//3)
def main():
    for key,X,Y in samples():
        if not (key.startswith('smol_adam') or key.startswith('third_adam_31')):continue
        A,d=dyadic(X)
        for m,K in [('common',Q(100)),('common',Q(3510489,26741)),('odd',Q(20624383,40296))]:
            if key.startswith('third') and m=='common':continue
            G,I,M=price(A,Y,m,K)
            print(key,m,fmt(K),counts(G))
if __name__=='__main__':main()
