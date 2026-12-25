"""Reproduce chapter 4.10. Python 3 + NumPy.
Synthetic 3-second ranging, one real gAGE/UPC G25 geometry check and sparse WLS.
No Internet, PPP products or user observations are required.
"""
from pathlib import Path
import csv
from math import hypot, sqrt
import numpy as np
out=Path(__file__).resolve().parent

def system(x,prior=0.):
    # l = observed minus computed, A = derivative of computed, whitened
    h=hypot(x,4.)
    return np.array([-0.5*(x-prior), 5*(5-h), 2*(2-x)]),np.array([.5,5*x/h,2.])
def point(x,prior=0.):
    l,A=system(x,prior)
    return l@l,A@A,A@l

def run(prior=0., trace=False):
    x=prior
    prev=point(x,prior)[0]
    rows=[]
    first_pass=None
    for i in range(1,13):
        j,n,u=point(x,prior)
        dx=u/n
        z=x+dx
        f,_,uf=point(z,prior)
        rel=(j-f)/max(1.,j)
        passed=abs(dx)<1e-4 and 0<=rel<1e-8 and abs(uf)<1e-4
        if passed and first_pass is None:
            first_pass=i
        rows.append([i,x,x/hypot(x,4),n,u,dx,z,z+2,f,rel,abs(uf),passed])
        x=z
    if trace:
        with open(out/'iterations_3s.csv','w',newline='',encoding='utf8') as fp:
            w=csv.writer(fp)
            w.writerow(['iteration','x1_before_m','H_range','N','u','dx_m','x1_m','x3_m','J_after','relative_drop','abs_half_gradient','pass'])
            w.writerows(rows)
        print('initial J:',prev,'first pass:',first_pass)
        for row in rows[:8]:
            print(' '.join(f'{v:.10g}' for v in row))
    return x+2, rows

def filters(m):
    # One current EKF update, then iterated current measurement around a fixed prior.
    def update(x):
        h=hypot(x,4.)
        H=x/h
        return m+4*H/(4*H**2+.04)*(5-h+H*(x-m))
    def finish(post,var):
        return post+2+var/(var+.25)*(2-post)
    def postvar(x):
        return 1/(.25+(x/hypot(x,4))**2/.04)
    e=finish(update(m),postvar(m))
    x=m
    for _ in range(40):
        x=update(x)
    ie=finish(x,postvar(x))
    # 1D scaled UKF alpha=1, kappa=0, beta=2
    sig=np.array([m,m+2,m-2])
    z=np.hypot(sig,4.)
    wm=np.array([0.,.5,.5])
    wc=np.array([2.,.5,.5])
    zbar=wm@z
    s=wc@((z-zbar)**2)+.04
    c=wc@((sig-m)*(z-zbar))
    uk=finish(m+c/s*(5-zbar),4-c*c/s)
    return e,ie,uk

def geometry():
    p=np.array([4789032.6277,176595.0498,4195013.2503])
    s=np.array([6364789.0249,-14298268.4928,21851197.9406])
    rho=np.linalg.norm(s-p)
    e=(s-p)/rho
    print('G25 rho, LOS, C1-rho:',rho,e,22857303.996-rho)
    for length in (10.,100.,1000.):
        dp=np.array([length,0.,0.])
        a=e@dp
        t2=np.sum((dp-a*e)**2)
        r=t2/(hypot(rho-a,sqrt(t2))+rho-a)
        print('ECEF X shift, linear, exact change, remainder (um):',length,-a,-a+r,1e6*r)
        assert abs((np.linalg.norm(s-p-dp)-rho)-(-a+r))<1e-7

def sparse():
    H=np.vstack([np.eye(5),np.diff(np.eye(5),axis=0)])
    W=np.diag([1]*5+[100]*4)
    y=np.array([0,12,23,34,45]+[10]*4)
    N=H.T@W@H
    u=H.T@W@y
    P=np.linalg.inv(N)
    print('N, u, x, covariance(1,5):',N,u,np.linalg.solve(N,u),P[0,-1],sep='\n')
    assert np.count_nonzero(H)==np.count_nonzero(N)==13
    assert np.count_nonzero(P)==25

if __name__=='__main__':
    result, rows = run(trace=True)
    assert abs(result-4.60677689333)<1e-9
    assert np.allclose(filters(0),[rows[0][7]]*3)
    for m in (0.,.5,1.):
        gn,r=run(m)
        assert abs(filters(m)[0]-r[0][7])<1e-10
        print('init, EKF, IEKF, UKF, iterated FGO:',m,*filters(m),gn)
    # Integrate the 1D posterior. Repeat on a wider grid to check truncation.
    for lim in (8.,16.):
        z=np.linspace(-lim,lim,200001)
        prob=np.exp(-.5*(z*z/4+(np.hypot(z,4)-5)**2/.04+(z-2)**2/.25))
        print('mean x3:',2+z@prob/prob.sum())
    geometry()
    sparse()
