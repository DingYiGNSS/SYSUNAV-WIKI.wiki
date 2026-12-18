# 4.3 因子图与数学推导

[上一篇 4.2](FGO-02-Two-Epoch-PPP) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.4](FGO-04-Uncombined-PPP)

<a name="3-因子图中的变量因子与连接"></a>
<a name="fgo-4-3-1"></a>

## 4.3.1 因子图中的变量、因子与连接

FGO 文献常用 Factor Node、Variable Node、Binary Factor 和 Unary Factor 来描述因子图。

沿用上一节的测量平差，把它们对应到参数、方程和设计矩阵。

<a name="31-variable-node变量节点"></a>
<a name="fgo-4-3-1-1"></a>

### 4.3.1.1 Variable Node（变量节点）

把待估参数放在变量节点上。

例如

```math
x_1,\quad x_2,\quad B
```

在因子图中一般使用圆圈表示。

<a name="32-factor-node因子节点"></a>
<a name="fgo-4-3-1-2"></a>

### 4.3.1.2 Factor Node（因子节点）

把一条或一组带权的观测方程或约束方程写成一个**因子**。

仍沿用上面的两历元算例。

| 因子 | 对应残差方程 | 涉及的未知数 |
|---|---|---|
| 伪距因子 1 | $`P_1-x_1`$ | $`x_1`$ |
| 载波因子 1 | $`L_1-x_1-B`$ | $`x_1,B`$ |
| 伪距因子 2 | $`P_2-x_2`$ | $`x_2`$ |
| 载波因子 2 | $`L_2-x_2-B`$ | $`x_2,B`$ |

<a name="33-edge连接线"></a>
<a name="fgo-4-3-1-3"></a>

### 4.3.1.3 Edge（连接线）

用连线标出每条观测方程涉及的待估参数。

例如

```math
L_1=x_1+B
```

这条观测方程涉及 $`x_1`$ 和 $`B`$，因此载波因子需要连接这两个变量节点。

它在设计矩阵中对应的就是

```math
\mathbf{H}_{L_1}=
\begin{bmatrix}
1&0&1
\end{bmatrix}
```

中间为零，是因为第一个历元的载波观测与第二个历元的位置没有直接关系。

把上面的对应关系整理成表。

| 传统测量平差 | 因子图优化 |
|---|---|
| 待估参数 | Variable Node |
| 观测方程、约束方程 | Factor |
| 设计矩阵的非零块结构 | Graph 中的连接关系 |
| 观测值协方差阵 | Noise Model |
| 权阵 | Information Matrix |
| 验前观测残差 | Residual |
| 设计矩阵 | Jacobian Matrix |
| 法方程矩阵 | 近似 Hessian Matrix |
| 参数改正数 | Increment |
| 先验约束 | Prior Factor |
| 参数消元 | Variable Elimination |

**因子图的连接关系画出了设计矩阵的稀疏结构。**

---

<a name="4-从最小二乘推导-fgo-目标函数"></a>
<a name="fgo-4-3-2"></a>

## 4.3.2 从最小二乘推导 FGO 目标函数

<a name="41-从普通最小二乘开始"></a>
<a name="fgo-4-3-2-1"></a>

### 4.3.2.1 从普通最小二乘开始

将观测模型写为

```math
\mathbf{y}=h(\mathbf{X})+\boldsymbol{\varepsilon}
```

把残差定义为

```math
\mathbf{r}(\mathbf{X})=\mathbf{y}-h(\mathbf{X})
```

待求的是使加权残差平方和最小的一组参数。

```math
\boxed{
\hat{\mathbf{X}}
=\arg\min_{\mathbf{X}}
\mathbf{r}(\mathbf{X})^T
\mathbf{R}^{-1}
\mathbf{r}(\mathbf{X})
}
```

其中 $`\mathbf{R}`$ 为观测值协方差阵。

FGO 论文中通常把它写成

```math
\hat{\mathbf{X}}=
\arg\min_{\mathbf{X}}
\|\mathbf{r}(\mathbf{X})\|_{\mathbf{R}}^2
```

这里约定

```math
\|\mathbf{r}\|_{\mathbf{R}}^2=
\mathbf{r}^T\mathbf{R}^{-1}\mathbf{r}
```

这就是经常看到的 Mahalanobis distance（马氏距离）的平方。

<a name="42-独立因子的代价求和"></a>
<a name="fgo-4-3-2-2"></a>

### 4.3.2.2 独立因子的代价求和

前面的单组观测可以扩展到多组观测。

假设各因子的噪声相互独立，先写出整体协方差矩阵。

```math
\mathbf{R}=
\begin{bmatrix}
\mathbf{R}_1&0&0\\
0&\mathbf{R}_2&0\\
0&0&\mathbf{R}_3
\end{bmatrix}
```

那么

```math
\mathbf{r}^T\mathbf{R}^{-1}\mathbf{r}
=\sum_{i=1}^{3}
\mathbf{r}_i^T\mathbf{R}_i^{-1}\mathbf{r}_i
```

把各因子的代价加起来，就得到 FGO 的目标函数。

```math
\boxed{
\hat{\mathbf{X}}=
\arg\min_{\mathbf{X}}
\sum_i
\|\mathbf{r}_i(\mathbf{X}_i)\|_{\mathbf{R}_i}^2
}
```

其中 $`\mathbf{X}_i`$ 表示第 $`i`$ 个因子涉及的那部分未知数。

以之前的两历元 PPP 为例，这个公式展开以后就是

```math
\begin{aligned}
J=&
\frac{(0-x_1)^2}{1^2}\\
&+\frac{(100-x_1-B)^2}{0.01^2}\\
&+\frac{(12-x_2)^2}{1^2}\\
&+\frac{(110-x_2-B)^2}{0.01^2}
\end{aligned}
```

求解

```math
\min_{x_1,x_2,B}J
```

就能得到前面计算的结果。

<a name="43-从最大后验估计得到同一目标函数"></a>
<a name="fgo-4-3-2-3"></a>

### 4.3.2.3 从最大后验估计得到同一目标函数

再从概率模型推一遍。

假设观测噪声服从高斯分布，那么某一个观测值出现的概率密度为

```math
p(\mathbf{y}_i\mid\mathbf{X}_i)\propto
\exp\bigg(-\frac{1}{2}\,\mathbf{r}_i^T\mathbf{R}_i^{-1}\mathbf{r}_i\bigg)
```

根据贝叶斯公式，后验概率可写成

```math
p(\mathbf{X}|\mathbf{Y})
\propto
p(\mathbf{X})
\prod_i p(\mathbf{y}_i|\mathbf{X}_i)
```

此时最可能的参数对应后验概率的最大值。

```math
\hat{\mathbf{X}}=
\arg\max_{\mathbf{X}}
p(\mathbf{X}|\mathbf{Y})
```

对两边取负对数，将乘积化为求和，将最大化改写为最小化。

对于固定协方差的高斯模型，忽略常数项后得到

```math
\boxed{
\hat{\mathbf{X}}=
\arg\min_{\mathbf{X}}
\left[
\|\mathbf{r}_{prior}\|_{\mathbf{R}_{prior}}^2+
\sum_i\|\mathbf{r}_i\|_{\mathbf{R}_i}^2
\right]
}
```

在上述高斯假设下得到

**MAP 最大后验估计就是带有先验约束的加权最小二乘。**

<a name="44-非线性问题的线性化与迭代"></a>
<a name="fgo-4-3-2-4"></a>

### 4.3.2.4 非线性问题的线性化与迭代

PPP 中包含几何距离。

```math
\rho=
\sqrt{(x-x^s)^2+(y-y^s)^2+(z-z^s)^2}
```

几何距离是位置的非线性函数。

在近似值 $`\mathbf{X}^{(j)}`$ 处作泰勒展开。

```math
h(\mathbf{X}^{(j)}+\delta\mathbf{X})
\approx
h(\mathbf{X}^{(j)})+
\mathbf{H}\delta\mathbf{X}
```

令

```math
\mathbf{l}=\mathbf{y}-h(\mathbf{X}^{(j)})
```

则目标函数变为

```math
J=
(\mathbf{l}-\mathbf{H}\delta\mathbf{X})^T
\mathbf{P}
(\mathbf{l}-\mathbf{H}\delta\mathbf{X})
```

对参数改正数求偏导并令其为零。

```math
\frac{\partial J}{\partial\delta\mathbf{X}}=
-2\mathbf{H}^T\mathbf{P}
(\mathbf{l}-\mathbf{H}\delta\mathbf{X})=0
```

得到法方程

```math
\boxed{
\mathbf{H}^T\mathbf{P}\mathbf{H}
\delta\mathbf{X}
=\mathbf{H}^T\mathbf{P}\mathbf{l}
}
```

求得改正数后，更新状态。

```math
\mathbf{X}^{(j+1)}
=\mathbf{X}^{(j)}+\delta\mathbf{X}
```

重复线性化、求解改正数和更新，直到收敛。

上述迭代采用 **Gauss–Newton（高斯牛顿）优化算法**。

这几步与 SPP 的迭代最小二乘基本一致。

---

[上一篇 4.2](FGO-02-Two-Epoch-PPP) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.4](FGO-04-Uncombined-PPP)
