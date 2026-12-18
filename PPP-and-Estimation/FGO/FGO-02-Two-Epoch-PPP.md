# 4.2 两个历元手算 PPP

[上一篇 4.1](FGO-01-LS-SLS-EKF) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.3](FGO-03-Factors-and-Equations)

<a name="2-两个历元手算-ppp"></a>


两历元算例使用 PPP 的伪距和载波相位观测。

<a name="21-两个历元的-ppp-观测"></a>
<a name="fgo-4-2-1"></a>

## 4.2.1 两个历元的 PPP 观测

为便于手算，采用以下假设。

- 只估计一维位置 $`x`$。
- 钟差、对流层、电离层等已经改正。
- 载波相位已经转换为米。
- 两个历元之间没有周跳。
- 模糊度以米为单位，记为 $`B`$。
- 将几何距离简化为一维位置观测。

在这些假设下，观测方程为

```math
P_k=x_k+\varepsilon_P
```

```math
L_k=x_k+B+\varepsilon_L
```

取以下两组观测。

| 观测值 | 历元 1 | 历元 2 | 标准差 |
|---|---:|---:|---:|
| 伪距 P | 0 m | 12 m | 1 m |
| 载波 L | 100 m | 110 m | 0.01 m |

先用伪距相减，得到两历元之间的位移。

```math
12-0=12\ \mathrm{m}
```

载波相位中的模糊度保持不变，相减后得到另一组位移。

```math
110-100=10\ \mathrm{m}
```

两类观测给出的位移相差 2 m。

在这个算例的权重下，载波的精度高于伪距，联合解的位移会更接近 10 m。

两个历元各自的位置还没有确定。

把两个位置和共享模糊度一起放进联合平差。

<a name="22-建立待估参数"></a>
<a name="fgo-4-2-2"></a>

## 4.2.2 建立待估参数

由于没有发生周跳，两个历元共享同一个模糊度。

```math
\mathbf{X}=
\begin{bmatrix}
x_1\\
x_2\\
B
\end{bmatrix}
```

一共有三个未知数、四个观测值。

<a name="23-建立观测方程"></a>
<a name="fgo-4-2-3"></a>

## 4.2.3 建立观测方程

```math
\begin{aligned}
P_1&=x_1\\
L_1&=x_1+B\\
P_2&=x_2\\
L_2&=x_2+B
\end{aligned}
```

把四条观测方程写成矩阵。

```math
\underbrace{
\begin{bmatrix}
0\\
100\\
12\\
110
\end{bmatrix}
}_{\mathbf{y}}
=\underbrace{
\begin{bmatrix}
1&0&0\\
1&0&1\\
0&1&0\\
0&1&1
\end{bmatrix}
}_{\mathbf{H}}
\underbrace{
\begin{bmatrix}
x_1\\
x_2\\
B
\end{bmatrix}
}_{\mathbf{X}}
+
\boldsymbol{\varepsilon}
```

权阵为

```math
\mathbf{P}=
\begin{bmatrix}
1&0&0&0\\
0&10000&0&0\\
0&0&1&0\\
0&0&0&10000
\end{bmatrix}
```

接着用加权最小二乘求解。

```math
\hat{\mathbf{X}}=
(\mathbf{H}^T\mathbf{P}\mathbf{H})^{-1}
\mathbf{H}^T\mathbf{P}\mathbf{y}
```

算得

```math
\boxed{
\begin{aligned}
\hat{x}_1&\approx1.000\ \mathrm{m}\\
\hat{x}_2&\approx11.000\ \mathrm{m}\\
\hat{B}&=99.000\ \mathrm{m}
\end{aligned}
}
```

- 第一个历元的伪距从 0 m 调整到了约 1 m。
- 第二个历元的伪距从 12 m 调整到了约 11 m。
- 两个历元之间的位移约为 10 m。
- 两个历元的载波相位基本都得到了满足。

**第二个历元的观测通过共享模糊度改变了第一个历元的位置估计。**

<a name="fgo-two-epoch-graph"></a>

<a name="24-将上面的矩阵画成因子图"></a>
<a name="fgo-4-2-4"></a>

## 4.2.4 将上面的矩阵画成因子图

在交互图中改变第二个历元的伪距，比较第一个历元的位置和模糊度。图中也保留了周跳开关和一条位移为 10 m、标准差为 0.1 m 的简化 IMU 约束。

![两个历元的位置和模糊度估计](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/PPP-and-Estimation/FGO/assets/2-4.png)

交互示例可以[保存为 HTML](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/PPP-and-Estimation/FGO/examples/ppp-two-epochs.html)，保存后的 `ppp-two-epochs.html` 用浏览器打开。

按三种条件比较结果。

1. 保持载波连续，改变第二个历元的伪距，记录第一个历元的位置变化。
2. 加入周跳，观察拆开共享模糊度后的结果。
3. 在周跳条件下加入 IMU，观察两个历元怎样通过位移约束重新连接。

三组对照把 PPP 的共享模糊度和 PPP/IMU 中的位移约束分别对应到图上的连接。

---

[上一篇 4.1](FGO-01-LS-SLS-EKF) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.3](FGO-03-Factors-and-Equations)
