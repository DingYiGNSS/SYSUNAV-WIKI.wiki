[上一篇 4.1](FGO-01-LS-SLS-EKF) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.3](FGO-03-Factors-and-Equations)

# 2. 用一个可以手算的例子理解 FGO

这一部分非常重要。

我们直接用 PPP 中最熟悉的伪距和载波相位来举例。

## 2.1 假设有两个历元的 PPP 观测值

为了方便计算，我们做极大的简化。

- 只估计一维位置 $`x`$。
- 钟差、对流层、电离层等已经改正。
- 载波相位已经转换为米。
- 两个历元之间没有周跳。
- 模糊度以米为单位，记为 $`B`$。
- 将几何距离简化为一维位置观测。

那么观测方程为

```math
P_k=x_k+\varepsilon_P
```

```math
L_k=x_k+B+\varepsilon_L
```

假设获得以下观测数据。

| 观测值 | 历元 1 | 历元 2 | 标准差 |
|---|---:|---:|---:|
| 伪距 P | 0 m | 12 m | 1 m |
| 载波 L | 100 m | 110 m | 0.01 m |

现在出现了一个很有意思的情况。

根据伪距，两历元之间移动了

```math
12-0=12\ \mathrm{m}
```

根据载波相位，由于模糊度没有发生变化，两历元之间移动了

```math
110-100=10\ \mathrm{m}
```

显然，两个结果存在矛盾。

那么应该相信谁？

由于载波的精度远高于伪距，我们更加相信两个历元之间的真实位移接近 10 m。

但是第一个历元和第二个历元的绝对位置到底是多少？

这就是 FGO 可以非常直观地解决的问题。

## 2.2 建立待估参数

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

## 2.3 建立观测方程

```math
\begin{aligned}
P_1&=x_1\\
L_1&=x_1+B\\
P_2&=x_2\\
L_2&=x_2+B
\end{aligned}
```

写成你最熟悉的矩阵形式。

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

直接使用加权最小二乘。

```math
\hat{\mathbf{X}}=
(\mathbf{H}^T\mathbf{P}\mathbf{H})^{-1}
\mathbf{H}^T\mathbf{P}\mathbf{y}
```

得到

```math
\boxed{
\begin{aligned}
\hat{x}_1&\approx1.000\ \mathrm{m}\\
\hat{x}_2&\approx11.000\ \mathrm{m}\\
\hat{B}&=99.000\ \mathrm{m}
\end{aligned}
}
```

这个结果非常合理。

- 第一个历元的伪距从 0 m 调整到了约 1 m。
- 第二个历元的伪距从 12 m 调整到了约 11 m。
- 两个历元之间的位移约为 10 m。
- 两个历元的载波相位基本都得到了满足。

**尤其值得注意的是，第二个历元的观测值改变了第一个历元的位置估计。**

这就是联合平差带来的效果。

<a name="fgo-two-epoch-graph"></a>

## 2.4 将上面的矩阵画成因子图

下面这个例子可以直接操作。你可以拖动第二个历元的伪距，观察第一个历元的位置和模糊度如何同时变化。也可以模拟周跳，或者加入一个标准差为 0.1 m、位移为 10 m 的简化 IMU 约束。

![两个历元的位置和模糊度估计](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/PPP-and-Estimation/FGO/assets/2-4.png)

[保存交互图 HTML](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/PPP-and-Estimation/FGO/examples/ppp-two-epochs.html) 后，用浏览器打开保存的 `ppp-two-epochs.html`。

建议你重点尝试以下三个操作。

1. 保持载波连续，改变第二个历元伪距，观察第一个历元的位置变化。
2. 打开周跳开关，观察两个历元失去共享模糊度以后发生什么。
3. 在发生周跳的情况下加入 IMU，观察两个历元如何重新建立联系。

这里其实已经包含了 PPP 和 PPP/IMU 因子图最核心的区别。

---

[上一篇 4.1](FGO-01-LS-SLS-EKF) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.3](FGO-03-Factors-and-Equations)
