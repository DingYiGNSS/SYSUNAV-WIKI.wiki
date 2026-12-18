import numpy as np

def solve(H, y, sigma):
    H, y, sigma = (np.asarray(a, dtype=float) for a in (H, y, sigma))
    A = H / sigma[:, None]
    z = y / sigma
    x, _, rank, _ = np.linalg.lstsq(A, z, rcond=None)
    assert rank == H.shape[1], "存在不可独立估计的参数"
    return x

def check(name, actual, expected):
    np.testing.assert_allclose(actual, expected, atol=1e-8, rtol=0)
    print(name, np.round(actual, 6))

# 第二章。连续相位与新开弧段使用相同的观测值。
y = [0, 100, 12, 110]
sigma = [1, 0.01, 1, 0.01]
H = [[1,0,0], [1,0,1], [0,1,0], [0,1,1]]
full = solve(H, y, sigma)
check("共享 B", full, [10000/10001, 12-10000/10001, 99])

H_split = [[1,0,0,0], [1,0,1,0], [0,1,0,0], [0,1,0,1]]
check("独立 B", solve(H_split, y, sigma), [0, 12, 100, 98])

# 第五章。在弧段断开的模型里，加一行独立位移约束。
H_motion = H_split + [[-1,1,0,0]]
motion = solve(H_motion, y + [10], sigma + [0.1])
check("加入位移", motion[:2], [200/201, 2212/201])

# 同一数据的滤波和一次 RTS 回代。
pred, Ppred = 10.0, 1.0 + 0.1**2
filtered = pred + Ppred/(Ppred + 1) * (12 - pred)
smoothed = 0 + (1/Ppred) * (filtered - pred)
check("RTS 与 KF", [smoothed, filtered], motion[:2])

# 第七章。第一秒只剩一条关于 B 的先验，列为 x2 和 B。
reduced = solve([[0,1], [1,0], [1,1]],
                [100, 12, 110], [np.sqrt(1.0001), 1, 0.01])
check("边缘化后", reduced, full[1:])

# 从第一秒原始方程直接求舒尔补，再核对先验权重和均值。
A = np.array([[1.,0.], [1.,1.]]) / np.array([[1.], [0.01]])
z = np.array([0., 100./0.01])
N, u = A.T @ A, A.T @ z
Np = N[1,1] - N[1,0] / N[0,0] * N[0,1]
up = u[1] - N[1,0] / N[0,0] * u[0]
check("先验均值和方差", [up/Np, 1/Np], [100, 1.0001])
