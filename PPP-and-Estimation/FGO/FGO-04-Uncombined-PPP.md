# 4.4 PPP 因子与设计矩阵

[上一篇 4.3](FGO-03-Factors-and-Equations) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.5](FGO-05-PPP-IMU-Example)

<a name="5-非差非组合-ppp-因子图"></a>
<a name="fgo-4-4-1"></a>

## 4.4.1 非差非组合 PPP 因子图

把前面的算例扩展到 **Uncombined PPP（非差非组合 PPP）**，先考虑单星座双频浮点解。

<a name="51-建立-ppp-观测方程"></a>
<a name="fgo-4-4-1-1"></a>

### 4.4.1.1 建立 PPP 观测方程

假设精密轨道、精密钟差、天线相位中心、相位缠绕、相对论效应等已经进行了相应的改正。

伪距观测方程为

```math
P_{k,f}^s=
\rho_k^s+
b_k+
m_k^sZ_k+
\alpha_f I_k^s+
\varepsilon_{P}
```

载波相位观测方程为

```math
L_{k,f}^s=
\rho_k^s+
b_k+
m_k^sZ_k-
\alpha_f I_k^s+
B_f^s+
\varepsilon_{L}
```

其中采用一致的偏差基准，相关硬件偏差已经改正或吸收到相应参数中。

| 参数 | 含义 |
|---|---|
| $`\mathbf{p}_k`$ | 接收机三维位置 |
| $`b_k`$ | 接收机钟差，单位为米 |
| $`Z_k`$ | 天顶湿延迟 ZWD |
| $`m_k^s`$ | 对流层湿映射函数 |
| $`I_k^s`$ | 参考频率斜电离层延迟 |
| $`\alpha_f`$ | 电离层频率转换系数 |
| $`B_f^s`$ | 以米为单位的浮点模糊度参数 |

这些方程和传统 EKF PPP 完全一致。

真正发生变化的是参数组织方式。

<a name="52-ekf-ppp-的待估参数"></a>
<a name="fgo-4-4-1-2"></a>

### 4.4.1.2 EKF PPP 的待估参数

假设有 $`n`$ 颗卫星，双频观测。

历元 $`k`$ 的待估参数为

```math
\mathbf{x}_k=
\begin{bmatrix}
\mathbf{p}_k\\
b_k\\
Z_k\\
\mathbf{I}_k\\
\mathbf{B}_k
\end{bmatrix}
```

参数数量为

```math
3+1+1+n+2n=5+3n
```

假设有 10 颗卫星，就是 35 个参数。

EKF 每个历元维护一个 35 维状态向量和一个 $`35\times35`$ 的协方差矩阵。

<a name="53-fgo-ppp-的待估参数"></a>
<a name="fgo-4-4-1-3"></a>

### 4.4.1.3 FGO PPP 的待估参数

假设使用三个历元的滑动窗口，并且这三个历元卫星连续跟踪，没有周跳。

把每个历元独立变化的参数写为

```math
\mathbf{u}_k=
\begin{bmatrix}
\mathbf{p}_k\\
b_k\\
Z_k\\
\mathbf{I}_k
\end{bmatrix}
```

由于模糊度在连续弧段中保持不变，因此可以只设置一组模糊度参数。

```math
\boxed{
\mathbf{X}=
\begin{bmatrix}
\mathbf{u}_1\\
\mathbf{u}_2\\
\mathbf{u}_3\\
\mathbf{B}
\end{bmatrix}
}
```

仍然假设有 10 颗双频卫星。

| 参数 | EKF | 三历元 FGO |
|---|---:|---:|
| 位置 | 3 | 9 |
| 钟差 | 1 | 3 |
| ZWD | 1 | 3 |
| 电离层 | 10 | 30 |
| 模糊度 | 20 | 20 |
| **总计** | **35** | **65** |

**依据物理模型区分逐历元估计的参数和跨历元共享的参数。**

<a name="54-ppp-的观测与约束因子"></a>
<a name="fgo-4-4-1-4"></a>

### 4.4.1.4 PPP 的观测与约束因子

<a name="factor-1伪距因子-pseudorange-factor"></a>
<a name="fgo-4-4-1-4-1"></a>

#### 4.4.1.4.1 Factor 1：伪距因子 Pseudorange Factor

```math
r_{P,k,f}^s=
P_{k,f}^s-
\left(
\rho_k^s+b_k+m_k^sZ_k+\alpha_fI_k^s
\right)
```

对应权重为

```math
w_{P,k,f}^s=\frac{1}{(\sigma_{P,k,f}^s)^2}
```

假设参数顺序为

```math
[\mathbf{p},b,Z,I,B]
```

那么观测函数的 Jacobian 为

```math
\mathbf{H}_P=
\begin{bmatrix}
-(\mathbf{e}^s)^T&1&m^s&\alpha_f&0
\end{bmatrix}
```

其中 $`\mathbf{e}^s`$ 为接收机指向卫星的单位向量。

<a name="factor-2载波相位因子-carrier-phase-factor"></a>
<a name="fgo-4-4-1-4-2"></a>

#### 4.4.1.4.2 Factor 2：载波相位因子 Carrier Phase Factor

```math
r_{L,k,f}^s=
L_{k,f}^s-
\left(
\rho_k^s+b_k+m_k^sZ_k-\alpha_fI_k^s+B_f^s
\right)
```

对应 Jacobian 为

```math
\mathbf{H}_L=
\begin{bmatrix}
-(\mathbf{e}^s)^T&1&m^s&-\alpha_f&1
\end{bmatrix}
```

这两个设计矩阵与 EKF 中 PPP 观测更新所用的矩阵一致。

<a name="factor-3对流层因子-troposphere-factor"></a>
<a name="fgo-4-4-1-4-3"></a>

#### 4.4.1.4.3 Factor 3：对流层因子 Troposphere Factor

在 EKF PPP 中，沿用 ZWD 的随机游走模型。

```math
Z_{k+1}=Z_k+w_Z
```

```math
w_Z\sim N(0,q_Z\Delta t)
```

在 EKF 中，它体现在时间更新的过程噪声矩阵 $`\mathbf{Q}`$ 中。

放到 FGO 中，把同一个随机游走模型写成一条伪观测方程。

```math
0=Z_{k+1}-Z_k+\varepsilon_Z
```

残差为

```math
r_Z=Z_{k+1}-Z_k
```

权重为

```math
w_Z=\frac{1}{q_Z\Delta t}
```

对应的设计矩阵为

```math
\mathbf{H}_Z=
\begin{bmatrix}
-1&1
\end{bmatrix}
```

**EKF 中的过程噪声 Q，在 FGO 中可以通过带有对应协方差的历元间约束因子体现。**

<a name="factor-4电离层因子-ionosphere-factor"></a>
<a name="fgo-4-4-1-4-4"></a>

#### 4.4.1.4.4 Factor 4：电离层因子 Ionosphere Factor

同样，如果电离层采用随机游走模型，

```math
I_{k+1}^s=I_k^s+w_I
```

那么可以建立

```math
r_I^s=I_{k+1}^s-I_k^s
```

对应的权重为

```math
w_I^s=\frac{1}{q_I^s\Delta t}
```

有外部电离层产品时，可以用自建 RIM 或 GIM 再加一项电离层先验。

```math
r_{I,prior}^s=
I_{k}^s-I_{RIM,k}^s
```

这项先验按外部产品的精度定权，使用前先统一偏差基准，并考虑相关性。

<a name="factor-5模糊度约束-ambiguity-factor"></a>
<a name="fgo-4-4-1-4-5"></a>

#### 4.4.1.4.5 Factor 5：模糊度约束 Ambiguity Factor

这里有两种常见的实现方式。

**方法一，共享模糊度参数。**

没有发生周跳时，

```math
B_1^s=B_2^s=B_3^s=B^s
```

因此直接使用同一个模糊度节点。

这种情况下不需要额外增加模糊度连续性因子。

**方法二，每个历元设置独立模糊度参数。**

然后增加约束方程

```math
r_B=B_{k+1}^s-B_k^s
```

赋予一个非常小的方差或使用严格等式约束。

对于理想的常数模糊度模型，先采用共享参数的写法，待估参数较少，也便于检查连续弧段。

---

<a name="55-三历元-ppp-的完整因子图"></a>
<a name="fgo-4-4-1-5"></a>

### 4.4.1.5 三历元 PPP 的完整因子图

画图时，把每个历元的位置、钟差等合并成一个节点，并用一组载波和伪距因子代表多颗卫星的观测。

```mermaid
flowchart TB
    P1["伪距因子 P₁"] --- X1(("位置钟差 1"))
    P2["伪距因子 P₂"] --- X2(("位置钟差 2"))
    P3["伪距因子 P₃"] --- X3(("位置钟差 3"))

    X1 --- L1["载波因子 L₁"]
    X2 --- L2["载波因子 L₂"]
    X3 --- L3["载波因子 L₃"]

    L1 --- B(("共享模糊度 B"))
    L2 --- B
    L3 --- B

    P1 --- A1(("ZWD及电离层 1"))
    P2 --- A2(("ZWD及电离层 2"))
    P3 --- A3(("ZWD及电离层 3"))

    L1 --- A1
    L2 --- A2
    L3 --- A3

    A1 --- R1["随机游走约束"] --- A2
    A2 --- R2["随机游走约束"] --- A3

    style B fill:#fce8bd,stroke:#bc811b,color:#333
```

算例未为车辆位置单独加运动模型，图中三个历元的位置通过以下参数和约束间接相连。

- 连续弧段的模糊度。
- 对流层随机游走约束。
- 电离层随机游走约束。

这些跨历元的连接让纯 PPP 也可以进行多历元联合优化。

<a name="56-ppp-fgo-的完整目标函数"></a>
<a name="fgo-4-4-1-6"></a>

### 4.4.1.6 PPP-FGO 的完整目标函数

把前面列出的因子写进同一个目标函数。

```math
\boxed{
\begin{aligned}
J_{PPP}=&
\underbrace{\|\mathbf{r}_{prior}\|_{\mathbf{R}_{prior}}^2}_{\text{先验信息}}\\
&+\underbrace{
\sum_{k,s,f}
\frac{(r_{P,k,f}^s)^2}{(\sigma_{P,k,f}^s)^2}
}_{\text{伪距观测}}\\
&+\underbrace{
\sum_{k,s,f}
\frac{(r_{L,k,f}^s)^2}{(\sigma_{L,k,f}^s)^2}
}_{\text{载波观测}}\\
&+\underbrace{
\sum_k\frac{(Z_{k+1}-Z_k)^2}{q_Z\Delta t}
}_{\text{对流层约束}}\\
&+\underbrace{
\sum_{k,s}
\frac{(I_{k+1}^s-I_k^s)^2}{q_I^s\Delta t}
}_{\text{电离层约束}}
\end{aligned}
}
```

最后对全部待估参数求解。

```math
\hat{\mathbf{X}}=\arg\min_{\mathbf{X}}J_{PPP}
```

这就是一个基本的非组合 PPP-FGO 数学模型。实际 PPP 还需要根据产品、星座和接收机特性处理 ISB、IFB、硬件偏差及参数秩亏等问题。[³](https://www.mdpi.com/1424-8220/23/21/8874) [⁴](https://arxiv.org/abs/2306.13268)

---

<a name="6-ppp-fgo-的设计矩阵"></a>
<a name="fgo-4-4-2"></a>

## 4.4.2 PPP-FGO 的设计矩阵

沿用 PPP 的设计矩阵写法，展开因子图中每条方程对应的行。

仍取三个历元，待估参数为

```math
\delta\mathbf{X}=
\begin{bmatrix}
\delta\mathbf{u}_1\\
\delta\mathbf{u}_2\\
\delta\mathbf{u}_3\\
\delta\mathbf{B}
\end{bmatrix}
```

整个设计矩阵可以写成

```math
\boxed{
\mathbf{H}_{FGO}=
\begin{bmatrix}
\mathbf{H}_{P1}&0&0&0\\
\mathbf{H}_{L1}&0&0&\mathbf{A}_1\\
0&\mathbf{H}_{P2}&0&0\\
0&\mathbf{H}_{L2}&0&\mathbf{A}_2\\
0&0&\mathbf{H}_{P3}&0\\
0&0&\mathbf{H}_{L3}&\mathbf{A}_3\\
-\mathbf{D}&\mathbf{D}&0&0\\
0&-\mathbf{D}&\mathbf{D}&0
\end{bmatrix}
}
```

暂时省略先验因子对应的行。

其中

- $`\mathbf{H}_{Pk}`$ 为历元 $`k`$ 的伪距设计矩阵。
- $`\mathbf{H}_{Lk}`$ 为历元 $`k`$ 的载波设计矩阵中除模糊度外的部分。
- $`\mathbf{A}_k`$ 为载波观测对应的模糊度系数矩阵。
- $`\mathbf{D}`$ 用于提取需要进行随机游走约束的 ZWD 和电离层参数。

按历元排好各块后，可以从零块和跨历元的非零块分析这个矩阵。

<a name="历元内观测与矩阵稀疏性"></a>
<a name="fgo-4-4-2-1"></a>

### 4.4.2.1 历元内观测与矩阵稀疏性

因为第一个历元的 GNSS 观测通常只直接涉及第一个历元的状态。

这就是 Sparse Matrix（稀疏矩阵）。

FGO 能够高效处理大量历元的重要原因之一，就是可以利用这种稀疏性进行 Cholesky 分解、QR 分解和变量消元。

<a name="跨历元共享参数与约束"></a>
<a name="fgo-4-4-2-2"></a>

### 4.4.2.2 跨历元共享参数与约束

例如右侧的模糊度矩阵

```math
\begin{bmatrix}
\mathbf{A}_1\\
\mathbf{A}_2\\
\mathbf{A}_3
\end{bmatrix}
```

以及下方的随机游走约束

```math
\begin{bmatrix}
-\mathbf{D}&\mathbf{D}&0\\
0&-\mathbf{D}&\mathbf{D}
\end{bmatrix}
```

正是这些非零元素，让不同历元之间产生联系。

如果去掉所有跨历元约束和共享参数，那么即使将 100 个历元放进 FGO，也只相当于同时做了 100 次独立 LS。

**FGO 能够利用历史信息的根本原因，是不同历元之间存在数学上的联系。**

---

[上一篇 4.3](FGO-03-Factors-and-Equations) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.5](FGO-05-PPP-IMU-Example)
