# UCUD PPP 与 IF PPP 模型推导及 DCB、OSB 改正

[返回 PPP 与参数估计](PPP-and-Estimation) · [GNSS 信号与 RINEX](GNSS-Signals-and-RINEX) · [下一章 · SLS 矩阵组装与历元更新](SLS-Matrix-Assembly-YorkU-PPP-and-Jaqen) · [GNSS 周跳](GNSS-Cycle-Slips)

同一颗 GPS 卫星的 `C1C` 伪距，为什么换一套精密钟产品，所需的偏差改正也可能改变？**卫星钟已经吸收了特定参考信号的偏差。** 要把实际观测与这个钟配套，必须知道参考信号、偏差的定义和改正方向。本文从原始码、相位方程出发，推到可以直接用于处理 `C1C` 和 `C5Q` 的公式。

| 想弄清的问题 | 对应章节 |
| --- | --- |
| 原始观测中哪些量不能独立估计？ | [1　原始观测与符号](#1-原始观测与符号) |
| IF 怎样消去一阶电离层，哪些偏差仍保留？ | [2　IF PPP 模型](#2-if-ppp-模型) |
| DCB 如何进入 UCUD 的电离层和模糊度？ | [3　DCB 分解](#3-dcb-分解) · [4　UCUD PPP 模型](#4-ucud-ppp-模型) |
| 怎样用 DSB 恢复指定钟基准下的 OSB？ | [5　从 DSB 到 OSB](#5-从-dsb-到-osb) |
| 手机的 GPS L1/L5 怎么配 L1/L2 参考钟？ | [6　GPS 实例](#6-gps-实例) |
| 如何对照 CODE、HAS、GDGPS 并复核程序？ | [7　产品与钟基准](#7-产品与钟基准) · [8　数值检验](#8-数值检验) |
| 如何将 GIM 作为带权约束？ | [9　GIM 电离层约束与观测质量检查](#9-gim-电离层约束与观测质量检查) |

## 1 原始观测与符号

### 1.1 UCUD 和 IF 分别做了什么

UCUD（Uncombined and Undifferenced，也称 UDUC）指非组合、非差处理。接收机与卫星之间不做站间差或星间差，各频码和相位分别作为观测行。IF（Ionosphere-Free）先对两个频率作线性组合，消去一阶电离层项。**组合与差分是两件事**，本文的 IF PPP 也使用非差观测。

| 对照项 | UCUD PPP | 双频 IF PPP |
| --- | --- | --- |
| 每星双频数据齐全时 | 两条码、两条相位 | 一条组合码、一条组合相位 |
| 电离层 | 逐星估计或约束，须明确是否含硬件偏差 | 组合消去一阶项，高阶项仍可能存在 |
| 模糊度 | 通常每条连续相位弧对应一个状态 | 每个相位组合对应一个组合状态 |
| 缺频时 | 可保留其余有效行，需核查参数可估性 | 缺少某一输入时，不能形成依赖它的组合 |
| 随机模型 | 可按信号分别定权 | 需要将原观测协方差传播到组合域 |

先推 IF 是为了明确精密钟的含义。**使用以 IF 码组合为基准的钟产品，并不要求用户把观测也做成 IF 组合。**

### 1.2 同一颗卫星的四条观测

设 $`r`$ 为接收机，$`s`$ 为卫星，$`i`$ 为具体信号。对同一历元同一条视线，省略部分上下标。令 $`t_r=c\,\delta t_r`$、$`t^s=c\,\delta t^s`$，钟差已换成米。其余记号如下。

| 记号 | 定义及单位 |
| --- | --- |
| $`P_i,\ \Phi_i=\lambda_i L_i`$ | 伪距和相位距离，均为米。RINEX 相位 $`L_i`$ 以周记录，$`\lambda_i=c/f_i`$ |
| $`\rho,\ T`$ | 几何距离与斜路径对流层延迟，米 |
| $`I=I_1,\ \gamma_i=f_1^2/f_i^2`$ | 参考频率的一阶斜电离层码延迟及频率系数，$`\gamma_1=1`$，$`\gamma_2=\gamma`$ |
| $`b_{r,i},b_i^s`$ | 接收机与卫星的码硬件项，米，本文在原始方程中采用接收机减卫星 |
| $`h_{r,i},h_i^s`$ | 相位硬件项，米，与码硬件项独立记号 |
| $`N_i`$ | 原始整周模糊度，周，连续弧内为常数 |
| $`\delta b_i=b_{r,i}-b_i^s,\ \delta h_i=h_{r,i}-h_i^s`$ | 收发两端硬件项的代数合并，未对不同卫星或测站作差 |

假定天线相位中心、相对论效应、地球自转、相位缠绕等已按相应模型处理。令 $`G_0=\rho+T+t_r-t^s`$，未单独列出的测量噪声及多路径记入 $`\varepsilon`$。

```math
\begin{aligned}
P_1 &= G_0+I+\delta b_1+\varepsilon_{P_1},\\ P_2 &= G_0+\gamma I+\delta b_2+\varepsilon_{P_2},\\ \Phi_1 &= G_0-I+\lambda_1 N_1+\delta h_1+\varepsilon_{\Phi_1},\\ \Phi_2 &= G_0-\gamma I+\lambda_2 N_2+\delta h_2+\varepsilon_{\Phi_2}.
\end{aligned}
```

码延迟为正，相位超前为负。对同一端，若把钟增加 $`q`$ 米，同时把该端所有码和相位硬件项各减去 $`q`$ 米，四条方程均不变。因此仅靠这些观测无法分离物理钟与全部硬件项。后续推导要先选定一个钟基准，再说明剩余偏差由哪些状态吸收。

> **符号约定**　第 1–4 节里 $`b_i^s`$ 在方程中带负号。第 5–8 节的卫星产品偏差按其对观测的有符号贡献定义。两套记号之间有一次符号转换，不能直接将文件里的卫星 DSB 填入 $`b_1^s-b_2^s`$。

## 2 IF PPP 模型

### 2.1 从两个条件求组合系数

对任意同量纲的双频观测 $`X_1,X_2`$，取 $`X_{\rm IF}=\alpha X_1+\beta X_2`$。要保留几何距离、钟差和对流层，同时消去一阶电离层，系数必须满足

```math
\alpha+\beta=1,\qquad \alpha+\gamma\beta=0.
```

取 $`f_1\gt f_2`$，定义正数 $`k=1/(\gamma-1)`$。解得

```math
\boxed{\alpha=\frac{f_1^2}{f_1^2-f_2^2}=\gamma k=1+k,\qquad
\beta=-\frac{f_2^2}{f_1^2-f_2^2}=-k.}
```

用相同系数组合码与相位，先把相位从周换成米。以下各节为突出偏差关系，暂略噪声。

```math
\begin{aligned}
P_{\rm IF}&=\alpha P_1+\beta P_2=G_0+\delta b_{\rm IF},\\ \Phi_{\rm IF}&=\alpha\Phi_1+\beta\Phi_2
=G_0+\alpha\lambda_1 N_1+\beta\lambda_2 N_2+\delta h_{\rm IF}.
\end{aligned}
```

其中 $`\delta b_{\rm IF}=\alpha\delta b_1+\beta\delta b_2`$，相位硬件项同理。这里码组合使用的两个**具体跟踪码**决定了下文的钟基准。相同频率下换用另一跟踪码，组合系数不变，但码硬件项可能改变。

### 2.2 把参考码偏差吸收到钟差里

分别定义接收机和卫星的等效钟差

```math
\bar t_r=t_r+b_{r,\rm IF},\qquad
\bar t^s=t^s+b_{\rm IF}^s,\qquad
G=\rho+T+\bar t_r-\bar t^s=G_0+\delta b_{\rm IF}.
```

将 $`G_0=G-\delta b_{\rm IF}`$ 代回，得到使用参考码钟的 IF PPP 浮点模型。

```math
\boxed{\begin{aligned}
P_{\rm IF}&=G,\\ \Phi_{\rm IF}&=G+B_{\rm IF},\\ B_{\rm IF}&=\alpha\lambda_1N_1+\beta\lambda_2N_2
+\delta h_{\rm IF}-\delta b_{\rm IF}.
\end{aligned}}
```

卫星钟产品提供 $`\bar t^s`$ 时，可将它留在计算值一侧作为 $`-\bar t^s`$，或将 $`+\bar t^s`$ 加到观测端，两者只能选一种。接收机钟 $`\bar t_r`$ 通常由用户估计。$`B_{\rm IF}`$ 以米计，包含组合后的整周项和相位、码基准差，不能直接除以某一个原始波长再取整。

### 2.3 组合噪声放大多少

若 $`X_1,X_2`$ 的标准差为 $`\sigma_1,\sigma_2`$，互协方差为 $`C_{12}`$，则

```math
\sigma_{\rm IF}^2=\alpha^2\sigma_1^2+\beta^2\sigma_2^2+2\alpha\beta C_{12}.
```

下表仅在两频等精度且互不相关时给出标准差倍率 $`\sqrt{\alpha^2+\beta^2}`$。频率单位为 MHz。

| 信号对 | $`f_1`$ | $`f_2`$ | $`\alpha`$ | $`\beta`$ | 标准差倍率 |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPS L1/L2 | 1575.420 | 1227.600 | 2.545728 | −1.545728 | 2.978 |
| GPS L1/L5、Galileo E1/E5a、BDS B1C/B2a | 1575.420 | 1176.450 | 2.260604 | −1.260604 | 2.588 |
| Galileo E1/E5b | 1575.420 | 1207.140 | 2.421977 | −1.421977 | 2.809 |
| BDS B1I/B2I | 1561.098 | 1207.140 | 2.487168 | −1.487168 | 2.898 |
| BDS B1I/B3I | 1561.098 | 1268.520 | 2.943682 | −1.943682 | 3.527 |

例如手机 L1 码噪声较大、L5 码噪声较小时，直接套用 2.588 倍会丢失频间精度差异。实际处理应分别传播码和相位协方差。

## 3 DCB 分解

### 3.1 一个 IF 基准加一个差值，恢复两个码硬件项

对任一端 $`e`$，暂时省略端点下标，固定差分方向为第一码减第二码。定义

```math
D_{12}=b_1-b_2,\qquad b_{\rm IF}=\alpha b_1+\beta b_2 .
```

由 $`b_2=b_1-D_{12}`$ 得到

```math
\begin{aligned}
b_{\rm IF}&=(\alpha+\beta)b_1-\beta D_{12}=b_1+kD_{12},\\ b_1&=b_{\rm IF}-kD_{12},\\ b_2&=b_{\rm IF}-(1+k)D_{12}=b_{\rm IF}-\gamma kD_{12}.
\end{aligned}
```

这也就是原笔记的 $`1/(1-\gamma)=-k`$ 和 $`\gamma/(1-\gamma)=-\gamma k`$。令

```math
D_r=b_{r,1}-b_{r,2},\qquad D^s=b_1^s-b_2^s,\qquad
\Delta D=D_r-D^s.
```

接收机与卫星分别作上述分解后，两个参考码统一满足

```math
\boxed{\delta b_i=\delta b_{\rm IF}-\gamma_i k\Delta D,\qquad i=1,2.}
```

这个等式只对定义该钟基准的两个码成立。第三频率或同频不同跟踪码有自己的偏差，必须再建立与参考码的联系。

### 3.2 从两频码差看 DCB 与电离层的耦合

从第 1 节的原始码观测直接相减，

```math
P_2-P_1=(\gamma-1)I-\Delta D,\qquad
\frac{P_2-P_1}{\gamma-1}=I-k\Delta D.
```

这说明用双频码差反算的电离层本身已混有收发两端 DCB。以 GPS L1/L2 为例，1 ns 等于 0.299792458 m，若 $`\Delta D`$ 增加 1 ns，右端的等效电离层将减小约 0.4634 m。研究 STEC 时，必须追踪这项偏移。

## 4 UCUD PPP 模型

### 4.1 码观测给出的等效电离层

将第 3 节的硬件项分解代回原始码方程，使用与 IF 模型相同的 $`G`$，得到

```math
\begin{aligned}
P_i&=G_0+\gamma_i I+\delta b_i\\ &=G+\gamma_i I-\gamma_i k\Delta D\\ &=G+\gamma_i\bar I,\\ \bar I&=I-k\Delta D=I+\frac{D^s-D_r}{\gamma-1}.
\end{aligned}
```

$`\bar I`$ 表示该钟基准和码偏差处理方式下的可估电离层参数。若未单独处理 DCB，估计结果与物理电离层 $`I`$ 有一个偏移。

### 4.2 相位公式里为什么有时出现两倍 DCB

原始相位中电离层取负号。由 $`\bar I=I-k\Delta D`$ 得 $`I=\bar I+k\Delta D`$。将几何公共项和电离层项分别代换，

```math
\begin{aligned}
\Phi_i
&=G_0-\gamma_i I+\lambda_i N_i+\delta h_i\\ &=(G-\delta b_{\rm IF})-\gamma_i(\bar I+k\Delta D)
  +\lambda_iN_i+\delta h_i\\ &=G-\gamma_i\bar I+\bar B_i .
\end{aligned}
```

若用 **IF 码偏差** 表示模糊度，得到形式 A。

```math
\boxed{\bar B_i=\lambda_iN_i+\delta h_i-\delta b_{\rm IF}
-\gamma_i k\Delta D.}
```

若用**本频码偏差**表示，由第 3 节知 $`\delta b_{\rm IF}=\delta b_i+\gamma_i k\Delta D`$。将它代入形式 A，得到形式 B。

```math
\boxed{\bar B_i=\lambda_iN_i+\delta h_i-\delta b_i
-2\gamma_i k\Delta D.}
```

**两种写法完全等价。** 第一份 $`-\gamma_i k\Delta D`$ 来自把真实电离层改写为等效电离层，第二份来自把 IF 码偏差换成本频码偏差。若仍保留 $`-\delta b_{\rm IF}`$ 却又使用两倍项，就多扣了一次。也可以用同频相位减码独立核对，

```math
\Phi_i-P_i=-2\gamma_i I+\lambda_iN_i+\delta h_i-\delta b_i
          =-2\gamma_i\bar I+\bar B_i.
```

### 4.3 四条可估方程及其与 IF 的关系

恢复噪声，双频 UCUD 浮点方程可写为

```math
\boxed{\begin{aligned}
P_1 &=G+\bar I+\varepsilon_{P_1},\\ P_2 &=G+\gamma\bar I+\varepsilon_{P_2},\\ \Phi_1 &=G-\bar I+\bar B_1+\varepsilon_{\Phi_1},\\ \Phi_2 &=G-\gamma\bar I+\bar B_2+\varepsilon_{\Phi_2}.
\end{aligned}}
```

把上述两条码和两条相位分别按 $`\alpha,\beta`$ 组合。由 $`\alpha+\gamma\beta=0`$，等效电离层和模糊度中与 $`\gamma_i`$ 成比例的 DCB 项都会抵消。因此

```math
\alpha\bar B_1+\beta\bar B_2
=\alpha\lambda_1N_1+\beta\lambda_2N_2+\delta h_{\rm IF}-\delta b_{\rm IF}
=B_{\rm IF}.
```

这是检查 UCUD 推导最直接的办法。用同一组原始观测、参考码和偏差约定，组合结果必须回到第 2 节的 IF 方程。实际定位中，外部电离层约束、缺测处理、定权和模糊度约束不同，两种解的轨迹未必相同。

### 4.4 仅改正卫星码偏差后还剩什么

先沿用第 1 节的卫星硬件项记号。对参考码施加加法改正 $`b_i^s-b_{\rm IF}^s=-\gamma_i kD^s`$，暂时不动相位。

```math
\begin{aligned}
P_i^c&=P_i-\gamma_i kD^s=G+\gamma_i I_r^{\ast},\\ I_r^{\ast}&=I-kD_r,\\ \Phi_i&=G-\gamma_i I_r^{\ast}+B_i^{\ast},\qquad
B_i^{\ast}=\bar B_i-\gamma_i kD^s.
\end{aligned}
```

下标 $`r`$ 强调还有接收机偏差，$`I_r^{\ast}`$ 仍随卫星视线变化。这里相位观测值没动，相位方程中的模糊度定义却随电离层基准一起改变。若另行施加相位 OSB，还要再按相位产品的定义更新相位及对应状态。

| 码端已完成的处理 | 在本文两参考码约定下，电离层状态包含什么 |
| --- | --- |
| 两端 DCB 均未剥离 | $`\bar I=I-kD_r+kD^s`$ |
| 已移除卫星相对参考钟的码偏差 | $`I_r^{\ast}=I-kD_r`$ |
| 收发两端均已对齐到各自参考钟 | $`I`$，仍受建模误差和噪声影响 |

**外部 STEC 或 VTEC 约束。** 若 STEC 以 TECU 计、频率以 Hz 计，参考频率物理延迟为 $`I_{\rm ext}=40.3\times10^{16}\,\mathrm{STEC}/f_1^2`$ 米。使用 VTEC 时先在穿刺点插值，再按采用的映射函数换算为 STEC。GPS L1 上 1 TECU 约为 0.1624 m。

如果已改正卫星偏差，仍把 $`I_r^{\ast}`$ 作为滤波状态，又希望利用物理电离层估计接收机 DCB，可增加一条约束

```math
I_{\rm ext}^s=I_r^{\ast,s}+kD_r+\varepsilon_I .
```

对应电离层列系数为 1，接收机 DCB 列系数为 $`k`$，前提是 $`D_r`$ 以米计。也可以直接估计物理 $`I`$，把接收机偏差显式放回码方程。两种参数化要与外部产品的偏差基准一致。若把 $`I_r^{\ast}`$ 无条件强约束到 $`I_{\rm ext}`$，相当于把未处理的接收机 DCB 一并压向零。

## 5 从 DSB 到 OSB

### 5.1 偏差值与加法改正数的方向

本节切换到 [Bias-SINEX 1.00，第 6.1–6.3 节](https://files.igs.org/pub/data/format/sinex_bias_100.pdf#page=14) 的观测侧记号。记 $`O_x^s`$ 为某颗卫星、某一具体信号 $`x`$ 相对配套钟的码 OSB，$`K_x^s`$ 为实际加到伪距上的改正数。以下均假定已经统一单位。

| 术语 | 定义 | 例子或用途 |
| --- | --- | --- |
| DCB，Differential Code Bias | 两个码偏差之差 | 同频 `C1C−C1W`，跨频 `C1W−C2W` |
| DSB，Differential Signal Bias | 两个有序观测偏差之差 | 当两端都是码观测时，对应 DCB。顺序交换，符号取反 |
| OSB，Observable-specific Signal Bias | 指定基准下某个观测码的偏差 | `C1C` 为码 OSB，`L1C` 为相位 OSB。两者不能互换 |
| 加法改正数 $`K_x^s`$ | 使该观测与目标钟配套的加数 | 若输入为偏差值，则 $`K_x^s=-O_x^s`$ |

从原始方程中单独取出卫星项，可以直接检查符号。

```math
-t^s-b_x^s=-\bar t^s+\underbrace{(b_{\rm IF}^s-b_x^s)}_{O_x^s}.
```

因此，对于本文选定的参考码钟，有

```math
\boxed{\begin{aligned}
O_x^s&=b_{\rm IF}^s-b_x^s,\\ D^s_{xy,\rm obs}&=O_x^s-O_y^s=b_y^s-b_x^s,\\ P_x^c&=P_x-O_x^s=P_x+K_x^s.
\end{aligned}}
```

特别是 $`D^s_{12,\rm obs}=-D^s`$。这里的负号来自原始方程采用的 $`b_{r,i}-b_i^s`$。如果一开始就用两个观测侧偏差相加的写法，符号已经包含在卫星偏差内，不能再额外反号。以下省略卫星上标，统一用 $`D_{xy}=O_x-O_y`$ 表示产品侧 DSB。

### 5.2 两条方程求参考信号的 OSB

设钟采用参考码 $`a,b`$ 的 IF 基准，且该组合下参考码 OSB 的加权和为零。此时有两条独立条件，

```math
\begin{aligned}
O_a-O_b&=D_{ab},\\ \alpha O_a+\beta O_b&=0.
\end{aligned}
```

代入 $`O_b=O_a-D_{ab}`$，得到

```math
\boxed{O_a=\beta D_{ab}=-kD_{ab},\qquad
O_b=-\alpha D_{ab}=-(1+k)D_{ab}.}
```

对任意可以通过 DSB 与 $`a`$ 连通的观测码 $`x`$，

```math
\boxed{\begin{aligned}
O_x&=D_{xa}-kD_{ab},\\ K_x&=kD_{ab}-D_{xa},\\ P_x^c&=P_x+kD_{ab}-D_{xa}.
\end{aligned}}
```

原笔记里形如 $`kD_{ab}-D_{xa}`$ 的“OSB”表达式，对应本文的**加法改正数** $`K_x`$。若代码从文件中读取的是 Bias-SINEX 的 $`O_x`$，应从观测中减去它。两条路径选一条即可。

只有 DSB 时，给所有 $`O_x`$ 同加任意常数，差值仍不变。上面的第二条条件固定了这个自由度。若产品采用其他规范化方式，且 $`\alpha O_a+\beta O_b=q`$，则 $`O_x=q+D_{xa}-kD_{ab}`$。不知道 $`q`$ 时，仅靠 DSB 无法唯一恢复该产品的 OSB。

### 5.3 同频、跨频与第三频率

DSB 的方向关系与频率无关。若文件缺少直接的 $`D_{xa}`$，可以通过中间码 $`z`$ 连接。

```math
D_{xy}=-D_{yx},\qquad D_{xa}=D_{xz}+D_{za},\qquad
D_{xy}+D_{yz}+D_{zx}=0.
```

三条边来自独立估计时，闭合差应结合不确定度判断。连边必须对应同一卫星、相同有效时段和相容的产品约定。跨频 DCB 是硬件偏差之差，不能直接用原始两频伪距之差替代，后者还含电离层等项。

第三个信号 $`x`$ 只要有可用的连接路径，就可以用同一个 $`K_x`$ 公式。**其中 $`k`$ 由钟参考对 $`a,b`$ 决定，不能看到用户在跟踪第三频率就改用新的 $`k`$。** 接收机端若存在额外的频间码偏差，仍需单独建模或校准。

接收机端的剩余项可以显式写出。令 $`u_{r,x}=b_{r,x}-b_{r,\rm IF}`$。只做卫星 OSB 改正后，任意信号的码方程为

```math
\begin{aligned}
P_x^c&=G+\gamma_x I+u_{r,x}\\ &=G+\gamma_x I_r^\ast+
       \underbrace{u_{r,x}+\gamma_x k D_r}_{d_{r,x}} .
\end{aligned}
```

当 $`x`$ 是两个参考码之一时，$`d_{r,x}=0`$。对非参考码，这个量通常需要检查。例如同频替换第一参考码时，$`d_{r,x}=b_{r,x}-b_{r,1}`$。若估计时选取用户自己的信号对重新定义接收机钟和电离层，部分项也可被新状态吸收。分析第三频率残差时，先核对采用了哪一种接收机参数化。

## 6 GPS 实例

### 6.1 手机跟踪 C1C、C5Q，精密钟参考 C1W、C2W

这里假设目标钟的 GPS 参考码为 $`a=`$ `C1W`、$`b=`$ `C2W`，参考码 IF 偏差为零。简写 $`D_{1C,1W}`$ 表示卫星 DSB（`C1C` 减 `C1W`），其他同理。定义

```math
k_{12}=\frac{f_2^2}{f_1^2-f_2^2}=1.545727780,\qquad
H=k_{12}D_{1W,2W}.
```

| 实际码 | 卫星偏差 $`O_x`$ | 加到伪距上的 $`K_x`$ |
| --- | --- | --- |
| `C1W` | $`-H`$ | $`H`$ |
| `C2W` | $`-H-D_{1W,2W}`$ | $`H+D_{1W,2W}`$ |
| `C1C` | $`D_{1C,1W}-H`$ | $`H-D_{1C,1W}`$ |
| `C5Q` | $`D_{5Q,1W}-H`$ | $`H+D_{1W,5Q}`$ |

**第一步，处理 C1C。** 同频码转换先消去 `C1C` 相对 `C1W` 的偏差，再处理 `C1W` 相对参考钟的偏差。

```math
P_{1C}^c=P_{1C}-D_{1C,1W}+k_{12}D_{1W,2W}.
```

**第二步，处理 C5Q。** 若产品只给出 `C1C−C5Q`、`C1C−C1W` 和 `C1W−C2W`，用 `C1C` 连接即可。

```math
\begin{aligned}
D_{1W,5Q}&=-D_{1C,1W}+D_{1C,5Q},\\ P_{5Q}^c&=P_{5Q}-D_{1C,1W}+D_{1C,5Q}
+k_{12}D_{1W,2W}.
\end{aligned}
```

这条路径直接使用 RINEX 的 `C5Q`。无需构造原笔记里作为中间项的 `C5W`。实际观测若为 `C5X`，应寻找 `C5X` 对应的 OSB 或 DSB 路径。

**第三步，决定是否组合。** UCUD 将改正后的 $`P_{1C}^c,P_{5Q}^c`$ 分别入阵。若做 L1/L5 IF，则使用观测频率对的系数

```math
P_{{\rm IF},15}^c=\alpha_{15}P_{1C}^c+\beta_{15}P_{5Q}^c,\qquad
(\alpha_{15},\beta_{15})\approx(2.260604,-1.260604).
```

这里有两个容易混淆的频率对。将卫星偏差对齐到钟产品时用 L1/L2，消去用户观测中的一阶电离层时用 L1/L5。相位另按对应信号的相位偏差及弧段处理，不把上面的码改正数加到相位上。

### 6.2 一组可复算的数值

下列数值为教学构造，单位是 ns，不代表任何实际卫星。假设

```math
D_{1W,2W}=+2.00,\qquad D_{1C,1W}=+0.60,\qquad
D_{1C,5Q}=+1.40.
```

则 $`H=3.09145556`$ ns，$`D_{1W,5Q}=0.80`$ ns。用 $`1\ \mathrm{ns}=0.299792458\ \mathrm m`$ 换算，得到

| 信号 | OSB 偏差值（ns） | 观测加法改正数（ns） | 观测加法改正数（m） |
| --- | ---: | ---: | ---: |
| `C1W` | −3.091456 | +3.091456 | +0.926795 |
| `C2W` | −5.091456 | +5.091456 | +1.526380 |
| `C1C` | −2.491456 | +2.491456 | +0.746920 |
| `C5Q` | −3.891456 | +3.891456 | +1.166629 |

假设原始 `C1C` 伪距为 22 000 000.000 m，改正结果为 **22 000 000.746920 m**。读 OSB 文件时，减去负偏差 −0.746920 m。由 DSB 推导时，加上正改正数 +0.746920 m。两条路径结果应相同，不能两次都施加。

### 6.3 反向检查

- 方向检查。$`O_{1W}-O_{2W}=+2.00`$ ns，$`O_{1C}-O_{5Q}=+1.40`$ ns。
- 基准检查。$`\alpha_{12}O_{1W}+\beta_{12}O_{2W}=0`$，允许表格舍入误差。不能要求任意 L1/L5 组合的 OSB 也满足零和。
- 数据依赖检查。若只缺 `C1C−C5Q` 且找不到其他连接路径，仍可算 `C1C`。此时 `C5Q` 的相对偏差未知，缺失值不能当作零。

## 7 产品与钟基准

### 7.1 为什么同一个 C1C 的 OSB 随钟改变

若同一颗卫星从基准 A 改用基准 B，且唯一变化是卫星钟的共同偏移 $`q^s=\bar t_B^s-\bar t_A^s`$，保持观测计算值不变要求

```math
-\bar t_A^s+O_{x,A}^s=-\bar t_B^s+O_{x,B}^s
\quad\Longrightarrow\quad O_{x,B}^s=O_{x,A}^s+q^s.
```

对同一时刻、同一颗卫星，两个信号的共同平移在差分中抵消。因此**纯钟基准平移不会改变 DSB**。不同分析中心的实际 DSB 还受估计方法、数据、信号定义和有效时段影响，不能假设数值完全相等。若一道钟改正连同配套偏差一起转换，必须让 $`-\bar t^s+O_x^s`$ 保持一致。

### 7.2 把原笔记的三种 GPS 参考对代入通式

下表全部写成**加到 C1C 伪距上的量**。仅演示参考对改变带来的代数差异，假设各对均采用 IF 零和约束。实际产品若直接提供配套的单信号改正，优先遵守其接口规范。

| 场景 | 假设的 GPS 参考码 | $`K_{1C}`$ | 使用边界 |
| --- | --- | --- | --- |
| 原笔记中的 CODE 精密钟示例 | `C1W / C2W` | $`k_{12}D_{1W,2W}-D_{1C,1W}`$ | 以对应批次卫星钟和偏差文件声明为准 |
| HAS 早期试验文献的记法 | `C1C / C2P` | $`k_{12}D_{1C,2P}`$ | 此处仅演示 `C1C` 已是参考码的情形。实际 HAS 直接按消息中的 CB 处理 |
| 原笔记中的 GDGPS 假设 | `C1P / C2P` | $`k_{12}D_{1P,2P}-D_{1C,1P}`$ | 仅适用于确认这对参考码的流。若基准为 `C1W / C2W`，按第一行代入 |

**产品来源与偏差类型要分开。** MGEX 为多星座 GNSS 实验，CODE、CNES 等为产品提供方。读取文件时看 `BIAS/DESCRIPTION`、`SATELLITE_CLOCK_REFERENCE_OBSERVABLES` 和 `BIAS/SOLUTION` 中的实际记录。原笔记列出的 GPS `C1W/C2W`、GLONASS `C1P/C2P`、Galileo `C1C/C5Q`、北斗 `C2I/C7I` 可用作识读示例。不能据此把所有 Galileo、北斗产品固定成同一参考对，也不能仅凭星座认定不存在同频 DCB。

### 7.3 Bias-SINEX 与 Galileo HAS 的符号对照

| 输入 | 本文变量 | 作用在观测端的操作 |
| --- | --- | --- |
| Bias-SINEX 码 OSB | $`O_x`$ | 单位换算后，$`P_x^c=P_x-O_x`$ |
| Bias-SINEX 码 DSB | $`D_{xy}=O_x-O_y`$ | 先按已知基准恢复 $`O_x`$，或直接计算 $`K_x`$。不要把跨频 DSB 直接当作某一频率的 OSB |
| HAS SIS ICD v1.0 的码偏差字段 CB | 已解码、按信号匹配的加法改正数 | 依第 7.4 节式（25）使用 $`P_x^c=P_x+\mathrm{CB}_x`$，不再叠加对应广播 TGD/BGD |
| Bias-SINEX 相位 OSB | $`O_{\Phi,x}`$ | 按配套钟与相位产品约定换至米后，$`\Phi_x^c=\Phi_x-O_{\Phi,x}`$ |

HAS 的 `L2 P` 信号标识和 RINEX 的 `C2P`、`C2W` 要分层处理。RINEX 4.02 将 `C2P` 用于关闭反欺骗时的 P 码跟踪，将 `C2W` 用于开启反欺骗时的 Z 跟踪或同类技术。两者不是同一个观测码。针对某一接收机或程序采用的映射，应记录产品接口、解码器和实际观测依据，不能全局替换字符串。

若 HAS 在解码阶段已被转换成内部“偏差值”，进入统一改正模块时应按转换后的定义处理。检查从消息字段到最终观测的全路径，确保只改一次。

```mermaid
flowchart TD
    A["选定卫星钟、观测码和历元"] --> B{"偏差输入类型"}
    B -->|配套码 OSB| C["核对信号、单位和有效时段"]
    B -->|码 DSB| D{"参考基准已知且差分路径连通？"}
    D -->|是| E["按有序差值恢复 OSB"]
    D -->|否| F["标记缺失，不作零偏差假设"]
    E --> C
    C --> G["观测减去偏差值"]
    B -->|原始 HAS CB| H["核对信号掩码并加上改正数"]
    G --> I["检查接收机偏差与观测组合"]
    H --> I
```

### 7.4 码 OSB 与相位 OSB 的边界

- **单位**　读取记录的单位字段。若为 ns，乘 $`c\times10^{-9}`$ 得米。若相位以周给出，乘该信号波长。GLONASS FDMA 信号应使用对应频率通道的波长。
- **相位基准**　码 DSB 无法唯一推出相位 OSB。浮点解可由模糊度吸收弧内稳定的相位常量。进行 PPP-AR 时需使用相容的钟、码偏差、相位偏差及整数基准，并检查偏差不连续。
- **时段与标识**　至少按星座、卫星身份、完整观测码与有效时段匹配。PRN 与 SVN 的对应关系可能随时间改变。相位 OSB 更新或产品切换时，先检查基准是否连续，再决定能否沿用原弧。

## 8 数值检验

下列代码只使用 Python 标准库。前半部分用构造的码、相位和硬件项验证第 2–4 节，后半部分独立复算第 6 节的 GPS 偏差表。这里选用较小的公共距离，便于看清米级偏差。

```python
from math import isclose

def check(x, y):
    assert isclose(x, y, rel_tol=0.0, abs_tol=1e-9), (x, y)

f1, f2 = 1575.42e6, 1227.60e6
g = (f1 / f2)**2
k = 1 / (g - 1)
a, b = 1 + k, -k

def IF(pair):
    return a * pair[0] + b * pair[1]

# 构造米域观测。br、bs 是端点硬件项，尚未变为产品侧 OSB。
G0, ion = 100.0, 5.0
br, bs = (1.2, -0.4), (0.3, -0.1)
dh = (0.07, -0.02)
lamN = (12 * 299792458 / f1, 9 * 299792458 / f2)
Dr, Ds = br[0] - br[1], bs[0] - bs[1]
dD = Dr - Ds
db = [r - s for r, s in zip(br, bs)]
G = G0 + IF(db)
Ibar = ion - k * dD
P, L, B = [], [], []
for i, gi in enumerate((1.0, g)):
    P.append(G0 + gi * ion + db[i])
    L.append(G0 - gi * ion + lamN[i] + dh[i])
    Bi = lamN[i] + dh[i] - IF(db) - gi * k * dD
    B.append(Bi)
    check(Bi, lamN[i] + dh[i] - db[i] - 2 * gi * k * dD)
    check(P[i], G + gi * Ibar)
    check(L[i], G - gi * Ibar + Bi)
    check(P[i] - gi * k * Ds, G + gi * (ion - k * Dr))
    check(L[i], G - gi * (ion - k * Dr) + Bi - gi * k * Ds)
check(IF(P), G)
check(IF(L), G + IF(B))
check(IF(B), IF(lamN) + IF(dh) - IF(db))

# 新算例。这里的 DSB 已按观测侧“前减后”定义，单位 ns。
D12, Dcw, Dc5 = 2.0, 0.6, 1.4
O = {"C1W": -k * D12, "C2W": -a * D12}
O["C1C"] = O["C1W"] + Dcw
O["C5Q"] = O["C1C"] - Dc5
check(O["C1W"] - O["C2W"], D12)
check(IF([O["C1W"], O["C2W"]]), 0.0)
check(-O["C1C"], k * D12 - Dcw)
check(-O["C5Q"], k * D12 - Dcw + Dc5)
for signal, osb_ns in O.items():
    print(f"{signal}  OSB={osb_ns:+.6f} ns  K={-osb_ns*0.299792458:+.6f} m")
```

## 9 GIM 电离层约束与观测质量检查

IF 组合已经消去一阶电离层项。UCUD 模型若保留逐星斜电离层状态，可用 GIM 提供带权伪观测。令 $`I_{\mathrm{GIM}}`$ 为 GIM 给出的斜路径延迟，$`I_s`$ 为该星电离层状态，$`\sigma_{\mathrm{GIM}}`$ 为对应标准差。使用约束前，要把 GIM 转换到状态采用的参考频率和偏差基准。

```math
I_s-I_{\mathrm{GIM}}=\varepsilon_{\mathrm{GIM}},\qquad
w_{\mathrm{GIM}}=\frac{1}{\sigma_{\mathrm{GIM}}^2}.
```

这条伪观测为电离层状态增加一行约束。若同一份 GIM 已用于修正观测或建立先验，应检查是否重复计权。要检查设计矩阵中的电离层列、约束残差、权值单位和卫星映射是否一致。权值过强会把 GIM 误差传到接收机钟差、位置及模糊度。原程序记录提到 formMisclosureMatrix 和 formDesignMatrixP1L1P2L2Measurements，应按运行版本确认残差、设计矩阵和 GIM2 选项是否走相同分支。

验收 UCUD、IF 与 GIM 约束时，用相同的码信号、产品、截止高度角、时段及参考解。记录每类观测行数、有效卫星、先验方差、GIM 权重、验前和验后残差、剔除与复位历元。对照结果时分开报告无约束 UCUD、GIM 约束 UCUD 和 IF 解，以辨认组合噪声与外部电离层先验的影响。

## 参考资料与适用范围

1. Xiang 与 Gao，[Improving DCB Estimation Using Uncombined PPP](https://doi.org/10.1002/navi.207)。对应第 3–4 节的 DCB 与斜电离层耦合问题。
2. [Ionospheric STEC and VTEC Constraints for Fast PPP](https://doi.org/10.1007/978-981-10-4591-2_21)。用于对照外部电离层约束的参数化。
3. ESA Navipedia，[Combining pairs of signals and clock definition](https://gssc.esa.int/navipedia/index.php?title=Combining_pairs_of_signals_and_clock_definition)。说明不同信号组合与钟定义的关系。
4. IGS，[Bias-SINEX 1.00](https://files.igs.org/pub/data/format/sinex_bias_100.pdf) 第 6 章及附录示例，[RINEX 4.02](https://files.igs.org/pub/data/format/rinex_4.02.pdf#page=30) 的 GPS 观测码表。用于核对偏差符号、文件字段与跟踪属性。
5. European GNSS Service Centre，[Galileo HAS SIS ICD v1.0](https://www.gsc-europa.eu/sites/default/files/sites/all/files/Galileo_HAS_SIS_ICD_v1.0.pdf) 表 19、第 7.4 节式（25）及[在用文件目录](https://www.gsc-europa.eu/electronic-library/programme-reference-documents/galileo-in-force/has)。用于核对 HAS 消息和加法方向。
6. [Assessment of Galileo High Accuracy Service (HAS) test signals and preliminary positioning performance](https://pmc.ncbi.nlm.nih.gov/articles/PMC9931823/)。第 7 节的 HAS 与 CODE 参考对以该试验背景为例。
7. JPL，[GDGPS Orbit and Clock Corrections](https://gdgps.jpl.nasa.gov/products/orbit-clock-corrections.html)。该公开页面未给出足以确定本文所涉各条流具体 RINEX 参考码的信息，第 7 节 GDGPS 行保留为原学习笔记的条件算例。

本文根据原始学习截图统一符号并重新推导。算例用于核对公式与实现方向，未使用实际卫星的偏差文件。
