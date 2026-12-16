# LAMBDA 完整算例

[AR 学习路线](AR)

手算从置换、Gauss 变换到反变换的全过程，并对照四种搜索策略的检验次数。

<a name="chapter-08"></a>

## 08　LAMBDA 完整数值算例：Reduction 到 Search

### 8.1 初始条件与第一次 LDL 分解

从原始协方差和 $`Z_0=I`$ 出发，依次执行置换、整数 Gauss 变换和再次置换。

```math
\hat{\boldsymbol a}=\begin{bmatrix}2.1\\21.2\end{bmatrix},\quad Q_a=\begin{bmatrix}1&10\\10&100.04\end{bmatrix},\quad Z_0=I_2
```

```math
L_0=\begin{bmatrix}1&0\\10/100.04&1\end{bmatrix},\quad D_0=\begin{bmatrix}0.04/100.04&0\\0&100.04\end{bmatrix}
```

第一次尝试 IGT：$`\mu=\mathrm{round}(0.099960016)=0`$，因此不需要变换。虽然原始相关系数极高，$`L`$ 中对应的非对角元素却很小，这说明不能单纯根据相关系数或某个 $`L`$ 元素判断搜索效率。

### 8.2 第一次 Permutation

```math
\begin{aligned}\delta&=\frac{0.04}{100.04}+\left(\frac{10}{100.04}\right)^2(100.04)\\&=1\lt 100.04\end{aligned}
```

执行交换，累计 $`Z=P`$。此时变换后的浮点向量及协方差为：

```math
P=\begin{bmatrix}0&1\\1&0\end{bmatrix},\quad \hat{\boldsymbol z}^{(1)}=\begin{bmatrix}21.2\\2.1\end{bmatrix},\quad Q_1=\begin{bmatrix}100.04&10\\10&1\end{bmatrix}
```

用[第 7 章](AR-LAMBDA-Reduction)的相邻置换公式更新分解。

```math
\begin{aligned}d'_2&=1\\d'_1&=\frac{(0.04/100.04)(100.04)}{1}=0.04\\l'_{21}&=\frac{(10/100.04)(100.04)}{1}=10\end{aligned}
```

```math
L_1=\begin{bmatrix}1&0\\10&1\end{bmatrix},\quad D_1=\begin{bmatrix}0.04&0\\0&1\end{bmatrix},\quad Z_1=P
```

第一层搜索方差已从 100.04 降为 1，同时 $`L`$ 的非对角元素从 0.09996 变为 10，为下一步 IGT 创造条件。

### 8.3 执行整数 Gauss 变换

```math
\mu=\mathrm{round}(10)=10,\qquad G=\begin{bmatrix}1&0\\-10&1\end{bmatrix}
```

```math
L_2=L_1G=\begin{bmatrix}1&0\\10&1\end{bmatrix}\begin{bmatrix}1&0\\-10&1\end{bmatrix}=I_2
```

```math
Z_2=Z_1G=PG=\begin{bmatrix}-10&1\\1&0\end{bmatrix}
```

```math
\hat{\boldsymbol z}^{(2)}=Z_2^T\hat{\boldsymbol a}=\begin{bmatrix}0.2\\2.1\end{bmatrix},\qquad Q_2=D_2=\begin{bmatrix}0.04&0\\0&1\end{bmatrix}
```

已经完全去相关，但此时最后一个参数的方差仍为 1。为了先搜索更小方差的参数，需要继续置换。

### 8.4 第二次 Permutation 及停止条件

```math
\delta=0.04+0^2\times1=0.04\lt 1
```

```math
Z_3=Z_2P=PGP=\begin{bmatrix}1&-10\\0&1\end{bmatrix}
```

```math
L_3=I_2,\quad D_3=Q_z=\begin{bmatrix}1&0\\0&0.04\end{bmatrix}
```

此时 $`\mu=0`$，不需要 Gauss；$`\delta=1\gt0.04`$，不需要置换，Reduction 结束。最终累计矩阵及反变换为：

```math
\boxed{Z=PGP=\begin{bmatrix}1&-10\\0&1\end{bmatrix}},\quad Z^T=\begin{bmatrix}1&0\\-10&1\end{bmatrix},\quad Z^{-T}=\begin{bmatrix}1&0\\10&1\end{bmatrix}
```

```math
\hat{\boldsymbol z}=\begin{bmatrix}2.1\\0.2\end{bmatrix},\qquad \det Z=1
```

| 步骤 | 累计 $`Z`$（按行） | $`l_{21}`$ | $`d_1`$ | $`d_2`$（第一层） |
| --- | --- | --- | --- | --- |
| 初始化 | [1,0;0,1] | 0.099960016 | 0.000399840064 | 100.04 |
| 置换 | [0,1;1,0] | 10 | 0.04 | 1 |
| IGT | [−10,1;1,0] | 0 | 0.04 | 1 |
| 再置换 | [1,−10;0,1] | 0 | 1 | 0.04 |

![主算例的四个约化阶段](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/assets/ar/figure_14.png)

*图 14 · 主算例四个约化阶段。各面板按各自坐标范围显示，便于观察；同一 $`C`$ 下理论面积不变。*

### 8.5 变换空间中的完整搜索过程

人为固定 $`C=4`$，按由近及远的顺序搜索。第一层 $`z_2`$ 的浮点值为 0.2，最近整数为 0，产生距离 1。第二层 $`z_1`$ 的浮点值为 2.1，按距离递增尝试 2、3、1、4。

| $`z_2`$ | $`z_1`$ | 第一层距离 | 完整 $`R`$ | 决策 |
| --- | --- | --- | --- | --- |
| 0 | 2 | 1 | 1.01 | 保留 |
| 0 | 3 | 1 | 1.81 | 保留 |
| 0 | 1 | 1 | 2.21 | 保留 |
| 0 | 4 | 1 | 4.61 | 剪枝、回溯 |
| 1 | — | 16 | — | 第一层越界，搜索结束 |

因为 $`z_1=4`$ 已经是下一个最近整数且越界，不需要继续尝试 $`z_1=0`$、$`z_1=5`$ 等。回溯至第一层，$`z_2=1`$ 产生 $`16\gt4`$，后续更远的 $`z_2`$ 都不满足界限。最终保留三个完整整数向量。

![约化后从外层到叶层的搜索树](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/assets/ar/figure_15.png)

*图 15 · 固定 $`C=4`$ 的搜索树：第一层 2 次检验（含越界），第二层 4 次完整向量检验，保留 3 个候选。*

反变换：

```math
\check{\boldsymbol a}=Z^{-T}\check{\boldsymbol z}=\begin{bmatrix}1&0\\10&1\end{bmatrix}\check{\boldsymbol z}
```

| 排名 | $`z`$ | 原整数 $`a`$ | $`R`$ |
| --- | --- | --- | --- |
| 1 | (2,0) | (2,20) | 1.01 |
| 2 | (3,0) | (3,30) | 1.81 |
| 3 | (1,0) | (1,10) | 2.21 |

### 8.6 四种搜索策略的检验次数

固定 $`C=4`$，逐层搜索按由近及远试探，首次越界后停止当前层。表中四种方法都保留范围内的全部整数向量。[Python 实验](AR-RTKLIB) 可复现这些计数。

| 指标 | 暴力枚举 | 条件搜索先 $`a_2`$ | 条件搜索先 $`a_1`$ | 约化后先 $`z_2`$ |
| --- | --- | --- | --- | --- |
| 外层范围内整数 | — | 40 | 4 | 1 |
| 外层检验次数（含越界） | — | 41 | 5 | 2 |
| 内层首次试探 | — | 40 | 4 | 1 |
| 内层后续试探（含越界） | — | 3 | 3 | 3 |
| **完整向量距离检验次数** | **160** | **43** | **7** | **4** |
| 有效完整整数向量 | 3 | 3 | 3 | 3 |
| 分层距离检验总次数 | — | 84 | 12 | 6 |
| 最优整数解 | (2,20) | (2,20) | (2,20) | (2,20) |
| 最小 $`R`$ | 1.01 | 1.01 | 1.01 | 1.01 |
| 次优 $`R`$ | 1.81 | 1.81 | 1.81 | 1.81 |

![四种搜索策略的完整距离检验次数](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/assets/ar/figure_16.png)

*图 16 · 固定上界与最近整数优先策略下的完整向量距离检验数（含首次越界）。不代表实测运行时间。*

为什么 $`43=40+3`$？40 个外层范围内的分支均需要一次最近整数试探，其中 37 个立刻失败；另外 3 个成功分支各需要再试一个最近整数来确认其越界。相同理由，先 $`a_1`$ 是 $`4+3=7`$；去相关后第一层只有一个有效分支，内层依次试 4 个整数。分层检验总数则还包括第一层的越界检查。暴力枚举的矩阵计算与逐层的标量距离更新不是等成本，以上不是实际程序耗时；也未计入分解、Gauss 变换和置换的成本。

若使用直接区间枚举法，四种方法的叶节点计数可以不同（条件搜索只生成 3 个有效完整整数向量，但仍然检查外层区间）。若动态收缩 $`C`$、只返回 $`m=2`$，则计数同样会改变。不能用这张教学表直接断言实际程序的加速倍数。

另外，若希望返回最优和次优两个候选，$`C`$ 必须至少达到次优距离。主算例的三个有效点距离分别为 1.01、1.81、2.21，所以 $`C=1.5`$ 只包含一个候选，$`C=2`$ 包含两个，$`C=4`$ 包含三个。$`C`$ 太小不能计算 Ratio，并不是模糊度不能固定，而是当前固定搜索区域没有包含足够候选。

---

[AR 学习路线](AR) · [上篇 · LAMBDA 整数约化](AR-LAMBDA-Reduction) · [下篇 · 模糊度检验与位置更新](AR-Validation)
