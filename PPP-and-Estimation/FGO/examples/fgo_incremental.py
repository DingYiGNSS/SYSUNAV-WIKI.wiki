"""Numerical checks for 4.11 and 4.12. Run with Python 3 and NumPy."""
import numpy as np
np.set_printoptions(precision=7,suppress=True)
def check(a,b):
    np.testing.assert_allclose(a,b,rtol=1e-10,atol=1e-10)

def chain(y,m=0.,var=None):
    n=len(y)
    A=np.vstack([np.eye(n),10*np.diff(np.eye(n),axis=0)])
    z=np.r_[y,np.full(n-1,100.)]
    if var is not None:
        A=np.vstack([A,np.eye(n)[0]/np.sqrt(var)])
        z=np.r_[z,m/np.sqrt(var)]
    N=A.T@A
    return A,z,N,A.T@z,np.linalg.lstsq(A,z,rcond=None)[0],np.linalg.solve(N,np.eye(n))

def ldl(N,u):
    D=np.diag(N).copy()
    g=u.copy()
    for j in range(1,len(D)):
        ell=N[j,j-1]/D[j-1]
        D[j]-=ell*N[j-1,j]
        g[j]-=ell*g[j-1]
    x=g/D
    for j in range(len(D)-2,-1,-1):
        x[j]-=N[j,j+1]*x[j+1]/D[j]
    return D,g,x

def elimination(N,u):
    return (N[1:,1:]-np.outer(N[1:,0],N[0,1:])/N[0,0],
            u[1:]-N[1:,0]*u[0]/N[0,0])

y=np.array([0.,12.,23.,34.])
A,z,N,u,x,C=chain(y[:3])
A4,z4,N4,u4,x4,C4=chain(y)
D,g,xf=ldl(N,u)
D4,g4,xf4=ldl(N4,u4)
check(D[:2],D4[:2]);check(g[:2],g4[:2])
check(x,xf);check(x4,xf4)
print('3 epochs: N, u, D, g, x',N,u,D,g,x,sep='\n')
print('4 epochs: N, u, D, g, x',N4,u4,D4,g4,x4,sep='\n')

# Reuse the old square-root information in a QR update.
Q,U=np.linalg.qr(A,mode='reduced')
pre=np.pad(U,((0,0),(0,1)))
Anew=np.vstack([pre,[0.,0.,-10.,10.],[0.,0.,0.,1.]])
znew=np.r_[Q.T@z,100.,34.]
check(Anew.T@Anew,N4);check(Anew.T@znew,u4)
check(np.linalg.lstsq(Anew,znew,rcond=None)[0],x4)
print('QR update matches batch')

# Shrink to [2,3,4]. Only marginalize the old position and its incident factors.
Ns,us=elimination(N4,u4)
_,_,Nw,uw,xw,Cw=chain(y[1:],10.,1.01)
check(Ns,Nw);check(us,uw);check(xw,x4[1:]);check(Cw,C4[1:,1:])
print('with boundary prior',xw,'without prior',chain(y[1:])[4])

# Compare two elimination orders for the same GNSS model.
# Generalize to five positions. Each has a code and a phase, sigma = 1 and 0.01 m.
a=np.ones(5)
H=np.vstack([np.column_stack([np.eye(5),np.zeros(5)]),
             100*np.column_stack([np.eye(5),a])])
N=H.T@H
p=[5,0,1,2,3,4]
Nfirst=elimination(N[np.ix_(p,p)],np.zeros(6))[0]
check(Nfirst,10001*np.eye(5)-2000*np.ones((5,5)))
print('eliminate B first',Nfirst,sep='\n')
for k in range(5):
    N=elimination(N,np.zeros(N.shape[0]))[0]
check(N[0,0],5*10000/10001)
print('eliminate positions first, B information',N[0,0])
for k in [1,5,10,20,60,100,600,3600]:
    n=26*k+40
    print('epochs, scalar states, dense bytes', k,n,8*n*n)

# Repeat the update with exactly two plane rotations, positive QR diagonal.
M=np.column_stack([Anew,znew])
M[:3,:]*=np.sign(np.diag(U))[:,None]
for j in (2,3):
    a,b=M[j,j],M[j+1,j]
    r=np.hypot(a,b)
    G=np.array([[a,b],[-b,a]])/r
    M[j:j+2,:]=G@M[j:j+2,:]
    print('Givens step, columns p3, p4 and RHS',M[2:,2:],sep='\n')
check(M[:4,:4].T@M[:4,:4],N4)
check(np.linalg.solve(M[:4,:4],M[:4,4]),x4)

# Restore both eliminated sets in the five-position example.
P=np.array([0.1,10.8,20.2,29.9,39.6])
L=np.array([2.31,12.32,22.33,32.32,42.31])
t=np.r_[P,100*L]
N=H.T@H
u=H.T@t
full=np.linalg.lstsq(H,t,rcond=None)[0]
S,v=elimination(N[np.ix_(p,p)],u[p])
X1=np.linalg.solve(S,v)
B1=(u[5]-N[5,:5]@X1)/N[5,5]
B2=np.mean(L-P)
X2=(P+10000*(L-B2))/10001
check(np.r_[X1,B1],full)
check(np.r_[X2,B2],full)
print('same recovered solution [positions, B]',full)

# The third observation is the difference of the first two.
T=np.array([[1.,0.],[0.,1.],[-1.,1.]])
check(T@T.T,[[1,0,-1],[0,1,1],[-1,1,2]])
assert np.linalg.matrix_rank(T@T.T)==2
print('TDCP covariance rank = 2. All checks passed.')
