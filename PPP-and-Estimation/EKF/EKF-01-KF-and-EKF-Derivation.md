# 3.1 从 KF 到 EKF，推导预测、增益和后验协方差

[PPP 与参数估计](PPP-and-Estimation) · **3.1 KF 与 EKF 推导** · [3.2 SLS 与 YorkU PPP](EKF-02-SLS-and-YorkU-PPP) · [3.3 IAE 与随机模型诊断](EKF-03-IAE-and-Diagnostics) · [3.4 粒子滤波与 EKF](EKF-04-Particle-Filter-vs-EKF)

一颗卫星的伪距比预测值大 3 m，接收机位置应该跟着移动 3 m 吗？先看这条测距本身有多准，再看位置、钟差和电离层的预测有多准。**卡尔曼增益决定同一个观测偏差在各个状态之间如何分配，剩余部分留在验后残差里。**

本篇先从线性模型推导增益，再把同一套误差推导用到非线性距离观测。四篇采用“真值减估值”定义状态误差，以“观测减预测”定义新息（innovation，原笔记也称创新或验前残差）。

| 阅读顺序 | 要解决的问题 | 可复算的例子 |
| --- | --- | --- |
| 3.1　KF 与 EKF | 为什么用互协方差和新息协方差求增益？ | 一条码观测、二维测距 |
| [3.2　EKF、SLS 与 YorkU PPP](EKF-02-SLS-and-YorkU-PPP) | 同一个历元的两种算法应该在什么条件下给出相同结果？ | 同一测距的增益解、法方程解与迭代解 |
| [3.3　IAE 与诊断](EKF-03-IAE-and-Diagnostics) | 残差变大时应调过程噪声还是观测噪声？ | 滑窗估计、MI8 旧测线复盘 |
| [3.4　粒子滤波与 EKF](EKF-04-Particle-Filter-vs-EKF) | 单一均值无法表达两个候选位置时怎么办？ | 走廊测距、七粒子手算和同先验对比 |

## 1 先看完整的 EKF 递推

设 $`x_k`$ 为真值，$`\hat x_{k-1}^+`$ 表示已处理到上个历元的状态估计。当前观测进入前记为 $`\hat x_k^-=\hat x_{k|k-1}`$，进入后记为 $`\hat x_k^+=\hat x_{k|k}`$。$`P`$ 记录相应的状态估计误差协方差。这里的上标正负号表示时序。

对加性噪声模型 $`x_k=f_k(x_{k-1},u_k)+G_kw_{k-1}`$、$`z_k=h_k(x_k)+v_k`$，一次扩展卡尔曼滤波（EKF）按下式进行。

```math
\begin{aligned}
\hat x_k^- &= f_k(\hat x_{k-1}^+,u_k),&
P_k^- &=F_kP_{k-1}^+F_k^{\mathsf T}+Q_k,\\
\nu_k &=z_k-h_k(\hat x_k^-),&
S_k &=H_kP_k^-H_k^{\mathsf T}+R_k,\\
K_k &= P_k^-H_k^{\mathsf T}S_k^{-1},&
\Delta x_k &=K_k\nu_k,\\
\hat x_k^+ &=\hat x_k^-+\Delta x_k,&
A_k &=I-K_kH_k,\\
P_k^+ &=A_kP_k^-A_k^{\mathsf T}+K_kR_kK_k^{\mathsf T}.
\end{aligned}
```

最后一行是 Joseph 形式。这里把 $`I-KH`$ 临时记为 $`A_k`$，为免与 YorkU 代码中的 `A_mat` 混淆，下文写回全式。`A_mat` 对应观测雅可比 $`H`$。

| 对象 | 维数 | 物理含义 |
| --- | --- | --- |
| $`x,\hat x,e,\Delta x`$ | $`n\times1`$ | 状态、估值、不可直接观测的估计误差、可计算的改正数 |
| $`F,P,Q`$ | $`n\times n`$ | 状态转移雅可比、估计误差协方差、离散过程噪声协方差 |
| $`z,\nu,r^{\rm post}`$ | $`m\times1`$ | 实际观测、新息、验后残差 |
| $`H`$ | $`m\times n`$ | 状态微小变化对观测预测值的影响 |
| $`R,S`$ | $`m\times m`$ | 观测噪声协方差、新息协方差 |
| $`C,K`$ | $`n\times m`$ | 状态预测误差与新息的互协方差、滤波增益 |

表中假设状态布局不变。若卫星增减，先明确旧状态到新状态的映射。$`Q`$ 与 $`R`$ 均为协方差，元素单位是相应两个变量单位的乘积。写入标准差前先检查接口是否会再平方。

## 2 从线性 KF 推导预测

### 2.1 线性随机系统和假设

令 $`f_k(x,u)=F_kx+B_ku`$、$`h_k(x)=H_kx`$。$`u_k`$ 是已知输入，$`G_k`$ 把 $`q`$ 维扰动映射到 $`n`$ 维状态。原笔记的 $`\Phi,\Gamma`$ 分别对应 $`F,G`$。

```math
\begin{aligned}
x_k&=F_kx_{k-1}+B_ku_k+G_kw_{k-1},\\
z_k&=H_kx_k+v_k,\\
\mathbb E[w_iw_j^{\mathsf T}]&=W_i\delta_{ij},&
\mathbb E[v_iv_j^{\mathsf T}]&=R_i\delta_{ij},&
\mathbb E[w_iv_j^{\mathsf T}]&=0 .
\end{aligned}
```

假设噪声零均值、各自为时间白噪声、相互不相关，并与初始误差不相关。$`\delta_{ij}`$ 在 $`i=j`$ 时为 1，其余为 0。$`W`$ 是输入扰动协方差，$`Q_k=G_kW_{k-1}G_k^{\mathsf T}\succeq0`$。若已给出离散状态域 $`Q_k`$，传播时只加一次。

线性模型下，下面的二阶矩推导给出最优线性更新。若初始状态和噪声还满足联合高斯及相应独立条件，KF 递推给出完整高斯后验的均值和协方差。EKF 只在局部线性化模型上继承这一结论。

### 2.2 为什么预测协方差有两个来源

已知输入同时出现在真值和预测值里，作差后消去。定义 $`e_k^-=x_k-\hat x_k^-`$，得到

```math
\begin{aligned}
\hat x_k^-&=F_k\hat x_{k-1}^++B_ku_k,\\
e_k^-&=F_ke_{k-1}^++G_kw_{k-1}.
\end{aligned}
```

为看清交叉项，暂记 $`e=e_{k-1}^+`$、$`w=w_{k-1}`$，省略下标。对于零均值误差，

```math
\begin{aligned}
P^-&=\mathbb E[(Fe+Gw)(Fe+Gw)^{\mathsf T}]\\
&=F\mathbb E[ee^{\mathsf T}]F^{\mathsf T}
 +G\mathbb E[ww^{\mathsf T}]G^{\mathsf T}\\
&\quad +F\mathbb E[ew^{\mathsf T}]G^{\mathsf T}
 +G\mathbb E[we^{\mathsf T}]F^{\mathsf T}\\
&=FP_{\rm prev}^+F^{\mathsf T}+Q.
\end{aligned}
```

前一项传递已有不确定度，后一项描述本次传播新增的不确定度。若把有噪声的 IMU 读数作为输入，未建模的输入误差仍要经噪声模型进入协方差。

## 3 从新息推导最优增益

### 3.1 为什么新息的方差大于等于量测噪声方差

将真值拆成“预测值＋预测误差”，得到

```math
\begin{aligned}
\nu&=z-H\hat x^-=He^-+v,\\
S&=\operatorname{Cov}(\nu)=HP^-H^{\mathsf T}+R,\\
C&=\operatorname{Cov}(e^-,\nu)=P^-H^{\mathsf T}.
\end{aligned}
```

这里用了 $`\mathbb E[e^-v^{\mathsf T}]=0`$。对第 $`i`$ 条观测，$`S_{ii}=H_iP^-H_i^{\mathsf T}+R_{ii}`$。一条伪距的新息大，可能来自当前测距噪声，也可能来自位置、钟差或电离层预测不准。直接用新息方差代替 $`R`$ 会把预测不确定度重复计算。

$`C`$ 的第 $`j`$ 行描述第 $`j`$ 个状态与各条新息的联系。位置量测即使没有速度偏导，也可能借助位置与速度的交叉协方差更新速度。

### 3.2 任意增益下的后验协方差

先不指定 $`K`$，将估计写成预测加改正。

```math
\begin{aligned}
\hat x^+&=\hat x^-+K\nu,\\
e^+&=e^- -K(He^-+v)=(I-KH)e^--Kv,\\
P^+(K)&=(I-KH)P^-(I-KH)^{\mathsf T}+KRK^{\mathsf T}\\
&=P^- -KC^{\mathsf T}-CK^{\mathsf T}+KSK^{\mathsf T}.
\end{aligned}
```

第一部分是更新后剩余的预测误差，第二部分是由量测引入的噪声。若 $`K=0`$，就完全保留预测。若盲目加大增益，量测噪声也会随之进入解。

### 3.3 对迹求导，并证明是最小值

令 $`J=\operatorname{tr}P^+(K)`$。利用迹的循环性质和 $`S=S^{\mathsf T}`$，

```math
\begin{aligned}
J&=\operatorname{tr}P^- -2\operatorname{tr}(KC^{\mathsf T})
+\operatorname{tr}(KSK^{\mathsf T}),\\
\mathrm dJ&=-2\operatorname{tr}(\mathrm dK\,C^{\mathsf T})
+\operatorname{tr}(\mathrm dK\,S K^{\mathsf T})
+\operatorname{tr}(KS\,\mathrm dK^{\mathsf T})\\
&=2\operatorname{tr}[(KS-C)^{\mathsf T}\mathrm dK].
\end{aligned}
```

由 $`\mathrm dJ=\operatorname{tr}[(\nabla_K J)^{\mathsf T}\mathrm dK]`$，令梯度为零，可得

```math
K_* S=C,\qquad
\boxed{K_*=P^-H^{\mathsf T}(HP^-H^{\mathsf T}+R)^{-1}}.
```

当 $`R\succ0`$、$`P^-\succeq0`$ 时，$`S\succ0`$。代入 $`K=K_*+D`$ 后交叉项消去，

```math
P^+(K)-P^+(K_*)=DSD^{\mathsf T}\succeq0 .
```

因此最优增益使任意状态方向上的估计误差方差最小。这个结论也避开了直接相加米、秒等不同量纲方差时的物理解释问题。代回最优增益可得

```math
P^+=P^- -K_*SK_*^{\mathsf T}=(I-K_*H)P^- .
```

简式依赖最优增益和精确算术。实现中宜解 $`SK^{\mathsf T}=C^{\mathsf T}`$，并使用 Joseph 形式。若人为缩小增益，仍可按给定增益计算 Joseph 式，不能照用最优增益简式。

## 4 EKF 如何处理非线性

### 4.1 两处泰勒展开在不同位置计算

```math
\begin{aligned}
f_k(x_{k-1},u_k)&\approx f_k(\hat x_{k-1}^+,u_k)+F_ke_{k-1}^+,\\
h_k(x_k)&\approx h_k(\hat x_k^-)+H_ke_k^-,\\
F_k&=\left.\frac{\partial f_k}{\partial x}\right|_{\hat x_{k-1}^+,u_k},\qquad
H_k=\left.\frac{\partial h_k}{\partial x}\right|_{\hat x_k^-}.
\end{aligned}
```

减去对应的非线性预测值，局部关系变为 $`e_k^-\approx F_ke_{k-1}^++G_kw_{k-1}`$ 和 $`\nu_k\approx H_ke_k^-+v_k`$。因此可以沿用第 2–3 节的协方差和增益推导。**状态与观测预测用原函数，误差传播用雅可比。** 直接以 $`H_k\hat x_k^-`$ 替代 $`h_k(\hat x_k^-)`$ 一般会丢掉常数项。

若噪声非加性，应再对噪声求导。例如 $`z=h(x,v)`$，取 $`M=\partial h/\partial v`$，局部噪声协方差为 $`MR_vM^{\mathsf T}`$。状态与量测噪声有相关性时，还要恢复前文省略的交叉项。

### 4.2 GNSS 几何距离的雅可比

令 $`\mathbf p^s`$ 是已按发射时刻和地球自转处理的卫星位置，$`\mathbf p_r`$ 是接收机位置。固定卫星位置求几何距离的一阶偏导，

```math
\rho^s=\|\mathbf p^s-\mathbf p_r\|,\quad
\mathbf e_s=\frac{\mathbf p^s-\mathbf p_r}{\rho^s},\quad
\frac{\partial\rho^s}{\partial\mathbf p_r}=-\mathbf e_s^{\mathsf T}.
```

接收机向卫星靠近，几何距离减小，所以位置偏导取负号。以米计的接收机钟差列系数为 +1，若状态以秒计则为 $`c`$。电离层、湿延迟与模糊度列在[第 3.2 篇](EKF-02-SLS-and-YorkU-PPP)组装。

### 4.3 常见实现形式

| 形式 | 预测和更新对象 | 需要额外注意 |
| --- | --- | --- |
| 直接状态 EKF | 直接传播位置、速度、钟差等，按 $`\hat x^+=\hat x^-+K\nu`$ 更新 | 适合欧氏空间中的状态，角度或约束变量需专门处理 |
| 误差状态 EKF（ESKF） | 用 IMU 传播名义状态，用小误差状态计算增益和改正 | 将误差注入名义状态后重置误差均值，并按定义用重置雅可比变换协方差 |
| 迭代 EKF（Iterated EKF） | 固定同一份先验，在更新点反复重新线性化观测 | 不能把一次观测当成多次独立观测。第 3.2 篇给出右端项 |

例如采用右乘姿态误差时，可定义 $`R_{\rm true}=R_{\rm nom}\exp([\delta\theta]_\times)`$。更新时右乘估计的小角改正，再将误差均值归零，协方差按 $`P_{\rm reset}=J_{\rm reset}P_{\rm upd}J_{\rm reset}^{\mathsf T}`$ 变换。左乘与右乘的雅可比不同，需与机械编排一致。

## 5 两个从输入算到输出的例子

### 5.1 一条等效距离观测

取 $`\hat x^-=10`$ m、$`P^-=4`$ m²、$`z=13`$ m、$`H=1`$。改变观测标准差，其他条件不变。

| 观测标准差 | 新息 | $`S`$ | $`K`$ | $`\hat x^+`$ | 验后残差 | $`P^+`$ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 m | 3 m | 5 m² | 0.8 | 12.4 m | 0.6 m | 0.8 m² |
| 2 m | 3 m | 8 m² | 0.5 | 11.5 m | 1.5 m | 2.0 m² |

第一行 Joseph 式为 $`(1-0.8)^2\times4+0.8^2\times1=0.16+0.64=0.8`$ m²。第二行只把标准差加倍，方差从 1 增至 4。新息仍是 3 m，滤波器对观测的信任程度却改变了。

### 5.2 二维非线性测距

固定信标在原点，水平状态 $`x=[p_x,p_y]^{\mathsf T}`$，观测 $`h(x)=\sqrt{p_x^2+p_y^2}`$。预测位置为 $`[3,4]^{\mathsf T}`$ m，预测协方差为 $`\operatorname{diag}(4,1)`$ m²，实测距离 6 m，$`R=1`$ m²。

```math
\begin{aligned}
h(\hat x^-)&=5,\quad H=[0.6,\ 0.8],\quad \nu=1,\\
S&=0.6^2\times4+0.8^2\times1+1=3.08,\\
K&=\frac{1}{3.08}\begin{bmatrix}2.4\\0.8\end{bmatrix},\quad
\hat x^+=\begin{bmatrix}3.779221\\4.259740\end{bmatrix},\\
P^+&\approx\begin{bmatrix}2.129870&-0.623377\\-0.623377&0.792208\end{bmatrix}.
\end{aligned}
```

尽管 $`y`$ 方向的偏导更大，$`x`$ 方向的不确定度更大，因而分到更大改正。线性验后残差 $`\nu-H\Delta x=0.324675`$ m，用新坐标重算的残差 $`6-h(\hat x^+)=0.305450`$ m。两者约差 1.92 cm，来自线性化余项。检查日志时，应先确定程序输出的是哪一个量。

## 资料与衔接

原始记录来自 OneNote「EKF」「EKF 推导」。理论可对照 Särkkä 与 Svensson 的 [Bayesian Filtering and Smoothing，第 2 版](https://users.aalto.fi/~ssarkka/pub/bfs_book_2023_online.pdf)。下一篇用同一条二维测距检验 EKF 与 SLS 是否一致。
