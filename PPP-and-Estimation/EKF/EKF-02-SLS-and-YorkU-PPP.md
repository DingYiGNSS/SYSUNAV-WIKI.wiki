# 3.2 EKF 与序贯最小二乘的联系及 YorkU PPP 矩阵

[PPP 与参数估计](PPP-and-Estimation) · [3.1 KF 与 EKF 推导](EKF-01-KF-and-EKF-Derivation) · **3.2 SLS 与 YorkU PPP** · [3.3 IAE 与随机模型诊断](EKF-03-IAE-and-Diagnostics) · [3.4 粒子滤波与 EKF](EKF-04-Particle-Filter-vs-EKF)

**把同一份预测当作先验约束，EKF 的一次量测更新可以用序贯最小二乘（Sequential Least Squares，SLS）的法方程求出。** 两条计算路径都保留历史信息。比较程序时，先固定状态定义、先验、线性化点、量测行和权阵，再比较改正数与后验协方差。

> 本文的 SLS 指带先验的逐历元加权最小二乘。变量名取自 YorkU PPP 2021 版学习记录。Jaqen 2024 版（现 SYSUNav）的状态布局另见 [SLS 矩阵组装与历元更新](SLS-Matrix-Assembly-YorkU-PPP-and-Jaqen)。历史截图用于理解算法，当前行为以源码和运行配置为准。

## 1 从两个误差项写出法方程

本历元的预测为 $`(\hat x^-,P^-)`$，观测为 $`z=h(x)+v`$。在任意点 $`x_0`$ 线性化，记

```math
x=x_0+\delta,\quad H=h'(x_0),\quad
w=z-h(x_0),\quad d=\hat x^- -x_0 .
```

观测希望 $`H\delta`$ 接近 $`w`$，预测希望 $`\delta`$ 接近 $`d`$。假设预测误差与观测噪声独立，且两份协方差正定。记 $`P_x=(P^-)^{-1}`$、$`P_\ell=R^{-1}`$。在高斯模型下，负对数后验去掉常数后为

```math
J(\delta)=\tfrac12(\delta-d)^{\mathsf T}P_x(\delta-d)
+\tfrac12(w-H\delta)^{\mathsf T}P_\ell(w-H\delta).
```

于是

```math
\begin{aligned}
\nabla_\delta J &= P_x(\delta-d)-H^{\mathsf T}P_\ell(w-H\delta),\\
N\delta &= b,\\
N&=P_x+H^{\mathsf T}P_\ell H,\qquad
b=P_xd+H^{\mathsf T}P_\ell w .
\end{aligned}
```

配方后 $`J=\tfrac12(\delta-N^{-1}b)^{\mathsf T}N(\delta-N^{-1}b)+\mathrm{const}`$。因此该线性化问题的改正为 $`N^{-1}b`$，后验协方差为 $`N^{-1}`$。程序中用分解求解，式中逆矩阵只表示运算关系。

**原截图右端为什么没有先验项？** 若取 $`x_0=\hat x^-`$，则 $`d=0`$、$`w=\nu`$。先验信息仍在左侧的 $`P_x`$ 中。这里 $`P^-`$ 越大意味着该方向的预测越不确定，相应的信息权越小。笔记中的 `PX_mat` 在预测后一般存协方差，不能凭字母 P 就把它当权阵。

## 2 验证两种解以及后验协方差相同

从增益形式开始，令 $`S=HP^-H^{\mathsf T}+R`$、$`K=P^-H^{\mathsf T}S^{-1}`$。左乘上节的法矩阵，

```math
\begin{aligned}
NK
&=H^{\mathsf T}S^{-1}
 +H^{\mathsf T}R^{-1}HP^-H^{\mathsf T}S^{-1}\\
&=H^{\mathsf T}R^{-1}(R+HP^-H^{\mathsf T})S^{-1}
=H^{\mathsf T}R^{-1}.
\end{aligned}
```

故在预测点线性化时，$`N(K\nu)=b`$。再看协方差，

```math
N(I-KH)P^- = NP^- - H^{\mathsf T}R^{-1}HP^-=I .
```

因此两条路径同时满足

```math
\boxed{\Delta x=K\nu=N^{-1}H^{\mathsf T}R^{-1}\nu},\qquad
\boxed{P^+=(I-KH)P^-=N^{-1}} .
```

这也说明即使 $`m<n`$，只要先验正定，$`N`$ 仍正定。单颗卫星可以沿可见方向修正已有估计，其他方向仍主要依赖先验及交叉协方差。单历元伪距独立确定三维位置和钟差所需的几何条件没有改变。若状态被精确固定，$`P^-`$ 可能奇异，应消去固定量或采用约束解，避免硬求逆。

## 3 同一历元为什么可能算出不同解

| 环节 | 增益形式的 EKF | 带先验的 SLS | 比较时检查 |
| --- | --- | --- | --- |
| 时间传播 | 通过 $`f,F,Q`$ 传播 | 也可用同一传播，静态时常取单位转移 | 上一历元的相关项、实际时间间隔、是否重置 |
| 本次求解 | 常解 $`m\times m`$ 的新息系统 | 常解 $`n\times n`$ 的法方程，或对白化后的增广系统做 QR | 维数、病态性与稀疏结构 |
| 线性化 | 标准 EKF 通常只在预测点展开一次 | 可只解一次，也可迭代 | 每一步是否保留原先验和 $`P_xd`$ |
| 统计模型 | 用局部高斯近似传播后验 | 用二次目标表述局部拟合 | 自适应权、抗差、门限及约束是否一致 |
| 只用本历元的 WLS | 无跨历元信息时需另处理初始条件 | 去掉 $`P_x`$ 后靠观测自身决定秩 | 不宜用纯单历元结果验证带先验更新 |

**逐行更新。** 若 $`R`$ 非对角，可先令 $`R=LL^{\mathsf T}`$，同时对白化后的 $`L^{-1}w,L^{-1}H`$ 逐行处理。固定展开点时，第 $`i`$ 行用 $`\tilde w_i-\tilde H_i\delta_{\rm current}`$，并用上一行更新后的协方差。此时批量与逐行处理在线性模型下等价。直接沿用最初的验前残差会重复分配已吸收的改正。

**迭代 EKF。** 在同一历元令 $`x_0=\hat x^-`$，取第 $`i`$ 次的 $`H_i=h'(x_i)`$，以原 $`P^-`$ 计算 $`K_i`$。把第 1 节的一般解加回 $`x_i`$，利用 $`N_i^{-1}P_x=I-K_iH_i`$ 可得

```math
x_{i+1}=\hat x^-+K_i\big[z-h(x_i)+H_i(x_i-\hat x^-)\big].
```

这是对同一个带先验目标作 Gauss–Newton 迭代。检查改正量和目标函数变化，设置最大迭代数，必要时阻尼。收敛后在最终线性化点计算一次后验协方差。若每轮把后验作为新先验再次输入同一观测，协方差会虚假收缩。过程噪声只在实际时间传播时加入。

## 4 复算二维测距

沿用第 3.1 篇。接收机预测位置为 $`(3,4)`$ m，锚点在原点，距离观测为 6 m，$`P^-=\operatorname{diag}(4,1)`$ m²，$`R=1`$ m²。预测距离 5 m，故 $`H=[0.6,0.8]`$、$`\nu=1`$ m。

```math
N=\begin{bmatrix}0.61&0.48\\0.48&1.64\end{bmatrix},\quad
b=\begin{bmatrix}0.6\\0.8\end{bmatrix},\quad
N^{-1}b=\begin{bmatrix}0.779221\\0.259740\end{bmatrix}.
```

| 方法 | 更新后的坐标 / m | 重算的距离残差 / m |
| --- | --- | ---: |
| EKF 一次更新 | (3.779221, 4.259740) | 0.305450 |
| 同点 SLS 一次求解 | (3.779221, 4.259740) | 0.305450 |
| 固定先验、反复展开距离函数 | (3.817473, 4.226252) | 0.304888 |

迭代改变了距离梯度，坐标随之变化。目标同时包含预测约束和测距残差，因此收敛时仍允许有约 0.305 m 残差。以下 NumPy 代码还核对两条路径的协方差。

```python
import numpy as np
a, P = np.array([3., 4.]), np.diag([4., 1.])
z, R = 6., 1.
I = np.eye(2)
J = np.linalg.solve(P, I)
H = a / np.linalg.norm(a)
S = H @ P @ H + R
K = P @ H / S
x = a + K * (z - np.linalg.norm(a))
M = I - np.outer(K, H)
Pj = M @ P @ M.T + R * np.outer(K, K)

def step(y):
    h = np.linalg.norm(y)
    g = y / h
    N = J + np.outer(g, g) / R
    b = J @ (a - y) + g * (z - h) / R
    return y + np.linalg.solve(N, b), N

y, N = step(a)
np.testing.assert_allclose(y, x)
np.testing.assert_allclose(np.linalg.solve(N, I), Pj)
print(x, Pj)
for i in range(30):
    old = y
    y, N = step(old)
    if np.linalg.norm(y - old) < 1e-10:
        break
print(y, z - np.linalg.norm(y))
```

## 5 从 PPP 观测方程生成一行 H

取状态子集为位置、以米计的本系统钟差、天顶湿延迟、卫星 $`s`$ 的参考频率斜电离层延迟和米制相位模糊度。令 $`\gamma_i=f_1^2/f_i^2`$，$`m_w`$ 为湿延迟映射函数。忽略本例未列的偏差列，局部设计矩阵为

```math
\begin{array}{c|ccccc}
 & \mathbf p_r & c\,dt_r & Z_w & I_1^s & B_i^s\\ \hline
P_i^s & -\mathbf e_s^{\mathsf T} & 1 & m_w & +\gamma_i & 0\\
L_i^s & -\mathbf e_s^{\mathsf T} & 1 & m_w & -\gamma_i & 1
\end{array}
```

若用周为单位估计模糊度，米制相位行的末项改为 $`\lambda_i`$。其他卫星的电离层、模糊度列为零。即使速度或加计零偏列在这一行全为零，$`P^-H^{\mathsf T}`$ 也可能通过互协方差给它们分配改正。相关方程见 [UCUD、IF 与信号偏差](PPP-UCUD-IF-and-DCB-OSB)。

## 6 YorkU PPP 的状态、观测与矩阵尺寸

YorkU 笔记列有 38 个接收机相关槽位、10 个 IMU 相关槽位与每颗卫星 5 个槽位。IMU 项包括姿态 3、加计零偏 3、陀螺零偏 3、里程计比例 1。每星项包括斜电离层及最多四频相位模糊度。原预测截图使用 50 个公共槽位，代码更新截图给出 48 个。前者的额外两项在原页未确认，以运行配置和状态 ID 表复核。

```math
n_{\mathrm{notes}}=38+10+5N,\qquad m=\mathrm{NSValid}+\mathrm{NumConstraints}.
```

N 为卫星数。截图中的 `NSValid` 在这里按实际有效观测行数理解，具体含义需对照调用点。每星双频码相位齐全时，原始观测行数为 4N，三频为 6N，四频为 8N。三频且每星另有一条 GIM 约束时，进入滤波的行数可为 7N。实际运行中缺测和剔除会减少物理观测行，跨星座或先验约束也可能增加行数。若有 12 颗双频卫星、没有额外约束且每星仍预留 5 项，采用 48 个公共槽位时有 108 个状态与 48 行观测。

| 原稿变量或切片 | 数学对象 | 尺寸 |
| --- | --- | --- |
| `Phi` | 状态传播雅可比 F | n×n，同一状态集合 |
| `PX_mat.SubMatrix(1, NPAR, 1, NPAR)` | 活动状态先验或后验 P | n×n |
| `A_mat` 的活动切片 | 量测雅可比 H | m×n |
| `W_mat.Rows(1, NSValid + NumConstraints)` | 创新 ν | m×1 |
| `VX1_mat` | 创新协方差 S | m×m |
| `VX1inv_mat` | 原实现显式计算的新息协方差逆 | m×m |
| `Kgain` | 增益 K | n×m |
| `dx` | 状态改正 | n×1 |
| `AX_mat` | 线性投影 $`H\Delta x`$ | m×1 |
| `Postfit` | 量测验后残差 | m×1 |

例如 12 颗星从双频完整观测切换为三频加逐星 GIM 约束，若仍沿用同一预留布局，$`n=108`$ 保持不变，$`m`$ 从 48 变为 84。此时 `Kgain` 从 108×48 变为 108×84。若先前观测已有同源电离层信息，还需考虑与约束的相关性。

## 7 按同一历元走查代码

1. 打印活动状态 ID、卫星弧段和观测行标签，对照矩阵切片边界，特别检查 `NSValid` 与约束的起始行。
2. 确认先验写回 `PX_mat` 之后才用当前 `A_mat` 和 R 生成 `VX1_mat`。
3. 用 Cholesky 或适当的分解求解线性系统。对于对称的 S，可解 S 乘 K 的转置等于 C 的转置。原代码显式求逆属于当时的实现。
4. 比较 `dx`、`AX_mat` 和 `Postfit`。重排观测行时同步重排 R 的两轴。重排状态时同步修改 P 的两轴和 H 的列。
5. 用同一历元保存先验方差、验后方差和拒绝标志。失锁后的新弧段按当前初始化模型赋予方差。

对原截图的 `Postfit`，按 $`\nu-H\Delta x`$ 复算。先比较这一线性残差，再用新坐标重算非线性残差。

若本历元发生验后剔除，回到保存的同一份预测，删行并重算。发生[周跳](GNSS-Cycle-Slips)时只对受影响的新弧段按模型重建状态，检查旧交叉协方差是否仍被保留。输出应能按“卫星、信号、观测类型、弧段”定位每个差异。

**资料。** OneNote「EKF」「EKF 推导」「EKF增加矩阵维度总结」。递推最小二乘的基本关系可对照 [ESA Navipedia · Kalman Filter](https://gssc.esa.int/navipedia/index.php?title=Kalman_Filter)。姿态误差的传播与注入参见 [GNSS/INS 组合](GNSS-INS-Integration)。
