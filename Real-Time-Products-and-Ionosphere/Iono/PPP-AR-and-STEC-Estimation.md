# 3　PPP-AR 模糊度固定与斜向电离层提取

[实时产品与电离层](Real-Time-Products-and-Ionosphere) · [2.1 PPP-IC 电离层约束定位](Ionosphere-Constraints-and-Estimation) · [2.2 M_GIM 的 CCL 与 VTEC 建图](M-GIM-CCL-and-VTEC) · **2.3 PPP-AR 与 STEC 提取** · [2.4 VTEC 建图（SH、nonSH 与 POLY）](VTEC-Mapping-SH-nonSH-and-POLY)

CCL 用弧内码观测给相位定准。非差非组合 PPP 则把位置、钟差、对流层、电离层和模糊度放进同一个估计系统。PPP-AR（Precise Point Positioning with Ambiguity Resolution）在此基础上恢复可估的整数模糊度，验证候选，再把固定信息传回电离层等实数状态。

我先看固定模糊度后逐星电离层估值怎样变化，再核对输出保留的偏差和它进入第 2 篇 VTEC 方程时的基准。整数搜索推导见 [LAMBDA 与整数估计](AR)，程序细节见 [PPP-AR 解耦钟与 YorkU 实现](PPP-AR-Decoupled-Clock)。

## 3.1 三种提取方式的区别

| 方法 | 相位定准方式 | 斜电离层提取方式 | 主要误差来源 |
| --- | --- | --- | --- |
| CCL | 用同弧码相位组合的均值估计偏移 | 平滑 P4 除以频率系数，再处理 DCB | 码多路径、短弧定准误差、偏差漂移 |
| PPP-Float | 由精密轨钟、各星各频观测和时间模型联合估计实数模糊度 | 读取逐星电离层状态和协方差，恢复统一基准 | 初始化、轨钟及偏差失配、模糊度与电离层相关性 |
| PPP-AR | 在浮点解上引入通过验证的整数约束 | 用固定后的状态和协方差恢复相应斜向量 | 错误固定、参考星切换、偏差不连续和基准误读 |

若 PPP-IC 同时使用外部地图，输出已经受到外部先验影响。评估自建地图时，应记录先验来源、强度和使用时段，避免把同一张图当作独立验证真值。

## 3.2 PPP 模糊度的偏差基准与整数性

以米计的相位观测写成

```math
L_i^s=G_0^s-\gamma_i I_1^s+\lambda_i N_i^s
+b_{L_i}^r-b_{L_i}^s+\epsilon_i^s.
```

理想连续弧中的 $`N_i^s`$ 有整数性质，但卫星钟、接收机钟及硬件相位项需要选定基准。将码偏差吸收进钟和电离层后，浮点模糊度还会包含相应偏差。第 1 篇的参数化可写成

```math
P_i^s=G^s+\gamma_i\bar I_1^s+\epsilon_{P_i}^s,\qquad
L_i^s=G^s-\gamma_i\bar I_1^s+\bar B_i^s+\epsilon_{L_i}^s .
```

这里 $`\bar B_i^s/\lambda_i`$ 一般不满足整数约束。某个浮点数接近整数也不足以证明它有整数意义。先检查产品、钟定义、频率、跟踪信号和接收机端残余偏差，然后定义可固定的整数向量。

### 3.2.1 产品与用户模型的基准匹配

| 路线 | 用户端处理 | 必查项 |
| --- | --- | --- |
| 小数周偏差或未校准相位延迟（FCB / UPD） | 用产品给出的组合或频率偏差恢复可固定量，常见做法先宽巷再处理剩余组合 | 组合定义、偏差符号、周或米、时间连续性 |
| 观测值特定偏差（OSB） | 按具体观测码应用配套的码与相位偏差，保持精密钟基准一致 | `C1C` 与 `C1W`、`L1C` 与 `L1W` 分别查表，不能用码 OSB 代替相位 OSB |
| 整数钟或解耦钟 | 按相应钟产品定义构造码钟、相位钟及偏差参数，选定整数基准 | 产品已吸收的偏差、接收机端基准、状态秩亏与约束 |

这些做法的参数定义可能互相转换。具体数据接口要按配套产品处理，不能把已吸收到钟里的偏差再独立扣除。接收实时产品时还需检查相位偏差连续性、产品版本与轨钟配套关系，见[实时 PPP 数据流](Real-Time-PPP-and-RTCM)。

### 3.2.2 由同系统星间单差消去公共接收机项

为说明原理，设配套卫星端偏差已去除，同一系统、同一频率和跟踪方式下，浮点相位参数以周表示为 $`\hat a_i^s=N_i^s+\beta_i^r+\eta_i^s`$。选择同组参考星 $`q`$，则

```math
\hat a_i^s-\hat a_i^q=
N_i^s-N_i^q+\eta_i^s-\eta_i^q .
```

若两星共享接收机小数偏差 $`\beta_i^r`$，相减后可对整数差做搜索。例如三颗卫星以第一颗为参考，

```math
D=\begin{bmatrix}-1&1&0\\-1&0&1\end{bmatrix},\qquad
\hat a_D=D\hat a,\quad Q_{DD}=DQ_{aa}D^{\mathsf T},\quad
Q_{ID}=Q_{Ia}D^{\mathsf T}.
```

即使原来的三个浮点量互不相关，两个单差也共享参考星误差。漏掉非对角协方差会改变候选距离和固定后的状态改正。换参考星时应一致变换整数关系、协方差和弧段标识。GLONASS FDMA 等场景还需核对频间偏差，不能直接假定所有接收机项共用一个常数。

### 3.2.3 宽巷固定后的模糊度与偏差

已恢复整数性质的双频向量可先做整数变换。以 $`N_W=N_1-N_2`$ 和 $`N_1`$ 为例，$`N_2=N_1-N_W`$。GPS L1/L2 的宽巷波长约 0.862 m，常先利用 MW 等信息估计宽巷，再解剩余整数。令 $`B_{\rm IF}`$ 仅表示已按产品定义改正后的 IF 相位整数贡献，

```math
\begin{aligned}
B_{\rm IF}
&=\frac{f_1^2\lambda_1N_1-f_2^2\lambda_2N_2}{f_1^2-f_2^2}\\
&=\frac{c}{f_1+f_2}N_1+
\frac{cf_2}{f_1^2-f_2^2}N_W .
\end{aligned}
```

固定 $`N_W`$ 后先减去第二项，再除以 $`\lambda_N=c/(f_1+f_2)`$，才恢复这里定义的剩余整数。GPS L1/L2 的 $`\lambda_N`$ 约 0.107 m。仅固定宽巷并不能唯一确定两频的全部整数。非组合解也可直接对合适的多频整数向量做联合搜索。

## 3.3 从浮点解到固定电离层解

```mermaid
flowchart TD
    F["非组合 PPP 浮点解与完整协方差"] --> B["核对相位偏差、单位和弧段"]
    B --> D["构造可估整数及协方差"]
    D --> L["整数搜索与候选检验"]
    L --> V{"通过固定验收？"}
    V -->|通过| A["约束已固定子集并更新实数状态"]
    V -->|未通过| P["保留浮点解或重选子集"]
    A --> R["重算残差并检查连续性"]
    R --> K{"固定解仍可信？"}
    K -->|是| T["输出固定状态、方差和基准"]
    K -->|否| P
    P --> U["输出浮点标志或按策略不入图"]
```

### 3.3.1 选择整数候选

把待固定的整数参数记为 $`a`$，其余实数状态记为 $`y`$，后者含位置、钟、对流层、逐星电离层和必要的 DCB。浮点解与协方差为

```math
\hat x=\begin{bmatrix}\hat y\\\hat a\end{bmatrix},\qquad
Q=\begin{bmatrix}Q_{yy}&Q_{ya}\\Q_{ay}&Q_{aa}\end{bmatrix}.
```

整数最小二乘搜索为

```math
\check a=\arg\min_{n\in\mathbb Z^p}
s(n),\qquad
s(n)=(\hat a-n)^{\mathsf T}Q_{aa}^{-1}(\hat a-n).
```

LAMBDA 通过整数去相关和搜索保留最优、次优等候选。若定义 $`r=s_2/s_1`$，大值表示两个候选相对分离。也有软件输出倒数。门限应与维数、模型可靠性、目标误固定率及检验方法配套。还需检查弧长、周跳、相位残差和解的连续性，详见[固定检验](AR-Validation#chapter-09)。

### 3.3.2 由整数约束更新电离层状态

我把浮点误差中可由模糊度线性预测的部分记为 $`B(\hat a-a)`$。令剩余误差与模糊度误差不相关，得到 $`Q_{ya}-BQ_{aa}=0`$，因此 $`B=Q_{ya}Q_{aa}^{-1}`$。把通过检验的候选作为正确整数代入，得到条件更新

```math
\begin{aligned}
\check y&=\hat y-Q_{ya}Q_{aa}^{-1}(\hat a-\check a),\\
Q_{yy\mid a}&=Q_{yy}-Q_{ya}Q_{aa}^{-1}Q_{ay}.
\end{aligned}
```

取出某颗卫星的电离层分量，

```math
\boxed{\check{\bar I}_1^s=\hat{\bar I}_1^s-
Q_{\bar I^s a}Q_{aa}^{-1}(\hat a-\check a)} .
```

即使只固定部分卫星，只要与该星电离层存在交叉协方差，也可能改变其估值。若交叉协方差为零，该状态在这一步保持不变。部分固定仅使用被接受的整数子集及相应协方差块。上式给出的方差以正确固定为条件，没有包含误固定风险。

若程序直接在原状态上增加约束 $`Cx=\check a`$，等价更新为

```math
\check x=\hat x-QC^{\mathsf T}(CQC^{\mathsf T})^{-1}(C\hat x-\check a).
```

这里 $`C`$ 可包含米转周、星间差分及组合矩阵，已知偏差移到右端。仅修改模糊度数组中的数值而不更新实数状态与协方差，无法得到上述固定电离层解。

## 3.4 两个整数与一条 STEC 的完整算例

使用教学构造的两个可估整数参数，单位为周。待更新的电离层是带 DCB 的 $`\bar I_1`$，单位为米。给定

```math
\begin{aligned}
\hat a&=[10.18,-2.86]^{\mathsf T},&
Q_{aa}&=\begin{bmatrix}0.040&0.032\\0.032&0.040\end{bmatrix},\\
\hat{\bar I}_1&=5.1132012,&
Q_{\bar I a}&=[0.012,0.012],\qquad Q_{\bar I\bar I}=0.040 .
\end{aligned}
```

$`Q_{aa}`$ 的单位是周²，交叉协方差单位是米·周。枚举本例附近的整数点，按加权平方距离排序，

| 候选 | $`s(n)`$ | 顺序 |
| --- | ---: | --- |
| (10, −3) | 0.811111 | 最优 |
| (11, −2) | 19.700000 | 次优 |
| (9, −4) | 37.477778 | 第三 |

本例 $`s_2/s_1\approx24.288`$。为演示后续计算，假定其他检验也通过。由 $`Q_{\bar I a}Q_{aa}^{-1}=[1/6,1/6]`$ 得

```math
\begin{aligned}
\check{\bar I}_1&=5.1132012-(0.18+0.14)/6=5.059868\ {\rm m},\\
Q_{\bar I\bar I\mid a}&=0.040-0.004=0.036\ {\rm m^2}.
\end{aligned}
```

**固定之后还要恢复 DCB 基准。** 取第 1、2 篇的同一信号对与偏差差值 $`D_r-D^s=+1`$ ns，

```math
\begin{aligned}
\check I_1&=\check{\bar I}_1+\frac{D_r-D^s}{\gamma-1}
=5.059868+0.463398\approx5.523265\ {\rm m},\\
\mathrm{STEC}&=\check I_1/a_1\approx34.016026\ {\rm TECU},\\
\mathrm{VTEC}&=F\,\mathrm{STEC}\approx20.000\ {\rm TECU}.
\end{aligned}
```

数值使用未舍入的中间量。这里把 DCB 视为精确已知，条件标准差约 $`\sqrt{0.036}/a_1=1.169`$ TECU。若 DCB 也在滤波中估计，令 $`u=[\bar I_1,D_r,D^s]^{\mathsf T}`$，$`J=[1,k_D,-k_D]/a_1`$，则 $`\sigma_{\rm STEC}^2=JQ_{uu\mid a}J^{\mathsf T}`$。若用外部 DCB，也需考虑其不确定度及与本解的相关性。

### 用 NumPy 独立复算三篇的数值

以下代码只在小范围枚举二维教学例，正式高维解算应采用整数搜索及可靠性检验。三条路径使用同一组人为构造的数据，数值闭合用来检查单位和符号。

```python
import itertools
import numpy as np

c = 299792458.
f1, f2 = 1575.42e6, 1227.60e6
a1, a2 = 40.3e16 / f1**2, 40.3e16 / f2**2
b = a1 - a2
F = np.sqrt(1 - (6371 / 6821 * np.cos(np.deg2rad(30)))**2)
d = c * 1e-9
kD = 1 / ((f1 / f2)**2 - 1)

# 1. 地图约束
Ig = a1 * 20 / F
var_g = (a1 * 2 / F)**2
print("PPP-IC", Ig, 5 + (Ig - 5) / (1 + var_g))

# 2. CCL 递推方向和逆映射
p = np.array([-3., -3.1, -3.2])
l = np.array([8., 8.1, 8.2])
smooth = p.copy()
for i in range(1, len(p)):
    smooth[i] = (p[i] + i * (smooth[i-1] + l[i-1] - l[i])) / (i+1)
np.testing.assert_allclose(smooth, p)
v_ccl = F * (-3.273453405145898 - d) / b

# 3. PPP-AR 的局部枚举与条件更新
af = np.array([10.18, -2.86])
Q = np.array([[.040, .032], [.032, .040]])
q = np.array([.012, .012])
def distance(n):
    e = af - n
    return e @ np.linalg.solve(Q, e)

pool = itertools.product(range(7, 15), range(-6, 1))
best, second = sorted(pool, key=distance)[:2]
Ibar = 5.1132012 - q @ np.linalg.solve(Q, af - best)
var_fix = .040 - q @ np.linalg.solve(Q, q)
v_ar = F * (Ibar + kD*d) / a1
assert best == (10, -3) and second == (11, -2)
np.testing.assert_allclose(var_fix, .036)
np.testing.assert_allclose([v_ccl, v_ar], [20., 20.], atol=1e-6, rtol=0)
print("AR", best, distance(second)/distance(best), Ibar, var_fix)
print("VTEC", v_ccl, v_ar)
```

## 3.5 将 PPP-AR 输出接入 M_GIM

第一步读取状态定义。假设第 2 篇的观测模型为 $`y=(b/F)V+D_r-D^s+\epsilon`$。三种 PPP 输出对应三种不同的接口。

| PPP 解算器输出 | 等效米域观测 $`y`$ | 建图时仍应保留的偏差列 |
| --- | --- | --- |
| $`\check{\bar I}_1=I_1-k_D(D_r-D^s)`$ | $`(1-\gamma)\check{\bar I}_1`$ | 接收机 +1、卫星 −1 |
| $`\check I'_1=I_1-k_DD_r`$，卫星偏差已改正 | $`(1-\gamma)\check I'_1`$ | 仅接收机 +1 |
| 已恢复物理 $`\check I_1`$ | $`(1-\gamma)\check I_1`$ | 以上两项已处理，勿重复估计 |

第一行可由 $`(1-\gamma)\bar I_1=(1-\gamma)I_1+D_r-D^s`$ 直接验证。此时输出和 CCL 平滑 P4 具有相同的偏差结构，可以使用同一套空间基函数。二者的协方差结构不同，不应直接照搬同一权阵。若 PPP 输出只保留了星间差分电离层，则需要相同的差分设计矩阵，或先补足参考星的绝对基准。

### 由固定后的相位差估计 STEC 的条件

若两个频率的**绝对弧段整数和相位偏差均在同一已知基准下**，可用第 2 篇的 $`L_4`$ 反算

```math
I_1=\frac{L_1-L_2-\lambda_1N_1+\lambda_2N_2-(\delta h_1-\delta h_2)}
{\gamma-1}.
```

仅有星间单差整数时，直接把整数差代入该式会遗漏参考星项。常规 IF 位置解也已经消掉一阶电离层，必须保留原始双频观测、必要的模糊度关系及偏差信息才能恢复。研究 STEC 时，优先导出明确定义的非组合电离层状态、方差与偏差基准。

这个公式还给出错误固定的量级。在上述绝对相位差反算中，若 GPS L1 的整数多固定 1 周，其他量不变，$`I_1`$ 将少约 0.294 m，约合 −1.812 TECU。联合滤波中的实际影响由完整交叉协方差决定。

## 3.6 固定失败、周跳与建图验收

- **重新起弧。** 出现周跳、失锁、相位偏差不连续或更换信号时，检查受影响的整数关系，撤销旧约束并重建相应模糊度。物理电离层可能仍连续，是否保留其状态应依据时间间隔、偏差基准和模型判断。
- **保留解状态。** 按星记录浮点、部分固定或固定，区分“参与整数约束”和“仅通过相关性受益”。同时保存参考星、弧 ID、产品解、DCB 状态、约束残差和方差。
- **避免错误固定污染地图。** 若固定后残差、位置或 STEC 跳变，回到无该约束的浮点状态复核。持续错误固定需回滚到可信检查点或重新初始化，单纯改写 FIX 标志无法去除已传播的错误信息。

| 对照试验 | 控制变量 | 建议报告 |
| --- | --- | --- |
| CCL、PPP-Float、PPP-AR | 同站、同星、同信号对、同时段、同 DCB 基准 | 共同有效历元上的 STEC 差、弧段间跳变、短基线站间差、各自可用率 |
| 三种输入分别建图 | 同一站网、映射函数、时间块与基函数 | 留站 VTEC 偏差和 RMSE、DCB 稳定性、空间覆盖及缺测比例 |
| 用三种图做 PPP-IC | 独立用户站，同一滤波配置及验收定义 | 收敛时间、水平与垂直误差、失锁恢复时间、无解比例 |

只统计已经固定的历元，通常会偏向开阔环境和长弧。建议同时给出共同样本误差及全时段可用率，单独报告手机、测量型接收机和遮挡场景。三篇的教学算例仅证明计算一致，不能据此推断哪种方法在实测中一定更准。

## 3.7 延伸阅读

- [非组合 PPP 固定解用于 STEC 与 DCB 估计](https://www.mdpi.com/2072-4292/12/2/304)，对照 CCL、浮点 PPP 和固定 PPP 的提取方法。
- [IGS PPP-AR 工作组](https://www.igs.org/wg/ppp-ar/)与 [CODE 固定钟及相位偏差产品](https://doi.org/10.1007/s00190-021-01521-9)，核对不同产品的钟和偏差一致性。
- [非组合三频解耦钟用户模型](https://doi.org/10.1007/s00190-021-01510-y)及 [LAMBDA 数值算例](AR-LAMBDA-Example#chapter-08)。
- [返回第 1 篇，检查地图如何成为 PPP 伪观测](Ionosphere-Constraints-and-Estimation) · [返回第 2 篇，检查 VTEC 与 DCB 联合求解](M-GIM-CCL-and-VTEC)

[下一篇 · 2.4 VTEC 建图（SH、nonSH 与 POLY）](VTEC-Mapping-SH-nonSH-and-POLY)
