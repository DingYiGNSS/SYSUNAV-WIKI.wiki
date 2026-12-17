"""用 Python 3 复算文中的 GPS L1/L2 理想响应、多普勒与 LLI 示例。"""
from math import isclose

c = 299_792_458
f1, f2 = 1_575_420_000, 1_227_600_000
l1, l2, lw = c/f1, c/f2, c/(f1-f2)


def decode_lli(field):
    """解析 RINEX 3.05 / 4.02 相位观测字段，保留空白与零的区别。"""
    if len(field) != 16 or field[14] not in " 01234567":
        raise ValueError("请提供完整的 16 字符相位观测字段")
    value = int(field[14]) if field[14] != " " else None
    bits = value or 0
    return dict(lli=value, loss=bool(bits & 1), half=bool(bits & 2), boc=bool(bits & 4))


def response(n1, n2, dp1=0.0, dp2=0.0):
    """输入相位跳量（周）与码跳量（米），输出 MW（宽巷周）和 GF（米）。"""
    dphi1, dphi2 = l1*n1, l2*n2
    d_wl = (f1*dphi1-f2*dphi2)/(f1-f2)
    d_nl = (f1*dp1+f2*dp2)/(f1+f2)
    return (d_wl-d_nl)/lw, dphi1-dphi2


if __name__ == "__main__":
    print(" n1   n2     MW (cycles)       GF (m)")
    for a, b in [(1,0), (0,1), (1,1), (2,2), (5,4), (9,7), (77,60)]:
        w, gf = response(a,b)
        assert isclose(w, a-b, abs_tol=1e-12)
        print(f"{a:3d}  {b:3d}   {w:12.6f}   {gf:10.6f}")
    assert abs(response(77,60)[1]) < 1e-12
    assert round(response(1,1)[1],6) == -0.053917
    print("P1 +1 m, MW (cycles)", response(0,0,1)[0])
    dt, d0, d1, observed = 0.2, -100, -102, 21.2
    r = observed + (d0+d1)*dt/2
    assert isclose(r,1)
    print("Doppler residual (cycles)", round(r,6))
    print("LLI example",decode_lli(" 112345678.12517"))
    for code in range(8):
        flags = decode_lli(f"{112345678.125:14.3f}{code}7")
        assert flags["loss"] == (code in (1,3,5,7))
        assert flags["half"] == (code in (2,3,6,7))
        assert flags["boc"] == (code in (4,5,6,7))
