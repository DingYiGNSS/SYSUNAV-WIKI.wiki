# LAMBDA 整数约化

[AR 学习路线](AR)

用幺模变换保持整数格和距离，再由 LDL 分解、整数 Gauss 变换和相邻置换构造 $`Z`$。

<a name="chapter-05"></a>

## 05　LAMBDA 整数去相关的数学原理

### 5.1 为什么一定要求 $`\det Z=\pm1`$？

令整数坐标变换为：

```math
\boldsymbol z=Z^T\boldsymbol a,\qquad \hat{\boldsymbol z}=Z^T\hat{\boldsymbol a},\qquad Q_z=Z^TQ_aZ
```

原始整数格与变换后的整数格必须一一对应，即任何原始整数向量变换后仍为整数；反过来任何新整数向量变回原始空间也必须为整数。

```math
Z\in\mathbb Z^{n\times n}:\qquad Z^{-1}\in\mathbb Z^{n\times n}\quad\Longleftrightarrow\quad |\det Z|=1
```

证明：对整数矩阵，伴随矩阵也是整数。根据逆矩阵公式：

```math
Z^{-1}=\frac{\mathrm{adj}(Z)}{\det Z}
```

若 $`\det Z=\pm1`$，逆矩阵必然是整数矩阵。反过来，若 $`Z`$ 与 $`Z^{-1}`$ 都是整数矩阵，其行列式都是整数，而 $`\det Z\,\det Z^{-1}=1`$，所以只能是 $`\pm1`$。这类矩阵叫 unimodular matrix（幺模矩阵）。

合法变换示例：

```math
Z^T=\begin{bmatrix}1&-1\\0&1\end{bmatrix},\quad \begin{cases}z_1=a_1-a_2\\z_2=a_2\end{cases},\qquad \begin{cases}a_1=z_1+z_2\\a_2=z_2\end{cases}
```

| 原始整数 $`a`$ | 变换后 $`z`$ | 反变换 |
| --- | --- | --- |
| (2,3) | (−1,3) | (2,3) |
| (2,4) | (−2,4) | (2,4) |
| (3,4) | (−1,4) | (3,4) |

如果改用 $`\det Z=2`$ 的变换：

```math
Z^T=\begin{bmatrix}2&0\\0&1\end{bmatrix},\quad z_1=2a_1,\ z_2=a_2
```

新的格点 (5,3) 反变换得到 (2.5,3)，不满足原问题的整数约束。除非额外限制 $`z_1`$ 必须是偶数，否则会引入无效候选。LAMBDA 要在整个整数格搜索，所以采用幺模变换。

![幺模变换与非幺模变换后的整数格](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/assets/ar/figure_09.png)

*图 9 · 幺模变换覆盖整个整数格；$`\mathrm{diag}(2,1)`$ 只覆盖偶数列，红叉对应反变换后非整数的无效候选。*

普通特征值分解、PCA 或 Cholesky 白化虽然可以令协方差对角化，但其变换系数一般为实数，不会将整个整数格映射回自身，因此不能直接用于普通整数坐标搜索。

### 5.2 为什么最优整数解和 Ratio 不变？

由协方差变换公式：

```math
Q_z^{-1}=Z^{-1}Q_a^{-1}Z^{-T},\qquad \Delta\boldsymbol z=Z^T\Delta\boldsymbol a
```

```math
\begin{aligned}R_z&=\Delta\boldsymbol z^TQ_z^{-1}\Delta\boldsymbol z\\&=\Delta\boldsymbol a^TZ\,Z^{-1}Q_a^{-1}Z^{-T}Z^T\Delta\boldsymbol a\\&=\Delta\boldsymbol a^TQ_a^{-1}\Delta\boldsymbol a=R_a\end{aligned}
```

每个整数向量的距离都严格不变，且整数格一一对应，因此最优、次优候选及其距离完全等价。精确 ILS 搜索的理论成功率也不变（可能存在距离并列）。LAMBDA 没有增加观测信息，它是同一个优化问题的更高效表达。

### 5.3 为什么椭圆更规则了，面积却不变？

二维搜索椭圆的面积为 $`\pi C\sqrt{\det Q_a}`$。在 $`n`$ 维中，椭球体积为单位球体积乘以 $`C^{n/2}\sqrt{\det Q_a}`$。

```math
\det Q_z=\det(Z)^2\det Q_a=\det Q_a
```

```math
V_n(C)=\frac{\pi^{n/2}}{\Gamma(n/2+1)}C^{n/2}\sqrt{\det Q_a}
```

因此，在同一搜索距离 $`C`$ 下，椭球体积和有效完整整数点数量都不变。区别在于搜索树上的部分整数向量数：倾斜狭长的椭圆在某个坐标轴上可能投影很宽，导致大量外层分支，而后面的层才发现其无效。

对于 PPP-AR 常用的模糊度精度指标 ADOP（Ambiguity Dilution of Precision），也可以直接证明其在合法整数变换下保持不变：

```math
\mathrm{ADOP}(Q_z)=\det(Q_z)^{1/(2n)}=\det(Q_a)^{1/(2n)}=\mathrm{ADOP}(Q_a)
```

| 指标 | 经过幺模整数约化 |
| --- | --- |
| 浮点模糊度坐标、协方差元素、条件方差排列 | 改变 |
| 搜索椭球形状与方向 | 改变 |
| 外层分支、回溯、实际运行成本 | 可能改变，通常有利于搜索 |
| 协方差行列式、ADOP、同一 $`C`$ 下椭球体积 | 不变 |
| 同一 $`C`$ 下的有效完整整数向量数量 | 不变 |
| 精确 ILS 最优与次优距离、Ratio、理论 ILS 成功率 | 不变 |

### 5.4 第一个算例的简单整数变换

对[第 1 章](AR-Integer-Estimation)相关系数 0.9 的例子，采用 $`z_1=a_1-a_2`$、$`z_2=a_2`$：

```math
Z^T=\begin{bmatrix}1&-1\\0&1\end{bmatrix},\quad \hat{\boldsymbol z}=\begin{bmatrix}-1.15\\3.60\end{bmatrix},\quad Q_z=\begin{bmatrix}0.008&-0.004\\-0.004&0.040\end{bmatrix}
```

```math
\rho_z=\frac{-0.004}{\sqrt{0.008\times0.040}}\approx-0.223607
```

![整数变换前后的协方差椭圆](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/assets/ar/figure_10.png)

*图 10 · 第一算例变换前后误差椭圆：相同尺度、相同 $`C=4`$、中心平移至原点。面积严格相同。*

协方差行列式前后均为 0.000304，椭圆变得更规则且更接近轴向，但不是必须成为圆形。只做这一步也不保证在任意搜索顺序下减少分支数；需要结合下一章的条件方差排列理解实际加速机制。

### 5.5 主算例：为什么选择 $`z_2=a_2-10a_1`$？

先从最直观的方差最小化理解整数 Gauss 变换。保持 $`z_1=a_1`$，构造 $`z_2=a_2-\mu a_1`$，要求 $`\mu`$ 为整数以保持整数性质。其方差为：

```math
\begin{aligned}\mathrm{Var}(z_2)&=q_{22}-2\mu q_{12}+\mu^2q_{11}\\&=q_{11}\left(\mu-\frac{q_{12}}{q_{11}}\right)^2+q_{22}-\frac{q_{12}^2}{q_{11}}\end{aligned}
```

将 $`\mu`$ 暂时看作实数，求导得最优 $`\mu_\ast=q_{12}/q_{11}`$。由于 $`\mu`$ 必须为整数，只能选取距离 $`\mu_\ast`$ 最近的整数（半整数处可能并列）。

```math
\boxed{\mu=\mathrm{round}\left(\frac{q_{12}}{q_{11}}\right)}
```

主算例中 $`q_{12}/q_{11}=10`$，因此 $`\mu=10`$，新模糊度方差为 0.04。对于任意整数 $`\mu`$：

```math
Z^T=\begin{bmatrix}1&0\\-\mu&1\end{bmatrix},\quad Q_z=\begin{bmatrix}1&10-\mu\\10-\mu&(\mu-10)^2+0.04\end{bmatrix}
```

| $`\mu`$ | $`\mathrm{Var}(z_2)`$ | 相关系数 |
| --- | --- | --- |
| 0 | 100.04 | 0.999800 |
| 5 | 25.04 | 0.999201 |
| 8 | 4.04 | 0.995037 |
| 9 | 1.04 | 0.980581 |
| 10 | 0.04 | 0 |
| 11 | 1.04 | −0.980581 |
| 12 | 4.04 | −0.995037 |

![整数 Gauss 系数和新模糊度方差的关系](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/assets/ar/figure_11.png)

*图 11 · 整数系数 $`\mu`$ 对新模糊度方差的影响；$`\mu=10`$ 时达到最小值 0.04。*

变换后：

```math
\hat{\boldsymbol z}=\begin{bmatrix}2.1\\21.2-10(2.1)\end{bmatrix}=\begin{bmatrix}2.1\\0.2\end{bmatrix}
```

```math
\begin{aligned}Q_z&=\begin{bmatrix}1&0\\-10&1\end{bmatrix}\begin{bmatrix}1&10\\10&100.04\end{bmatrix}\begin{bmatrix}1&-10\\0&1\end{bmatrix}\\&=\begin{bmatrix}1&10\\0&0.04\end{bmatrix}\begin{bmatrix}1&-10\\0&1\end{bmatrix}\\&=\begin{bmatrix}1&0\\0&0.04\end{bmatrix}\end{aligned}
```

变换后的协方差为对角矩阵，距离式化为两个独立的标量项。

```math
\boxed{R=\frac{(z_1-2.1)^2}{1}+\frac{(z_2-0.2)^2}{0.04}\le4}
```

也可在[第 3 章](AR-Conditional-Search)的条件距离公式中直接代入 $`z_1=a_1`$、$`z_2=a_2-10a_1`$ 得到。原来要给定 $`a_1`$ 才能计算的第二层条件残差 $`a_2-10a_1-0.2`$，现在变成独立的新模糊度残差 $`z_2-0.2`$。

### 5.6 变换后为什么只需要搜索一个外层分支？

首先搜索 $`z_2`$：其标准差为 0.2，距离上界 $`C=4`$。

```math
|z_2-0.2|\le\sqrt{0.04\times4}=0.4\quad\Rightarrow\quad z_2\in[-0.2,0.6]
```

只有整数 $`z_2=0`$。它占用距离 $`0.2^2/0.04=1`$，剩余预算为 3。

```math
|z_1-2.1|\le\sqrt{3}\quad\Rightarrow\quad z_1\in[0.367949,3.832051]
```

所以 $`z_1=1,2,3`$，反变换 $`a_1=z_1`$、$`a_2=z_2+10z_1`$，得到原空间同样的三个整数向量。

![约化前后三个有效整数点的一一对应](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/assets/ar/figure_12.png)

*图 12 · 同一 $`C=4`$ 下三个有效点一一对应。两图坐标显示比例不同，视觉面积不可直接比较；数学面积相同。*

椭圆面积前后均为 $`\pi\cdot4\sqrt{0.04}=0.8\pi`$。原始空间先 $`a_2`$ 搜索时有 40 个外层分支，先 $`a_1`$ 时有 4 个，去相关后先 $`z_2`$ 只有 1 个。**有效整数点没减少，减少的是找到这些点之前必须考虑的外层分支和条件估计。**

### 5.7 扩展算例：耦合越强，原始搜索的外层范围如何变化？

用整数 $`k`$ 控制协方差的耦合强度，可得到一组便于比较搜索范围的教学算例。

```math
Q(k)=\begin{bmatrix}1&k\\k&k^2+0.04\end{bmatrix},\qquad \hat{\boldsymbol a}(k)=\begin{bmatrix}2.1\\2.1k+0.2\end{bmatrix}
```

```math
Z^T(k)=\begin{bmatrix}1&0\\-k&1\end{bmatrix},\qquad Q_z=\begin{bmatrix}1&0\\0&0.04\end{bmatrix}
```

当 $`k`$ 增大时，原始空间 $`a_2`$ 的标准差为 $`\sqrt{k^2+0.04}`$，第一层搜索半宽为 $`\sqrt{C(k^2+0.04)}`$；变换后 $`z_2`$ 的标准差始终为 0.2，第一层半宽始终为 $`\sqrt{0.04C}`$。$`C=4`$ 时，不同 $`k`$ 的外层分支数量如下。

| 整数 $`k`$ | 原始相关系数 | 原始 $`a_2`$ 投影区间 | 原始外层分支 | 约化后外层分支 |
| --- | --- | --- | --- | --- |
| 0 | 0.000000 | -0.200 ~ 0.600 | 1 | 1 |
| 1 | 0.980581 | 0.260 ~ 4.340 | 4 | 1 |
| 2 | 0.995037 | 0.380 ~ 8.420 | 8 | 1 |
| 5 | 0.999201 | 0.692 ~ 20.708 | 20 | 1 |
| 10 | 0.999800 | 1.196 ~ 41.204 | 40 | 1 |
| 15 | 0.999911 | 1.697 ~ 61.703 | 60 | 1 |
| 20 | 0.999950 | 2.198 ~ 82.202 | 80 | 1 |

这种构造说明，在耦合非常强且能够找到合适整数线性组合的情况下，原始空间的外层搜索开销可以迅速增大，而合法整数变换能够消除这一具体结构造成的开销。并非所有高相关性协方差都能完全去相关，实际效果还依赖格结构、搜索顺序、边界和 $`m`$。

### 5.8 LAMBDA 真正目标不是把椭圆变成圆

主算例变换后方差为 1 和 0.04，椭圆长短轴比例仍然为 5:1，并非圆形。但只要优先搜索方差很小的 $`z_2`$，就可以十分高效。因此，相关系数变小不是唯一目的，更重要的是优化条件方差结构和搜索顺序。第 6、7 章将从 LDL 分解和矩阵置换解释这一点。

<a name="chapter-06"></a>

## 06　LDL 分解与高维条件距离的数学基础

### 6.1 为什么需要分解 $`Q`$，而不是直接计算 $`Q^{-1}`$？

直接计算 $`n`$ 维二次型包含大量交叉项，难以进行部分距离的非负剪枝。二维配方法虽然容易理解，但 30 或 50 维时需要自动化的矩阵分解。LAMBDA 采用以下约定（注意与部分教材 $`Q=LDL^{\mathsf T}`$ 的方向不同）：

```math
Q=L^TDL,\quad L=\begin{bmatrix}1&0&\cdots&0\\l_{21}&1&\cdots&0\\\vdots&\vdots&\ddots&\vdots\\l_{n1}&l_{n2}&\cdots&1\end{bmatrix},\quad D=\mathrm{diag}(d_1,\ldots,d_n)
```

$`Q`$ 为正定矩阵，$`L`$ 为单位下三角矩阵，$`D`$ 的所有元素为正。$`L`$ 描述条件估计中的耦合系数，$`D`$ 描述由后向前搜索对应的条件方差。

### 6.2 二维分解逐项推导

```math
\begin{aligned}Q&=\begin{bmatrix}1&l_{21}\\0&1\end{bmatrix}\begin{bmatrix}d_1&0\\0&d_2\end{bmatrix}\begin{bmatrix}1&0\\l_{21}&1\end{bmatrix}\\&=\begin{bmatrix}d_1+l_{21}^2d_2&l_{21}d_2\\l_{21}d_2&d_2\end{bmatrix}\end{aligned}
```

和原始 $`Q`$ 的元素逐项比较：

```math
\boxed{d_2=q_{22},\quad l_{21}=\frac{q_{12}}{q_{22}},\quad d_1=q_{11}-\frac{q_{12}^2}{q_{22}}}
```

主算例中的分解为：

```math
L=\begin{bmatrix}1&0\\10/100.04&1\end{bmatrix}\approx\begin{bmatrix}1&0\\0.099960016&1\end{bmatrix},\qquad D=\begin{bmatrix}0.04/100.04&0\\0&100.04\end{bmatrix}
```

可以看到 $`d_2`$ 是第一层使用的边缘方差，$`d_1`$ 是给定第二个参数后的条件方差。

### 6.3 从 LDL 分解严格推出高维条件距离

```math
Q^{-1}=L^{-1}D^{-1}L^{-T}
```

```math
R=\boldsymbol v^TL^{-1}D^{-1}L^{-T}\boldsymbol v,\qquad \boldsymbol v=\boldsymbol a-\hat{\boldsymbol a}
```

令 $`u=L^{-\mathsf T}v`$，即 $`L^{\mathsf T}u=v`$。由于 $`L^{\mathsf T}`$ 是上三角矩阵，可以从最后一个分量开始向前回代。

```math
\begin{aligned}u_n&=v_n\\u_{n-1}&=v_{n-1}-l_{n,n-1}u_n\\u_i&=v_i-\sum_{j=i+1}^{n}l_{ji}u_j\end{aligned}
```

定义 $`u_i=a_i-\bar a_i`$，从上式移项得到：

```math
\boxed{\bar a_i=\hat a_i+\sum_{j=i+1}^n l_{ji}(a_j-\bar a_j)}
```

```math
\boxed{R=\boldsymbol u^TD^{-1}\boldsymbol u=\sum_{i=1}^n\frac{(a_i-\bar a_i)^2}{d_i}}
```

在 $`Q=L^{\mathsf T}DL`$ 和 $`v=a-\hat a`$ 的约定下，条件均值递推式使用加号。搜索从 $`i=n`$ 向 $`i=1`$ 递推，每层使用已经确定的后续候选及其条件残差。

二维时：

```math
\begin{aligned}u_2&=a_2-\hat a_2\\u_1&=a_1-\hat a_1-l_{21}(a_2-\hat a_2)\\R&=\frac{(a_2-\hat a_2)^2}{d_2}+\frac{[a_1-\hat a_1-l_{21}(a_2-\hat a_2)]^2}{d_1}\end{aligned}
```

上式与[第 3 章](AR-Conditional-Search)先 $`a_2`$ 后 $`a_1`$ 的条件距离一致。

### 6.4 三维搜索时条件均值如何逐层递推？

```math
\begin{aligned}\bar a_3&=\hat a_3\\\bar a_2&=\hat a_2+l_{32}(a_3-\bar a_3)\\\bar a_1&=\hat a_1+l_{21}(a_2-\bar a_2)+l_{31}(a_3-\bar a_3)\end{aligned}
```

```math
R=\frac{(a_3-\bar a_3)^2}{d_3}+\frac{(a_2-\bar a_2)^2}{d_2}+\frac{(a_1-\bar a_1)^2}{d_1}
```

每次选择一个整数，计算该层的距离，再利用累加和判断是否值得进入下一层。需要回溯时，更新受到上层整数影响的条件浮点值。

### 6.5 为什么条件方差的排列如此重要？

| 条件方差 | 原始空间先 $`a_2`$ | 只交换顺序先 $`a_1`$ | 去相关后先 $`z_2`$ |
| --- | --- | --- | --- |
| 第一层 $`d_2`$ | 100.04 | 1 | 0.04 |
| 第二层 $`d_1`$ | 0.000399840064 | 0.04 | 1 |
| 乘积 | 0.04 | 0.04 | 0.04 |

![三种搜索顺序的条件方差](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/assets/ar/figure_13.png)

*图 13 · 条件方差结构决定剪枝在哪一层发生。方差乘积保持 0.04，但外层方差可大幅下降。*

由于所有条件方差的乘积等于 $`\det Q`$，不可能通过合法整数变换使所有条件方差都任意变小。但是可以将较有利的方差结构放在搜索树外层，让剪枝尽早发生。单纯改变顺序只是在原有参数中选择，而整数变换可以构造新的整数线性组合，例如将原本只能在第二层利用的 0.04 方差变为第一层的方差。

<a name="chapter-07"></a>

## 07　Z 矩阵的构造：Integer Gauss 与 Permutation

### 7.1 $`Z`$ 不是事先猜出来的

真实 LAMBDA 首先计算原始 $`Q`$ 的 LDL 分解，再将 $`Z`$ 初始化为单位矩阵。接下来通过一系列整数 Gauss 变换和相邻参数置换，逐步改善 $`L`$ 与 $`D`$。整个过程中始终维护如下恒等式：

```math
\boxed{Z^TQ_aZ=L^TDL},\qquad Z_0=I
```

每实施一次合法整数变换，就把该操作乘入累计的 $`Z`$。实际 Reduction 不必每次重新计算完整的 $`Z^{\mathsf T}QZ`$，只需更新 $`L`$、$`D`$ 与 $`Z`$ 即可。

### 7.2 Integer Gauss Transformation（IGT）

对单位下三角矩阵 $`L`$ 中的非对角元素 $`l_{ij}`$（$`i\gt j`$），选择最接近它的整数 $`\mu`$，并构造初等矩阵：

```math
\mu=\mathrm{round}(l_{ij}),\qquad G_{ij}=I-\mu e_ie_j^T
```

```math
L' = LG_{ij},\qquad Z'=ZG_{ij},\qquad D'=D
```

右乘 $`G`$ 相当于将矩阵第 $`j`$ 列减去 $`\mu`$ 倍的第 $`i`$ 列。因此 $`l^{\prime}_{ij}=l_{ij}-\mu`$，绝对值不超过 0.5。其它受影响的下三角元素也必须一起更新，并非只修改一个元素。

| 原 $`l_{ij}`$ | $`\mu`$ | 新 $`l^{\prime}_{ij}`$ |
| --- | --- | --- |
| 3.8 | 4 | −0.2 |
| 2.3 | 2 | 0.3 |
| 10 | 10 | 0 |
| −4.7 | −5 | 0.3 |
| 0.3 | 0 | 0.3 |

为什么能够保持协方差恒等式？直接代入：

```math
\begin{aligned}Z'^TQ_aZ'&=G^TZ^TQ_aZG\\&=G^TL^TDLG=(LG)^TD(LG)\\&=L'^TDL'\end{aligned}
```

$`G`$ 是单位下三角整数矩阵，因此 $`\det G=1`$。IGT 这一操作不会改变 $`D`$，但会改变 $`L`$ 中的耦合项，并可能为后续置换创造条件。约化的目标不能仅理解为让普通相关系数最小。

### 7.3 Permutation：为什么不能只进行 Gauss 变换？

当 $`D`$ 的最后一个元素很大时，由最后一维开始搜索就会产生很多外层分支。Permutation 可以调整搜索顺序，但不是简单地把 $`D`$ 元素从小到大排列，因为交换参数后条件方差本身也需要重新计算。

二维相邻参数交换矩阵：

```math
P=\begin{bmatrix}0&1\\1&0\end{bmatrix},\quad \det P=-1,\quad Z'=ZP
```

原协方差块：

```math
Q=L^TDL=\begin{bmatrix}d_1+l_{21}^2d_2&l_{21}d_2\\l_{21}d_2&d_2\end{bmatrix}
```

定义 $`\delta=d_1+l_{21}^2d_2`$，交换两行两列后：

```math
Q'=P^TQP=\begin{bmatrix}d_2&l_{21}d_2\\l_{21}d_2&\delta\end{bmatrix}
```

再次比较 $`Q^{\prime}=(L^{\prime})^{\mathsf T}D^{\prime}L^{\prime}`$ 的元素，得到：

```math
\begin{aligned}d'_2&=\delta\\l'_{21}&=\frac{l_{21}d_2}{\delta}\\d'_1&=d_2-\frac{l_{21}^2d_2^2}{\delta}=\frac{d_1d_2}{\delta}\end{aligned}
```

因为搜索方向从后往前，若 $`\delta\lt d_2`$，说明置换后第一层方差变小，所以该操作有利。

```math
\boxed{\delta=d_j+l_{j+1,j}^2d_{j+1}\lt d_{j+1}}
```

这是一般相邻参数置换的主要判断准则。对高维情形，这个 2×2 块应理解为已经给定后续参数后的条件协方差块。RTKLIB 实际使用 $`\delta+10^{-6}\lt d_{j+1}`$，避免数值误差导致反复置换。

### 7.4 高维置换时 $`L`$ 的其它元素如何更新？

下标从 1 开始。交换 $`j`$ 与 $`j+1`$，令 $`l=l_{j+1,j}`$，并定义以下三个量。

```math
\delta=d_j+l^2d_{j+1},\quad \eta=\frac{d_j}{\delta},\quad \lambda=\frac{d_{j+1}l}{\delta}
```

更新相邻条件方差与耦合系数：

```math
d'_j=\eta d_{j+1},\qquad d'_{j+1}=\delta,\qquad l'_{j+1,j}=\lambda
```

对于每个 $`k\lt j`$，记原始元素 $`a_0=l_{j,k}`$、$`a_1=l_{j+1,k}`$，则需要同时更新：

```math
\boxed{\begin{aligned}l'_{j,k}&=-l\,a_0+a_1\\l'_{j+1,k}&=\eta a_0+\lambda a_1\end{aligned}}
```

令 $`\boldsymbol v`$ 为给定后续变量后的残差。置换前，两个局部残差满足 $`u_{j+1}=v_{j+1}`$ 和 $`u_j=v_j-lv_{j+1}`$。置换后，$`u^{\prime}_{j+1}=v_j=u_j+lu_{j+1}`$。另一个局部残差为 $`u^{\prime}_j=v_{j+1}-\lambda v_j`$，代入后得到 $`u^{\prime}_j=-\lambda u_j+\eta u_{j+1}`$，其中 $`\eta=1-\lambda l`$。因此原来的线性组合可写成

```math
\begin{aligned}a_0u_j+a_1u_{j+1}&=(-la_0+a_1)u'_j\\&\quad+(\eta a_0+\lambda a_1)u'_{j+1}\end{aligned}
```

这保证了更前面条件残差的数学表达仍然等价。对于 $`k\gt j+1`$，交换 $`L`$ 的第 $`k`$ 行中第 $`j`$ 与 $`j+1`$ 列的元素；并交换 $`Z`$ 的第 $`j`$ 与第 $`j+1`$ 列。实际源码中正是按照这种局部更新方式进行，而不是重新做完整 LDL 分解。

### 7.5 三维 Gauss 变换算例：$`Z`$ 如何累计？

为单独学习 IGT，先忽略置换，假设已经得到以下 $`L`$，令 $`Z=I_3`$；$`D`$ 可为任意正对角矩阵。

```math
L_0=\begin{bmatrix}1&0&0\\2.3&1&0\\3.8&-1.6&1\end{bmatrix},\qquad Z_0=I_3
```

第一步，处理 $`l_{32}=-1.6`$，$`\mu=-2`$，即第 2 列加 2 倍第 3 列：

```math
G_1=\begin{bmatrix}1&0&0\\0&1&0\\0&2&1\end{bmatrix},\quad L_1=L_0G_1=\begin{bmatrix}1&0&0\\2.3&1&0\\3.8&0.4&1\end{bmatrix}
```

第二步，处理 $`l_{21}=2.3`$，$`\mu=2`$，第 1 列减去 2 倍第 2 列。注意 $`l_{31}`$ 同时从 3.8 变成 3.0。

```math
G_2=\begin{bmatrix}1&0&0\\-2&1&0\\0&0&1\end{bmatrix},\quad L_2=\begin{bmatrix}1&0&0\\0.3&1&0\\3.0&0.4&1\end{bmatrix}
```

```math
Z_2=G_1G_2=\begin{bmatrix}1&0&0\\-2&1&0\\-4&2&1\end{bmatrix}
```

第三步，处理更新后的 $`l_{31}=3.0`$，$`\mu=3`$。

```math
G_3=\begin{bmatrix}1&0&0\\0&1&0\\-3&0&1\end{bmatrix},\quad L_3=\begin{bmatrix}1&0&0\\0.3&1&0\\0&0.4&1\end{bmatrix}
```

```math
\boxed{Z_3=G_1G_2G_3=\begin{bmatrix}1&0&0\\-2&1&0\\-7&2&1\end{bmatrix}}
```

所有被约化的非对角元素均不超过 0.5，且 $`\det Z_3=1`$。这里仅演示 IGT，未给出 $`D`$ 和置换条件，不能视为完整三维 LAMBDA Reduction。

### 7.6 迭代何时结束？$`Z`$ 是否唯一？

一般的 Reduction 从靠后的列开始，执行 IGT，然后检查相邻参数是否需要置换。如果置换，相关 $`L`$、$`D`$ 已经发生变化，因此重新检查受影响的部分；若不置换，则继续向前。整个过程结束后得到适合搜索的约化结构，而不是保证找到某种全局唯一的“最圆”椭球。

$`Z`$ 不唯一；它依赖初始排列、实现策略和容差。只要变换合法，精确 ILS 搜索结果不变（并列候选例外）。经典 Reduction 仅依赖协方差 $`Q`$，不依赖浮点模糊度的具体数值。实际浮点舍入和固定绝对容差也可能导致不同的约化结果。

---

[AR 学习路线](AR) · [上篇 · 条件估计与逐层搜索](AR-Conditional-Search) · [下篇 · LAMBDA 完整算例](AR-LAMBDA-Example)
