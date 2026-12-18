# 4.9 多历元联合平差与卡尔曼滤波

[上一篇 4.8](FGO-08-Implementation) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.10](FGO-10-Relinearization-and-Experiments)

<a name="fgo-4-9-1"></a>

## 4.9.1 把多个历元的 H 叠起来，就得到 FGO 了吗？

假设一辆车连续行驶了 20 秒，每秒都有一组 GNSS 观测。原来的 EKF 程序已经能计算每秒的设计矩阵 $`\mathbf H_k`$、观测协方差 $`\mathbf R_k`$、状态转移矩阵 $`\mathbf F_k`$ 和过程噪声协方差 $`\mathbf Q_k`$。

现在希望把这 20 秒放在一起解算。一个自然的想法是，把每一秒的 $`\mathbf H_k`$ 依次排到一张大矩阵中，再把相邻两秒的运动关系补进去。这一做法和多历元因子图优化究竟差在哪里？

先把问题缩小到三个历元。为避免把非线性迭代和时间递推混在一起，前面三节先采用线性高斯模型。相同的矩阵推导也适用于各方法采用同一线性化点、同一权重后得到的线性子问题。

<a name="fgo-4-9-1-1"></a>

### 4.9.1.1 只叠加观测，会出现两种不同的解

假设三秒的观测分别为 $`0`$、$`12`$ 和 $`23`$ m，且精度相同。先看下面两种写法。

```math
\begin{bmatrix}0\\12\\23\end{bmatrix}
=\begin{bmatrix}1\\1\\1\end{bmatrix}x+\boldsymbol\varepsilon,
\qquad
\begin{bmatrix}0\\12\\23\end{bmatrix}
=\begin{bmatrix}1&0&0\\0&1&0\\0&0&1\end{bmatrix}
\begin{bmatrix}x_1\\x_2\\x_3\end{bmatrix}
+\boldsymbol\varepsilon.
```

左边只有一列。三秒共同估计一个位置，等权平均得到 $`11.667`$ m。右边有三列，每一秒各估一个位置，解仍然是 $`0`$、$`12`$、$`23`$ m。

同样把三秒观测放在一起，左边把车当成静止，右边允许车辆运动，但三秒之间没有互相提供信息。**一张矩阵里有多少行，不能说明各历元是否真正联系起来。关键在于每一行用到了哪些列。**

<a name="fgo-4-9-1-2"></a>

### 4.9.1.2 再加两行，车辆的运动就进入了平差

假设有独立的运动信息，车辆每秒向前移动约 10 m。把两个位置的差写出来，

```math
10=x_2-x_1+\varepsilon_{12},\qquad
10=x_3-x_2+\varepsilon_{23}.
```

用这两条方程补在原来三行下面，得到

```math
\underbrace{\begin{bmatrix}0\\12\\23\\10\\10\end{bmatrix}}_{\mathbf y}
=\underbrace{\begin{bmatrix}
1&0&0\\0&1&0\\0&0&1\\
-1&1&0\\0&-1&1
\end{bmatrix}}_{\mathbf A}
\underbrace{\begin{bmatrix}x_1\\x_2\\x_3\end{bmatrix}}_{\mathbf X}
+\boldsymbol\varepsilon.
```

位置观测的标准差为 1 m，位移观测的标准差为 0.1 m。于是 $`\mathbf W=\mathrm{diag}(1,1,1,100,100)`$。例如第四行对代价的贡献就是 $`100[10-(x_2-x_1)]^2`$。

![三历元因子与设计矩阵的逐行对应](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/PPP-and-Estimation/FGO/assets/fgo17.png)

图中第一行只接触 $`x_1`$，第四行同时接触 $`x_1`$ 和 $`x_2`$。在图上是一条因子连接两个变量，在矩阵中就是同一行出现两个非零系数。第五行再把 $`x_2`$ 与 $`x_3`$ 联系起来。即使没有一行同时用到 $`x_1`$ 和 $`x_3`$，第三秒的观测仍可能改变第一秒的估计。

<a name="fgo-4-9-1-3"></a>

### 4.9.1.3 把标量换成 EKF 已有的矩阵

设每个历元有一组状态 $`\mathbf x_k`$，观测与状态转移分别满足

```math
\begin{aligned}
\mathbf y_k&=\mathbf H_k\mathbf x_k+\boldsymbol\varepsilon_k,
&\boldsymbol\varepsilon_k&\sim\mathcal N(\mathbf0,\mathbf R_k),\\
\mathbf x_{k+1}&=\mathbf F_k\mathbf x_k+\mathbf d_k+\mathbf w_k,
&\mathbf w_k&\sim\mathcal N(\mathbf0,\mathbf Q_k).
\end{aligned}
```

$`\mathbf d_k`$ 是已知输入，例如上面的 10 m。整理第二式得到 $`\mathbf d_k=-\mathbf F_k\mathbf x_k+\mathbf x_{k+1}-\mathbf w_k`$。噪声改变了符号，方差保持不变。

如果第一秒之前还存在独立先验 $`\mathbf x_1\sim\mathcal N(\mathbf m_0,\mathbf C_0)`$，将其排在最上面，

```math
\begin{bmatrix}
\mathbf m_0\\ \mathbf y_1\\ \mathbf y_2\\ \mathbf y_3\\ \mathbf d_1\\ \mathbf d_2
\end{bmatrix}
=\begin{bmatrix}
\mathbf I&0&0\\
\mathbf H_1&0&0\\
0&\mathbf H_2&0\\
0&0&\mathbf H_3\\
-\mathbf F_1&\mathbf I&0\\
0&-\mathbf F_2&\mathbf I
\end{bmatrix}
\begin{bmatrix}\mathbf x_1\\\mathbf x_2\\\mathbf x_3\end{bmatrix}
+\boldsymbol\eta.
```

若各组误差独立且协方差可逆，对应权阵为

```math
\mathbf W=\mathrm{diag}
(\mathbf C_0^{-1},\mathbf R_1^{-1},\mathbf R_2^{-1},
\mathbf R_3^{-1},\mathbf Q_1^{-1},\mathbf Q_2^{-1}).
```

| 原来滤波中的量 | 联合平差中放在哪里 | 对应的物理含义 |
|---|---|---|
| 初始估计和协方差 | 第一行及其权重 | 第一秒观测到来前已有的信息 |
| $`\mathbf H_k,\mathbf R_k`$ | 第 $`k`$ 组观测行及其权重 | 该历元的观测更支持哪些状态 |
| $`\mathbf F_k,\mathbf Q_k`$ | 相邻两列上的转移行及其权重 | 运动模型允许发生多大的偏离 |
| 严格不变的参数 | 同一列可供多个历元使用 | 例如连续弧段内的浮点模糊度 |

前面的标量例子没有额外先验，因此不加第一行。若输入已经是第一秒用完 $`\mathbf y_1`$ 后的后验，也应去掉 $`\mathbf y_1`$ 的原始观测行。否则同一秒的数据被计算两次。

<a name="fgo-4-9-1-3-1"></a>

#### 4.9.1.3.1 已经写好的 EKF 代码可以直接复制哪些量？

真实的 EKF 多数解的是改正数。以 $`\bar{\mathbf x}_k`$ 为近似值，写成 $`\mathbf x_k=\bar{\mathbf x}_k+\delta\mathbf x_k`$。若运动模型为 $`f_k`$，下面两组右端项必须跟着重新计算。

```math
\begin{aligned}
\mathbf y_k-h_k(\bar{\mathbf x}_k)
&\simeq\mathbf H_k\delta\mathbf x_k+\boldsymbol\varepsilon_k,\\
f_k(\bar{\mathbf x}_k)-\bar{\mathbf x}_{k+1}
&\simeq-\mathbf F_k\delta\mathbf x_k+\delta\mathbf x_{k+1}-\mathbf w_k.
\end{aligned}
```

第二行只有在下一历元近似值刚好等于预测值时，左边才为零。窗口迭代更新位置以后，这个条件通常已经不成立。若每轮只叠加 Jacobian，却一直把运动因子的右端项填零，就会改变原来的估计问题。

<a name="fgo-4-9-1-4"></a>

### 4.9.1.4 放回 PPP，哪些列应该共用？

静态 PPP 可以让一天的观测共享三列位置参数，每个历元各有钟差列，模糊度按连续弧段分列，ZWD 按选定的时间间隔设节点并用随机游走连接。这样的传统批处理平差本身就可以画成因子图。

动态 PPP 则把位置拆成逐历元参数。[第 4.2 章](FGO-02-Two-Epoch-PPP)的两条相位使用同一个 $`B`$，所以即使没有显式的位移观测，两个位置仍然能够互相影响。[第 4.6.2 节](FGO-06-IMU-Preintegration#fgo-4-6-2)的 PPP/IMU 在此基础上加入了运动约束，涉及姿态、速度、位置和零偏。

| 需要区分的概念 | 回答的问题 |
|---|---|
| 测量模型与运动模型 | 有哪些观测，误差怎样分布？ |
| 因子图 | 每一组局部方程涉及哪些待估参数？ |
| 滤波、固定滞后平滑、全区间平滑 | 使用截至什么时刻的信息，估计哪个时刻的状态？ |
| 稀疏 QR、Cholesky、递推消元 | 已经建立的线性问题怎样求解？ |

因此，“多历元 EKF”可以描述状态向量变长的直觉。更精确的说法取决于保留了哪些参数、何时消元，以及后来是否重新计算历史观测。下一节把同一个两历元问题分别交给联合平差与 KF，比较它们各自给出的当前解和历史解。

延伸阅读　[Factor Graphs and GTSAM](https://gtsam.org/tutorials/intro.html) 中的变量、因子与初值。

---

<a name="fgo-4-9-2"></a>

## 4.9.2 两历元联合平差怎样推回卡尔曼滤波？

[第 4.5.1.3 节](FGO-05-PPP-IMU-Example#fgo-4-5-1-3)留下了一个现象。两历元 FGO 算出的第二秒位置是 11.005 m，前向 KF 也给出 11.005 m。第一秒的结果却不同。这个巧合是否依赖于观测恰好是 0、12 和 10 m？

先沿用这三个数，把法方程中的第一列消去，再推广到任意维度。整个过程只改变求解顺序，观测、权重和先验保持不变。

<a name="fgo-4-9-2-1"></a>

### 4.9.2.1 只算第二秒，能不能少解一个位置？

取第一秒的位置后验 $`p_1=0`$ m、方差 $`1`$ m²。第二秒以前进 10 m 为预测，位移方差 $`0.01`$ m²。第二秒位置观测 12 m，方差 $`1`$ m²。第一秒的原始观测已经包含在这份后验中。

```math
J=p_1^2+100(p_2-p_1-10)^2+(12-p_2)^2.
```

对两个位置分别求导并除以 2，

```math
\begin{aligned}
p_1-100(p_2-p_1-10)&=0,\\
100(p_2-p_1-10)+p_2-12&=0.
\end{aligned}
```

把常数移到右边，

```math
\begin{bmatrix}101&-100\\-100&101\end{bmatrix}
\begin{bmatrix}p_1\\p_2\end{bmatrix}
=\begin{bmatrix}-1000\\1012\end{bmatrix}.
```

第一行给出 $`p_1=(100p_2-1000)/101`$。代入第二行，

```math
\left(101-\frac{100^2}{101}\right)p_2
=1012-\frac{100000}{101}.
```

再把第二秒观测贡献的权重 1 和右端项 12 单独拿出来，

```math
\underbrace{\left(\frac{100}{101}+1\right)}_{\text{总权重}}p_2
=\underbrace{\frac{100}{101}\times10}_{\text{预测贡献}}+12.
```

这里的 $`100/101`$ 恰好等于 $`1/(1+0.01)`$。第一秒位置的不确定性和这一秒的运动不确定性相加，正是 KF 时间更新给出的预测方差 1.01 m²。

最终得到

```math
\hat p_{2\mid2}=\frac{2212}{201}=11.004975\ \mathrm m,
\qquad C_{2\mid2}=\frac{101}{201}=0.502488\ \mathrm{m^2}.
```

下标 $`i\mid k`$ 表示使用截至第 $`k`$ 秒的数据估计第 $`i`$ 秒的状态。再把刚求出的第二秒位置代回第一行，

```math
\hat p_{1\mid2}=\frac{100\hat p_{2\mid2}-1000}{101}
=\frac{200}{201}=0.995025\ \mathrm m.
```

![消元、滤波与历史位置回代](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/PPP-and-Estimation/FGO/assets/fgo18.png)

第一秒实时输出的 $`\hat p_{1\mid1}=0`$ m 和第二秒回看得到的 $`\hat p_{1\mid2}=0.995025`$ m 都有明确含义。把两者放在一起比较时，使用的数据截至时刻相差一秒。

<a name="fgo-4-9-2-2"></a>

### 4.9.2.2 将数字替换成一般矩阵

用 $`\mathbf m_1,\mathbf C_1`$ 表示第一秒的后验均值和协方差。第二秒满足

```math
\mathbf x_2=\mathbf F\mathbf x_1+\mathbf d+\mathbf w,\quad
\mathbf y_2=\mathbf H\mathbf x_2+\boldsymbol\varepsilon.
```

假设先验误差、$`\mathbf w`$ 和 $`\boldsymbol\varepsilon`$ 相互独立且服从高斯分布，协方差分别为 $`\mathbf C_1,\mathbf Q,\mathbf R`$，此处均取正定。已知输入 $`\mathbf d`$ 保留下来，这样推导可以直接代回上面的 10 m。

```math
\begin{bmatrix}\mathbf m_1\\\mathbf d\\\mathbf y_2\end{bmatrix}
=\underbrace{\begin{bmatrix}
\mathbf I&0\\-\mathbf F&\mathbf I\\0&\mathbf H
\end{bmatrix}}_{\mathbf A}
\begin{bmatrix}\mathbf x_1\\\mathbf x_2\end{bmatrix}
+\boldsymbol\eta,\qquad
\mathbf W=\mathrm{diag}(\mathbf C_1^{-1},\mathbf Q^{-1},\mathbf R^{-1}).
```

先计算 $`\mathbf N=\mathbf A^T\mathbf W\mathbf A`$ 和 $`\mathbf u=\mathbf A^T\mathbf W\mathbf y_{\mathrm{stack}}`$。令 $`\mathbf M=\mathbf C_1^{-1}+\mathbf F^T\mathbf Q^{-1}\mathbf F`$，则

```math
\mathbf N=
\begin{bmatrix}
\mathbf M&-\mathbf F^T\mathbf Q^{-1}\\
-\mathbf Q^{-1}\mathbf F&\mathbf Q^{-1}+\mathbf H^T\mathbf R^{-1}\mathbf H
\end{bmatrix},
```

```math
\mathbf u=
\begin{bmatrix}
\mathbf C_1^{-1}\mathbf m_1-\mathbf F^T\mathbf Q^{-1}\mathbf d\\
\mathbf Q^{-1}\mathbf d+\mathbf H^T\mathbf R^{-1}\mathbf y_2
\end{bmatrix}.
```

例如标量情形中，$`\mathbf F=\mathbf H=1`$，$`\mathbf Q^{-1}=100`$，右端项第一行就是 $`0-100\times10=-1000`$。这个负号来自转移行里的 $`-\mathbf F`$。

<a name="fgo-4-9-2-3"></a>

### 4.9.2.3 消去第一秒，先看左边

沿用[第 4.7.2 节](FGO-07-Sliding-Window#fgo-4-7-2)的舒尔补，

```math
\begin{aligned}
\mathbf N_*&=\mathbf N_{22}-\mathbf N_{21}\mathbf M^{-1}\mathbf N_{12}\\
&=\mathbf Q^{-1}-\mathbf Q^{-1}\mathbf F\mathbf M^{-1}
\mathbf F^T\mathbf Q^{-1}+\mathbf H^T\mathbf R^{-1}\mathbf H.
\end{aligned}
```

令 $`\mathbf S=\mathbf F\mathbf C_1\mathbf F^T+\mathbf Q`$。由 Woodbury 公式，

```math
\mathbf S^{-1}
=\mathbf Q^{-1}-\mathbf Q^{-1}\mathbf F
(\mathbf C_1^{-1}+\mathbf F^T\mathbf Q^{-1}\mathbf F)^{-1}
\mathbf F^T\mathbf Q^{-1}.
```

所以 $`\mathbf N_*=\mathbf S^{-1}+\mathbf H^T\mathbf R^{-1}\mathbf H`$。前一项来自历史和运动模型，后一项来自新观测。这里的 $`\mathbf S`$ 表示预测协方差。

<a name="fgo-4-9-2-4"></a>

### 4.9.2.4 右端项怎样变成预测均值？

对右端项做相同的消元。把与 $`\mathbf d`$ 有关的项放在一起，

```math
\begin{aligned}
\mathbf u_*&=\mathbf u_2+\mathbf Q^{-1}\mathbf F\mathbf M^{-1}\mathbf u_1\\
&=\mathbf H^T\mathbf R^{-1}\mathbf y_2+\mathbf S^{-1}\mathbf d\\
&\quad+\mathbf Q^{-1}\mathbf F\mathbf M^{-1}\mathbf C_1^{-1}\mathbf m_1.
\end{aligned}
```

最后一项看起来还不像预测结果。先用 $`\mathbf C_1^{-1}=\mathbf M-\mathbf F^T\mathbf Q^{-1}\mathbf F`$，再提取最右边的 $`\mathbf F`$，

```math
\begin{aligned}
\mathbf Q^{-1}\mathbf F\mathbf M^{-1}\mathbf C_1^{-1}
&=\mathbf Q^{-1}\mathbf F-\mathbf Q^{-1}\mathbf F\mathbf M^{-1}
\mathbf F^T\mathbf Q^{-1}\mathbf F\\
&=\mathbf S^{-1}\mathbf F.
\end{aligned}
```

于是均值和协方差同时得到

```math
\begin{aligned}
\mathbf m_2^-&=\mathbf F\mathbf m_1+\mathbf d,
&\mathbf C_2^-&=\mathbf S,\\
\mathbf C_2^+&=(\mathbf S^{-1}+\mathbf H^T\mathbf R^{-1}\mathbf H)^{-1},\\
\mathbf m_2^+&=\mathbf C_2^+
(\mathbf S^{-1}\mathbf m_2^-+\mathbf H^T\mathbf R^{-1}\mathbf y_2).
\end{aligned}
```

这正是 KF 的信息形式。再利用[第 4.8.1.1 节](FGO-08-Implementation#fgo-4-8-1-1)的矩阵恒等式，就回到了熟悉的 Kalman Gain 表达式。

<a name="fgo-4-9-2-5"></a>

### 4.9.2.5 两个历元是等价成立的特殊门槛吗？

把第二秒更新后的 $`\mathbf m_2^+,\mathbf C_2^+`$ 作为第三秒的输入，上面各行可以原样重复。每次都精确保存保留变量的联合分布，递推到第 20 秒或第 1000 秒，最新状态的均值和边缘协方差仍与全批次的对应结果一致。

| 需要的结果 | 对应运算 | 比较对象 |
|---|---|---|
| 当前状态 $`\hat{\mathbf x}_{k\mid k}`$ | 消去旧状态，求解当前状态 | 前向 KF |
| 历史状态 $`\hat{\mathbf x}_{i\mid k}`$，$`i<k`$ | 保留相关变量或保留消元关系并回代 | 对应信息截止时刻的平滑器 |
| 当前协方差 | 求舒尔补的逆，或取完整协方差的当前块 | KF 后验协方差 |

特别容易混淆的是 $`\mathbf N_{22}^{-1}`$ 和 $`(\mathbf N^{-1})_{22}`$。标量例子中前者是 $`1/101`$，相当于把第一秒位置当成已知。后者是 $`101/201`$，包含第一秒的不确定性。只有后者适合和 KF 比较。

若 PPP 模糊度在弧段内严格不变，可让多条相位共用同一列。此时无需对零过程噪声求逆。消元时仍要保留该模糊度以及它与其他活动状态之间的相关性。

参考　[Kalman Filtering and Smoothing by Elimination](https://borglab.github.io/gtsam/kalmanfilteringandsmoothing/)。

---

<a name="fgo-4-9-3"></a>

## 4.9.3 状态增广怎样让第三秒的观测修改第一秒的位置？

上一节消去第一秒后，回代可以得到第一秒的平滑解。还有另一条路。在保留前两秒位置的基础上，把第三秒位置也加到状态向量里，仍然按原来的卡尔曼增益公式更新。这样做能否复现三历元联合平差？

为了让每一项都可以复算，这里继续使用[第 4.9.1 节](FGO-09-Multi-Epoch-Estimation#fgo-4-9-1)的三条位置观测 $`0,12,23`$ m，两个独立位移观测均为 10 m。每条位置观测方差为 1 m²，位移方差为 0.01 m²。

<a name="fgo-4-9-3-1"></a>

### 4.9.3.1 先把第二秒结束时的互协方差算出来

[第 4.9.2 节](FGO-09-Multi-Epoch-Estimation#fgo-4-9-2)的两历元法矩阵求逆得到

```math
\mathbf C_{12\mid2}
=\begin{bmatrix}101&-100\\-100&101\end{bmatrix}^{-1}
=\frac1{201}\begin{bmatrix}101&100\\100&101\end{bmatrix}.
```

这里下标 $`12\mid2`$ 表示前两秒位置组成的联合状态。单个分块另用 $`C_{ij}`$ 表示。两个位置的方差均为 $`101/201`$，互协方差为 $`100/201`$。

位移测得很准，绝对位置却没那么准。若第一秒位置整体向前平移一段，第二秒跟着向前平移，位移仍可能符合观测。两个位置的误差容易同向变化，这就是互协方差为正的物理解释。

<a name="fgo-4-9-3-2"></a>

### 4.9.3.2 第三秒的预测怎样加入旧状态？

已知 $`p_3=p_2+10+w`$，新增噪声方差为 0.01 m²，独立于前两秒的估计误差。保留原来的两行，再复制第二行生成新状态，

```math
\mathbf T=
\begin{bmatrix}1&0\\0&1\\0&1\end{bmatrix},\qquad
\mathbf m^-=\mathbf T\begin{bmatrix}0.995025\\11.004975\end{bmatrix}
+\begin{bmatrix}0\\0\\10\end{bmatrix}
\approx\begin{bmatrix}0.995025\\11.004975\\21.004975\end{bmatrix}.
```

协方差传播采用同一个矩阵。只有第三行新增了运动噪声。

```math
\begin{aligned}
\mathbf C^-&=\mathbf T\mathbf C_{12\mid2}\mathbf T^T+
\mathrm{diag}(0,0,0.01)\\
&\approx\begin{bmatrix}
0.502488&0.497512&0.497512\\
0.497512&0.502488&0.502488\\
0.497512&0.502488&0.512488
\end{bmatrix}.
\end{aligned}
```

右上角的 $`0.497512`$ 可以直接解释。由于 $`p_3`$ 从 $`p_2`$ 预测而来，第一秒与第三秒的互协方差继承了第一秒与第二秒的互协方差。若只把三份方差沿对角线摆好，这条信息就丢了。

<a name="fgo-4-9-3-3"></a>

### 4.9.3.3 第三秒的 H 只有最后一列非零

新观测为 $`y_3=23`$ m，设计行是 $`\mathbf H_{\mathrm{aug}}=[0,0,1]`$。按标准增益公式，

```math
\begin{aligned}
\boldsymbol\nu_3&=23-21.004975=1.995025\ \mathrm m,\\
\mathbf K&=\mathbf C^-\mathbf H_{\mathrm{aug}}^T
(\mathbf H_{\mathrm{aug}}\mathbf C^-\mathbf H_{\mathrm{aug}}^T+1)^{-1}\\
&=\frac1{C^-_{33}+1}
\begin{bmatrix}C^-_{13}\\C^-_{23}\\C^-_{33}\end{bmatrix}
\approx\begin{bmatrix}0.328937\\0.332226\\0.338838\end{bmatrix}.
\end{aligned}
```

现在分别用三个增益乘同一个新息，再加回原来的位置。

| 被更新的位置 | 第三秒观测到来前 / m | 增益 | 位置改正 / m | 更新后 / m |
|---|---:|---:|---:|---:|
| 第一秒 | 0.995025 | 0.328937 | 0.656237 | 1.651261 |
| 第二秒 | 11.004975 | 0.332226 | 0.662799 | 11.667774 |
| 第三秒 | 21.004975 | 0.338838 | 0.675989 | 21.680964 |

表中每列独立取舍小数。第三秒的观测虽然没有直接测量第一秒，却让第一秒位置增加了约 0.656 m。这个改正量来自 $`C^-_{13}`$。

对于向量状态，只需把每个系数换成矩阵块。若新观测只读第三秒状态，则

```math
\mathbf K_i=\mathbf C^-_{i3}\mathbf H_3^T
(\mathbf H_3\mathbf C^-_{33}\mathbf H_3^T+\mathbf R_3)^{-1}.
```

增广 KF 可以这样实现固定滞后平滑。对于非线性模型，增广 EKF 也能更新保留的旧状态，但仅更新状态均值和协方差并不会自动重新计算旧观测的 Jacobian。

<a name="fgo-4-9-3-4"></a>

### 4.9.3.4 为什么信息矩阵有零，协方差却没有？

将[第 4.9.1 节](FGO-09-Multi-Epoch-Estimation#fgo-4-9-1)的五行矩阵直接做加权最小二乘，得到

```math
\mathbf N=\begin{bmatrix}
101&-100&0\\-100&201&-100\\0&-100&101
\end{bmatrix},\qquad
\mathbf u=\begin{bmatrix}-1000\\12\\1023\end{bmatrix}.
```

解 $`\mathbf N\hat{\mathbf X}=\mathbf u`$ 得到 $`[1.651261,11.667774,21.680964]^T`$ m，与增广 KF 的三行结果相同。再求协方差，

```math
\mathbf C^+=\mathbf N^{-1}\approx
\begin{bmatrix}
0.338838&0.332226&0.328937\\
0.332226&0.335548&0.332226\\
0.328937&0.332226&0.338838
\end{bmatrix}.
```

![同一组三历元观测产生的信息矩阵和协方差矩阵](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/PPP-and-Estimation/FGO/assets/fgo19.png)

$`\mathbf N`$ 的右上角为零，表示在这条高斯链中，给定第二秒位置后，第一秒和第三秒条件独立。$`\mathbf C^+`$ 的右上角却是 $`0.328937`$ m²，因为第二秒位置本身也不确定。这两个结论可以同时成立。

只要每个运动因子连接相邻两秒，每个观测因子只连接当前一秒，信息矩阵就具有分块三对角结构。实际 PPP 又加入共享模糊度、钟差和大气参数。消元还可能产生新的非零块，因此实际矩阵不一定只有三条带。

<a name="fgo-4-9-3-5"></a>

### 4.9.3.5 为什么还要保留图结构？

设 20 个历元，每个历元 15 个独立状态，再加 20 个共享模糊度，状态总维数为 $`20\times15+20=320`$。增广协方差若按完整方阵存储，有 102400 个元素。一个相位因子只需要访问本秒少数状态和对应弧段的模糊度。

稀疏求解器可以只装配相关列，也可以直接分解白化后的 Jacobian。若过早消去某个共享模糊度，所有观测过它的位置可能在消元后彼此相连。保留图结构有助于选择消元顺序，控制新增非零块。实际开销还取决于窗口长度、共享变量、重线性化频率及需要输出哪些协方差块。

参考　[Fixed-lag smoothing 的状态增广写法](https://web.cecs.pdx.edu/~ericwan/uploads/1/0/3/3/10336512/ece539_kalman.pdf#page=48) · [Factor Graphs for Robot Perception](https://www.cs.cmu.edu/~kaess/pub/Dellaert17fnt.pdf)。

---

[上一篇 4.8](FGO-08-Implementation) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.10](FGO-10-Relinearization-and-Experiments)
