"""第 4.4 节数值复算。Python 3 和 NumPy，人工数据，列号在导出的表内从 1 开始。"""
from pathlib import Path
import csv
import numpy as np

def build():
    # ENU 分量，第一颗卫星 e=(0.48,0.36,0.80)，三秒内近似固定。
    az=np.radians([0,48,81,113,153,194,229,263,307,345])
    el=np.radians([0,34,65,18,29,72,38,24,58,40])
    e=np.column_stack([np.sin(az)*np.cos(el),np.cos(az)*np.cos(el),np.sin(el)])
    e[0]=[.48,.36,.8]
    H=[]; label=[]; sig=[]; oc=[]
    def add(h,tag,std,resid=0.):
        H.append(h); label.append(tag); sig.append(std); oc.append(resid)
    for k in range(3):
        off=15*k
        for mode in ('P','L'):
            for j in range(10):
                for f,alpha in enumerate([1.,(1575.42/1227.60)**2]):
                    h=np.zeros(65)
                    h[off:off+3]=-e[j]
                    h[off+3:off+5]=[1,1/e[j,2]]
                    h[off+5+j]=alpha if mode=='P' else -alpha
                    if mode=='L':
                        h[45+2*j+f]=1.
                    tag=f'{k+1}s G{j+1:02} {mode}{f+1}'
                    add(h,tag,1.0 if mode=='P' else .01,.02 if tag=='2s G01 L1' else 0.)
    for k in range(2):
        for d in range(11):
            h=np.zeros(65)
            idx=k*15+4+d
            h[idx]=-1.
            h[idx+15]=1.
            tag='Z' if not d else f'I_G{d:02}'
            add(h,f'{k+1}-{k+2}s {tag}',.01 if not d else .02)
    return np.array(H),np.array(sig),np.array(oc),label

def chain():
    H=np.vstack((np.eye(5),np.diff(np.eye(5),axis=0)))
    y=np.array([0,12,23,34,45,10,10,10,10.])
    w=np.array([1]*5+[100]*4)
    N=H.T@(w[:,None]*H)
    u=H.T@(w*y)
    p=np.linalg.solve(N,u)
    C=np.linalg.solve(N,np.eye(5))
    assert np.count_nonzero(H)==np.count_nonzero(N)==13
    assert np.count_nonzero(C)==25
    assert np.isclose(C[0,-1],.19222976494869068)
    assert np.isclose(np.linalg.solve(N,u+[1,0,0,0,0])[4]-p[4],C[4,0])
    keep=[0,1,3,4]
    S=N[np.ix_(keep,keep)]-np.outer(N[keep,2],N[2,keep])/N[2,2]
    assert np.isclose(S[1,2],-10000/201.)
    print('five epochs: N, u, positions, C[1,5], fill',N,u,p,C[0,4],S[1,2],sep='\n')
    return H,N,C

def symbolic(H,order):
    # 同一行中出现的任意两列都可能在法矩阵中相连。统计无数值抵消时的结构填充。
    M=(H!=0).astype(int)
    adjacency=(M.T@M)>0
    np.fill_diagonal(adjacency,False)
    nbr=[set(np.flatnonzero(row)) for row in adjacency]
    fill=0
    for i in order:
        left=nbr[i]
        for j in left:
            nbr[j].discard(i)
            extra=left-{j}-nbr[j]
            fill+=len(extra)
            nbr[j].update(extra)
        nbr[i].clear()
    return fill//2

def main():
    chain()
    H,sigma,l,tags=build()
    assert H.shape==(142,65) and np.count_nonzero(H)==824
    assert np.array_equal(np.flatnonzero(H[60])+1,[16,17,18,19,20,21,46])
    A=H/sigma[:,None]; y=l/sigma
    N=A.T@A; u=A.T@y
    dx,_,rank,_=np.linalg.lstsq(A,y,rcond=None)
    assert rank==65
    assert np.count_nonzero(N)==1189
    np.testing.assert_allclose(dx,np.linalg.solve(N,u),atol=1e-9,rtol=1e-7)
    rr=np.zeros_like(N); rhs=np.zeros_like(u)
    for h,obs in zip(A,y):
        i=np.flatnonzero(h)
        rr[np.ix_(i,i)]+=np.outer(h[i],h[i])
        rhs[i]+=h[i]*obs
    np.testing.assert_allclose(N,rr,atol=1e-8)
    np.testing.assert_allclose(u,rhs,atol=1e-8)
    print('PPP, H shape, nnz(H), rank, nnz(N):',H.shape,np.count_nonzero(H),rank,np.count_nonzero(N))
    for r in (40,60,61,120,121):
        i=np.flatnonzero(H[r])
        print('row',r+1,tags[r],'cols',i+1,'coeff',H[r,i])
    print('u nonzeros:',u[u!=0])
    print('E,N,U,b,Z,I_G01 by epoch in mm:',1000*dx[:45].reshape(3,15)[:,:6],sep='\n')
    print('B_G01 L1/L2 in mm:',1000*dx[45:47])
    print('cost before and after:',y@y,np.sum((y-A@dx)**2))
    print('row 61: explained and residual, mm:',1000*H[60]@dx,1000*(l-H@dx)[60])
    I=[i*15+j for i in range(3) for j in range(5,15)]
    common=[i*15+j for i in range(3) for j in range(5)]
    B=list(range(45,65))
    orders=[list(range(65)),B+list(range(45)),I+B+common]
    base=(np.count_nonzero(N)+len(N))//2
    for order in orders:
        fill=symbolic(H,order)
        F=np.linalg.cholesky(N[np.ix_(order,order)])
        sol=np.linalg.solve(F.T,np.linalg.solve(F,u[order]))
        np.testing.assert_allclose(sol,dx[order],atol=1e-9)
        print('symbolic fill, predicted lower nnz:',fill,base+fill)
    # Cholesky 不手写矩阵逆。这里的密集数组仅供小规模教学交叉核对。
    dest=Path(__file__).resolve().parent
    with open(dest/'H_nonzero.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['row_1based','observation','col_1based','coefficient','sigma_m','O_minus_C_m'])
        for i,j in zip(*np.nonzero(H)):
            w.writerow([i+1,tags[i],j+1,H[i,j],sigma[i],l[i]])
    with open(dest/'PPP_solution.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['col_1based','state','u','delta_m'])
        names=[f'{k}s {s}' for k in (1,2,3) for s in ['E','N','U','b','Z']+[f'I_G{i:02}' for i in range(1,11)]]
        names.extend(f'B_G{i:02}_L{j}' for i in range(1,11) for j in (1,2))
        for i,s in enumerate(names):
            w.writerow([i+1,s,u[i],dx[i]])

if __name__=='__main__':
    main()
