"""FGO 17–22. Python 3 + NumPy. All observations are synthetic."""
import numpy as np
from pathlib import Path
from csv import writer
np.set_printoptions(precision=8, suppress=True)
out=Path(__file__).resolve().parent
def close(a,b):
    np.testing.assert_allclose(a,b,rtol=1e-10,atol=1e-10)
def solve(A,y,var):
    Aw=np.asarray(A)/np.sqrt(var)[:,None]
    z=np.asarray(y)/np.sqrt(var)
    N=Aw.T@Aw
    x=np.linalg.lstsq(Aw,z,rcond=None)[0]
    return x,np.linalg.solve(N,np.eye(len(x))),N,Aw.T@z

# 18. Two-state batch, Schur complement and filter.
A=np.array([[1,0],[-1,1],[0,1]])
x,C,N,u=solve(A,[0,10,12],[1,.01,1])
np2=N[1,1]-N[1,0]*N[0,1]/N[0,0]
up2=u[1]-N[1,0]*u[0]/N[0,0]
K=1.01/2.01
close(x[1],10+2*K)
close([x[1],C[1,1]],[up2/np2,1/np2])
close(x[0],(u[0]-N[0,1]*x[1])/N[0,0])
print('two epochs',x,C,sep='\n')

# 19. Add p3=p2+10+w. Update augmented state with y3 only.
T=np.array([[1,0],[0,1],[0,1]])
prior=T@x+[0,0,10]
Cp=T@C@T.T+np.diag([0,0,.01])
gain=Cp[:,2]/(Cp[2,2]+1)
aug=prior+gain*(23-prior[2])
Caug=Cp-np.outer(gain,Cp[2])
A3=np.array([[1,0,0],[-1,1,0],[0,1,0],[0,-1,1],[0,0,1]])
x3,C3,N3,_=solve(A3,[0,10,12,10,23],[1,.01,1,.01,1])
close(aug,x3)
close(Caug,C3)
print('three epochs',prior,Cp,gain,aug,N3,C3,sep='\n')

# 20. Each iteration solves the same linearized problem twice.
v=np.array([2.,3.])
def cost(v):
    a,b=v
    return (a-2)**2+(b-a-1)**2+(16-b*b)**2
history=[(0,*v,cost(v))]
for i in range(1,15):
    b=v[1]
    H=2*b
    obs=16+b*b
    vnew=solve([[1,0],[-1,1],[0,H]],[2,1,obs],[1,1,1])[0]
    xf=3+2*H/(2*H**2+1)*(obs-H*3)
    xs=2+.5*(xf-3)
    close(vnew,[xs,xf])
    history.append((i,*vnew,cost(vnew)))
    if np.max(abs(v-vnew))<1e-12:
        break
    v=vnew
assert history[-1][-1]<0.5
print('GN and iterated smoother',np.array(history),sep='\n')
# 21. Transverse one-satellite error. Rationalized to avoid cancellation.
distance=2e7
errors=np.array([1.,10.,30.,100.,1000.])
exact=1000*errors**2/(np.hypot(distance,errors)+distance)
second=1000*errors**2/(2*distance)
np.testing.assert_allclose(exact,second,rtol=1e-8)
print('transverse error (mm)',second)

# 22. Compare full batch, fixed-lag with exact boundary prior, KF and RTS.
def batch(y,mean,var):
    m=len(y)
    mat=np.vstack([np.eye(m)[0],np.diff(np.eye(m),axis=0),np.eye(m)])
    rhs=np.r_[mean,np.repeat(10.,m-1),y]
    return solve(mat,rhs,np.r_[var,np.repeat(.01,m-1),np.ones(m)])
z=10*np.arange(30)+np.sin(.7*np.arange(30))
mp,vp=0.,4.
pred=[]; filt=[]
for obs in z:
    pred.append((mp,vp))
    k=vp/(vp+1)
    m=mp+k*(obs-mp)
    p=vp*(1-k)
    filt.append((m,p))
    mp,vp=m+10,p+.01
full,V,_,_=batch(z,*pred[0])
rts=np.array(filt)
for j in range(len(z)-2,-1,-1):
    g=filt[j][1]/pred[j+1][1]
    rts[j,0]+=g*(rts[j+1,0]-pred[j+1][0])
    rts[j,1]+=g*g*(rts[j+1,1]-pred[j+1][1])
close(rts[:,0],full)
close(rts[:,1],np.diag(V))
for L in [1,2,5,10,15,20,30]:
    diffs=[]
    for k in range(len(z)):
        j=max(0,k-L+1)
        mu,cov,_,_=batch(z[j:k+1],*pred[j])
        diffs.append(abs(np.array([mu[-1],cov[-1,-1]])-filt[k]))
    close(diffs,0)
    print('window',L,'max |dm| and |dvar|',np.max(diffs,axis=0).tolist())
if __name__=='__main__' and '--csv' in __import__('sys').argv:
    for name,head,rows in [('gn_iterations',['iteration','x1','x2','J'],history),
                           ('range_error',['position_m','exact_mm','second_order_mm'],zip(errors,exact,second))]:
        with (out/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
            w=writer(f); w.writerow(head); w.writerows(rows)
