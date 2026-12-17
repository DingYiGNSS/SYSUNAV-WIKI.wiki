"""复算文档的 GPS LNAV、地球自转、天线和潮汐示例。仅需 Python 3.8+。
星历参数取自 RINEX 3.05 附录 A7 的 G06，GPS 周 1025。
https://files.igs.org/pub/data/format/rinex305.pdf#page=70
接收历元、测站和伪距为教学设定，未使用真实 OBS 或真实天线校准。
"""
from math import sin, cos, atan2, sqrt, radians
from datetime import datetime, timedelta

C, MU, WE = 299792458.0, 3.986005e14, 7.2921151467e-5
F = -4.442807633e-10
toc, toe, t_rx = 409904., 409904., 410000.
a0, a1, a2 = -.839701388031e-3, -.165982783074e-10, 0.
crs, dn, M0 = 93.40625, .116040547840e-8, .162092304801
cuc, ecc, cus, sqA = .484101474285e-5, .626740418375e-2, .652112066746e-5, 5153.65489006
cic, O0, cis = -.242143869400e-7, .329237003460, -.596046447754e-7
i0, crc, w, Odot, idot = 1.11541663136, 326.59375, 2.06958726335, -.638312302555e-8, .307155651409e-9

def wrap(dt):
    # 调用前须利用完整周号排除已过期广播电文。
    if dt > 302400: return dt - 604800
    if dt < -302400: return dt + 604800
    return dt

def orbit(t):
    tk = wrap(t-toe)
    A = sqA**2
    M = M0 + (sqrt(MU / A**3) + dn) * tk
    E = M
    for _ in range(15):
        dE = (E-ecc*sin(E)-M)/(1-ecc*cos(E))
        E -= dE
        if abs(dE) < 1e-14: break
    else: raise ArithmeticError("Kepler 迭代未收敛")
    assert abs(E-ecc*sin(E)-M)<1e-13
    phi = atan2(sqrt(1-ecc**2)*sin(E),cos(E)-ecc)+w
    s, k = sin(2*phi), cos(2*phi)
    u = phi + cus*s + cuc*k
    r = A*(1-ecc*cos(E)) + crs*s + crc*k
    i = i0 + idot*tk + cis*s + cic*k
    O = O0 + (Odot-WE)*tk - WE*toe
    x, y = r*cos(u), r*sin(u)
    xyz = (x*cos(O)-y*cos(i)*sin(O),x*sin(O)+y*cos(i)*cos(O),y*sin(i))
    return xyz, E, M

def solve(P, receiver):
    t_sv = t_rx - P/C
    t = t_sv
    for _ in range(6):
        _, E, _ = orbit(t)
        dt = wrap(t-toc)
        poly = a0 + dt*(a1+dt*a2)
        rel = F*ecc*sqA*sin(E)
        new = t_sv - (poly+rel)
        if abs(new-t)<1e-10:
            t = new
            break
        t = new
    else: raise ArithmeticError("发射时刻未收敛")
    (x,y,z), E, M = orbit(t)
    distance=lambda u: sqrt(sum((a-b)**2 for a,b in zip(u,receiver)))
    rho0 = distance((x,y,z))
    rho = rho0
    for _ in range(4):
        theta = WE*rho/C
        rotated = (cos(theta)*x+sin(theta)*y,-sin(theta)*x+cos(theta)*y,z)
        rho = distance(rotated)
    first = WE/C*(x*receiver[1]-y*receiver[0])
    assert abs(rho-rho0-first)<0.001
    assert abs((t_rx-t) - (P/C+poly+rel)) < 1e-9
    return dict(P=P, P_over_c=P/C, satellite_tag=t_sv, poly=poly, rel=rel,
                dt_sv=poly+rel, t_tx=t, tk=t-toe, M=M, E=E,
                X=x,Y=y,Z=z,X_rot=rotated[0],Y_rot=rotated[1],Z_rot=rotated[2],
                rho0=rho0,rho=rho,tau=rho/C,sagnac=rho-rho0,
                first_order=first,closure=P-(rho-C*(poly+rel)))

def check_antenna():
    f1,f2 = 1575.42,1227.60
    alpha=f1**2/(f1**2-f2**2)
    beta=1-alpha
    # 已投影至接收机指向卫星的视线，单位 m。
    q1,q2,qr = -1.20,-1.30,.08
    qif=alpha*q1+beta*q2
    assert abs(qif+(q1-qif)-q1)<1e-12
    assert abs(alpha*(q1-qif)+beta*(q2-qif))<1e-12
    print("alpha, beta, qIF, IF_to_L1, IF_to_L2:",alpha,beta,qif,q1-qif,q2-qif)
    print("IF_to_L1 + receiver PCO + PCVs [m]:",q1-qif-qr+.002-.001)
    dU = 100+18-4+1
    print("station dU [mm], dRho [mm]:",dU,-dU*sin(radians(30)))

if __name__=="__main__":
    assert datetime(1980,1,6)+timedelta(weeks=1025,seconds=toc)==datetime(1999,9,2,17,51,44)
    assert wrap(10-604790)==20
    assert wrap(604790-10)==-20
    rx = (840713.717, -4536085.300, 4389811.440)
    P = 20632587.719
    result=solve(P,rx)
    assert abs(result["closure"])<0.001
    for name,val in result.items():print(f"{name:15s} {val:.12f}")
    check_antenna()
