# 4.1 从 LS、SLS 和 EKF 到 FGO

[第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.2](FGO-02-Two-Epoch-PPP)

从已有的 EKF 和序贯最小二乘（Sequential Least Squares，SLS）笔记出发，用最小二乘平差推到因子图优化（Factor Graph Optimization，FGO）。贝叶斯网络、概率图模型、流形和李群李代数先留到各自用到的时候再展开。

> 把多个历元的待估参数放在一起，将 GNSS 观测方程、IMU 递推方程和参数随机游走模型等写成带权方程，再做联合最小二乘平差。迭代时，各个历元的参数都可以更新。

以下从普通 LS 推到 SLS、EKF 和 FGO，再分别代入 **PPP 和 PPP/IMU 紧组合**。

---

<a name="1-从-lssls-和-ekf-到-fgo"></a>


先取三个历元的 GNSS 观测值。

```math
\mathbf{y}_1,\quad \mathbf{y}_2,\quad \mathbf{y}_3
```

对应的待估参数为

```math
\mathbf{x}_1,\quad \mathbf{x}_2,\quad \mathbf{x}_3
```

接下来对照这三组观测在各方法中的用法。

<a name="11-普通最小二乘-ls"></a>
<a name="fgo-4-1-1"></a>

## 4.1.1 普通最小二乘 LS

以 SPP 为例，在每个历元估计四个参数。

```math
\mathbf{x}_k=
\begin{bmatrix}
x_k&y_k&z_k&c\delta t_k
\end{bmatrix}^{T}
```

为每个历元分别建立观测方程。

```math
\mathbf{l}_k=\mathbf{H}_k\delta\mathbf{x}_k+\boldsymbol{\varepsilon}_k
```

求解得到

```math
\delta\hat{\mathbf{x}}_k=
(\mathbf{H}_k^T\mathbf{P}_k\mathbf{H}_k)^{-1}
\mathbf{H}_k^T\mathbf{P}_k\mathbf{l}_k
```

三个历元分别计算。

```mermaid
flowchart TB
    A1["历元 1 GNSS"] --> B1["LS"] --> C1["位置 1"]
    A2["历元 2 GNSS"] --> B2["LS"] --> C2["位置 2"]
    A3["历元 3 GNSS"] --> B3["LS"] --> C3["位置 3"]
```

第一个历元算得再好，对于第二个历元的独立 LS 解也没有直接帮助。

---

<a name="12-序贯最小二乘-sls"></a>
<a name="fgo-4-1-2"></a>

## 4.1.2 序贯最小二乘 SLS

换成静态定位后，接收机的位置保持不变。

这里先只估计位置，暂时略去钟差。

那么三个历元实际上估计的是同一个参数。

```math
\mathbf{x}_1=\mathbf{x}_2=\mathbf{x}_3=\mathbf{x}
```

把三个历元的观测方程堆叠起来。

```math
\begin{bmatrix}
\mathbf{l}_1\\
\mathbf{l}_2\\
\mathbf{l}_3
\end{bmatrix}
=\begin{bmatrix}
\mathbf{H}_1\\
\mathbf{H}_2\\
\mathbf{H}_3
\end{bmatrix}
\delta\mathbf{x}
+
\boldsymbol{\varepsilon}
```

这三组观测一起做整体平差。

对应的法方程为

```math
\underbrace{
\sum_{k=1}^{3}\mathbf{H}_k^T\mathbf{P}_k\mathbf{H}_k
}_{\mathbf{N}_3}
\delta\mathbf{x}
=\underbrace{
\sum_{k=1}^{3}\mathbf{H}_k^T\mathbf{P}_k\mathbf{l}_k
}_{\mathbf{u}_3}
```

若有一天的数据，共 86400 个历元，每来一组新观测就重新计算全部历史数据，会重复计算已经形成的法方程项。

把新历元贡献的项递推加到已有法方程上。

```math
\mathbf{N}_k=
\mathbf{N}_{k-1}+
\mathbf{H}_k^T\mathbf{P}_k\mathbf{H}_k
```

```math
\mathbf{u}_k=
\mathbf{u}_{k-1}+
\mathbf{H}_k^T\mathbf{P}_k\mathbf{l}_k
```

这里的 SLS 递推以相同的线性化基准为前提。

**历史观测信息被保存在法方程中，或者等价地保存在参数估计值和协方差矩阵中。**

---

<a name="13-扩展卡尔曼滤波-ekf"></a>
<a name="fgo-4-1-3"></a>

## 4.1.3 扩展卡尔曼滤波 EKF

接下来把模型换成动态 PPP。

车辆在运动，接收机的位置不断变化，所以不能再假设

```math
\mathbf{x}_1=\mathbf{x}_2=\mathbf{x}_3
```

用运动模型描述相邻历元的状态关系。

```math
\mathbf{x}_k=f(\mathbf{x}_{k-1})+\mathbf{w}_k
```

其中

```math
\mathbf{w}_k\sim N(\mathbf{0},\mathbf{Q}_k)
```

这条关系用于 EKF 的时间更新。

<a name="状态预测"></a>
<a name="fgo-4-1-3-1"></a>

### 4.1.3.1 状态预测

```math
\hat{\mathbf{x}}_k^-
=f(\hat{\mathbf{x}}_{k-1}^+)
```

```math
\mathbf{C}_k^-=
\mathbf{F}_k\mathbf{C}_{k-1}^+
\mathbf{F}_k^T+\mathbf{Q}_k
```

<a name="观测更新"></a>
<a name="fgo-4-1-3-2"></a>

### 4.1.3.2 观测更新

```math
\mathbf{K}_k=
\mathbf{C}_k^-\mathbf{H}_k^T
(\mathbf{H}_k\mathbf{C}_k^-\mathbf{H}_k^T+\mathbf{R}_k)^{-1}
```

```math
\hat{\mathbf{x}}_k^+=
\hat{\mathbf{x}}_k^-+
\mathbf{K}_k
[\mathbf{y}_k-h(\hat{\mathbf{x}}_k^-)]
```

整个过程如下。

```mermaid
flowchart LR
    X1["历元 1<br/>状态及协方差"] -->|预测| X2["历元 2<br/>状态及协方差"]
    X2 -->|预测| X3["历元 3<br/>状态及协方差"]
    G1["GNSS 1"] --> X1
    G2["GNSS 2"] --> X2
    G3["GNSS 3"] --> X3
```

按历元写开，状态和协方差的传递过程如下。

- 第一个历元计算完，得到参数及协方差。
- 第二个历元利用第一个历元的信息进行预测和更新。
- 第三个历元利用第二个历元的信息进行预测和更新。
- 历史信息通过状态和协方差不断向后传递。

当状态转移矩阵为单位阵、过程噪声为零、待估参数保持不变，并采用一致的线性化条件时，EKF 就退化为前面写出的 SLS。

---

<a name="14-多历元联合平差"></a>
<a name="fgo-4-1-4"></a>

## 4.1.4 多历元联合平差

先列出三个历元的 GNSS 观测方程。

```math
\begin{aligned}
\mathbf{y}_1&=h_1(\mathbf{x}_1)+\boldsymbol{\varepsilon}_1\\
\mathbf{y}_2&=h_2(\mathbf{x}_2)+\boldsymbol{\varepsilon}_2\\
\mathbf{y}_3&=h_3(\mathbf{x}_3)+\boldsymbol{\varepsilon}_3
\end{aligned}
```

再列出相邻历元之间的状态转移方程。

```math
\begin{aligned}
\mathbf{x}_2&=f_1(\mathbf{x}_1)+\mathbf{w}_1\\
\mathbf{x}_3&=f_2(\mathbf{x}_2)+\mathbf{w}_2
\end{aligned}
```

把这五组方程一起放进最小二乘平差。

此时待估参数就是

```math
\boxed{
\mathbf{X}=
\begin{bmatrix}
\mathbf{x}_1\\
\mathbf{x}_2\\
\mathbf{x}_3
\end{bmatrix}
}
```

```mermaid
flowchart TB
    G1["GNSS 观测 1"] --- X1(("状态 1"))
    G2["GNSS 观测 2"] --- X2(("状态 2"))
    G3["GNSS 观测 3"] --- X3(("状态 3"))
    X1 --- F1["运动约束 1–2"] --- X2
    X2 --- F2["运动约束 2–3"] --- X3
```

当第三个历元的 GNSS 观测到来时，它可以通过运动约束，同时修改第二个历元和第一个历元的估计结果。

历史状态随新观测一起更新，对应 FGO 中的 **Smoothing（平滑）**。

从数学上，卡尔曼滤波也可以通过因子图中的变量消元得到，而固定滞后平滑则保留更多历史状态参与估计。[¹](https://borglab.github.io/gtsam/kalmanfilteringandsmoothing/) [²](https://www.cs.cmu.edu/~kaess/pub/Dellaert17fnt.pdf#page=76)

| 方法 | 主要待估参数 | 历史信息如何利用 | 新观测能否修改历史解 |
|---|---|---|---|
| 独立 LS | 当前历元 | 不利用 | 否 |
| SLS | 共同参数 | 递推法方程 | 更新共同参数 |
| 标准 EKF | 当前状态 | 状态及协方差传递 | 通常否 |
| 滑窗 FGO | 窗口内多个历元状态 | 保留相关观测和约束 | 可以 |
| Batch FGO | 全部历元状态 | 全部联合估计 | 可以 |

---

[第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.2](FGO-02-Two-Epoch-PPP)
