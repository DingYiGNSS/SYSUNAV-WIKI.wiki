[上一篇 4.2](FGO-02-Two-Epoch-PPP) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.4](FGO-04-Uncombined-PPP)

# 3. Factor 和 Graph 到底是什么意思？

很多文章一开始就讲 Factor Node、Variable Node、Binary Factor、Unary Factor，容易让人觉得 FGO 很复杂。

其实从测量平差的角度理解非常简单。

## 3.1 Variable Node（变量节点）

就是你的待估参数。

例如

```math
x_1,\quad x_2,\quad B
```

在因子图中一般使用圆圈表示。

## 3.2 Factor Node（因子节点）

可以简单理解为**一条或一组带有权重的观测方程或者约束方程**。

例如上面的例子。

| 因子 | 对应残差方程 | 涉及的未知数 |
|---|---|---|
| 伪距因子 1 | $`P_1-x_1`$ | $`x_1`$ |
| 载波因子 1 | $`L_1-x_1-B`$ | $`x_1,B`$ |
| 伪距因子 2 | $`P_2-x_2`$ | $`x_2`$ |
| 载波因子 2 | $`L_2-x_2-B`$ | $`x_2,B`$ |

## 3.3 Edge（连接线）

表示这个观测方程涉及哪些待估参数。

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

所以你可以建立这样一个对应关系。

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

**你甚至可以把因子图理解为设计矩阵稀疏结构的一种图形化表达。**

---

# 4. FGO 的数学公式到底是怎么推导出来的？

现在我们开始看论文里面最常出现的数学表达式。

## 4.1 从普通最小二乘开始

假设我们的观测模型为

```math
\mathbf{y}=h(\mathbf{X})+\boldsymbol{\varepsilon}
```

定义残差

```math
\mathbf{r}(\mathbf{X})=\mathbf{y}-h(\mathbf{X})
```

我们的目标是找到一组最合理的参数，使加权残差平方和最小。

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

## 4.2 为什么要对所有 Factor 求和？

因为我们有很多组观测方程。

假设不同因子的噪声相互独立，整体协方差矩阵可以写为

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

因此就得到了 FGO 最常见的目标函数。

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

## 4.3 为什么论文又要讲 MAP 最大后验估计？

因为同一个问题也可以从概率论的角度来推导。

假设观测噪声服从高斯分布，那么某一个观测值出现的概率密度为

```math
p(\mathbf{y}_i|\mathbf{X}_i)
\propto
\exp\left(
-\frac{1}{2}
\mathbf{r}_i^T\mathbf{R}_i^{-1}\mathbf{r}_i
\right)
```

根据贝叶斯公式，

```math
p(\mathbf{X}|\mathbf{Y})
\propto
p(\mathbf{X})
\prod_i p(\mathbf{y}_i|\mathbf{X}_i)
```

寻找最有可能的参数，就是最大化后验概率。

```math
\hat{\mathbf{X}}=
\arg\max_{\mathbf{X}}
p(\mathbf{X}|\mathbf{Y})
```

对两边取负对数，乘积变成求和，最大化变成最小化。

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

所以，在上述高斯假设下，

**MAP 最大后验估计就是带有先验约束的加权最小二乘。**

## 4.4 非线性问题如何求解？

PPP 中包含几何距离。

```math
\rho=
\sqrt{(x-x^s)^2+(y-y^s)^2+(z-z^s)^2}
```

显然是非线性函数。

因此需要在近似值 $`\mathbf{X}^{(j)}`$ 处进行泰勒展开。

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

对参数改正数求偏导，并令其为零。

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

求解之后更新

```math
\mathbf{X}^{(j+1)}
=\mathbf{X}^{(j)}+\delta\mathbf{X}
```

重复上述过程，直到收敛。

这就是 FGO 中经常提到的 **Gauss–Newton（高斯牛顿）优化算法**。

你会发现，这部分和你写 SPP 迭代最小二乘的代码几乎完全一样。

---

[上一篇 4.2](FGO-02-Two-Epoch-PPP) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.4](FGO-04-Uncombined-PPP)
