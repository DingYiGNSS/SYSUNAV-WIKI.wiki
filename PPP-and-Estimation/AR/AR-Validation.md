# 模糊度检验与位置更新

[AR 学习路线](AR)

我从最佳两组候选的距离算起，整理 Ratio、GLR 和 VSD，再推到 PAR、BIE 和固定解的位置更新。

<a name="chapter-09"></a>

## 09　模糊度检验：Ratio、GLR 与 VSD

### 9.1 整数搜索与验证的区别

ILS/LAMBDA 给出最优候选向量，但不能保证它是真实整数。设最优与次优距离为 $`R_1`$、$`R_2`$，并且 $`R_1\gt0`$：

```math
r=\frac{R_2}{R_1}\ge1
```

传统 Ratio Test 使用固定阈值，比如 $`r\ge 3`$。若 $`R_1=0`$，实际实现需处理除零、并列候选或数值误差。主算例中：

```math
r=\frac{1.81}{1.01}=1.792079\ldots\lt 3
```

因此即使整数搜索准确找到了 (2,20)，也不会通过阈值为 $`r\ge 3`$ 的 Ratio Test。次优解与最优解过于接近，意味着相对区分度不足。Difference Test 则使用 $`R_2-R_1`$；它和 Ratio 的协方差尺度特性不同。

### 9.2 维度自适应的 GLR 与 VSD

假设真实协方差是形式协方差的未知正标量倍数，即 $`Q_{\mathrm{true}}=kQ`$。给定候选 $`\boldsymbol a`$，高斯对数似然可写为

```math
\ell(k;\boldsymbol a)=-\frac{n}{2}\ln k-\frac{R(\boldsymbol a)}{2k}+\mathrm{const}
```

分别估计两个候选的协方差尺度，极大似然估计为 $`\hat k_i=R_i/n`$（$`R_i\gt0`$）。代入后，二倍剖面对数似然差给出 GLR 统计量：

```math
\hat k_i=R_i/n,\qquad T_{\mathrm{GLR}}=2[\ell(\hat k_1;\boldsymbol a_1)-\ell(\hat k_2;\boldsymbol a_2)]=n\ln r
```

如果使用最优候选的尺度估计 $`\hat k_1`$ 对距离差进行归一化，则得到 VSD：

```math
T_{\mathrm{VSD}}=\frac{R_2-R_1}{R_1/n}=n(r-1)
```

接受规则及其等价 Ratio 阈值为：

```math
\begin{aligned}T_{\mathrm{GLR}}\ge c_1&\quad\Longleftrightarrow\quad r\ge\exp(c_1/n)\\T_{\mathrm{VSD}}\ge c_2&\quad\Longleftrightarrow\quad r\ge1+c_2/n\end{aligned}
```

当 $`n`$ 增加时，等效 Ratio 阈值下降。这里 $`n`$ 是模糊度维度，而不是候选向量数 $`m`$。候选解经过数据依赖的 ILS 排序，GLR/VSD 的分布无法直接用通常的卡方或 F 分布描述，阈值须按采用的模型与数据标定。若协方差形状失配而非单纯尺度错误，这两种方法也不能自动消除其影响。

```math
\ln r\approx r-1\qquad (r\approx1)
```

当 $`r`$ 接近 1 时，两个统计量的数值接近。选择阈值前，需先明确标定目标，例如控制错误接受率，或优化固定后的位置误差。

### 9.3 协方差整体缩放下的 Ratio 不变性

若 $`Q^{\prime}=kQ`$，$`k\gt0`$：

```math
R'(\boldsymbol a)=\Delta\boldsymbol a^T(kQ)^{-1}\Delta\boldsymbol a=\frac{R(\boldsymbol a)}{k}
```

```math
r'=\frac{R_2/k}{R_1/k}=r,\qquad R'_2-R'_1=\frac{R_2-R_1}{k}
```

所以精确 ILS 排序、Ratio、GLR 和 VSD 均不变；Difference Test 的数值会变化。若仍采用同一个固定 $`C`$，搜索椭球包含的整数点可能变化；若要求返回固定 $`m`$ 个最优候选并动态调整上界，理论候选排序不变。

进一步，经典约化的 $`Q=L^{\mathsf T}DL`$ 在缩放后变为 $`Q^{\prime}=L^{\mathsf T}(kD)L`$。$`L`$ 不变，Gauss 系数 $`\mu`$ 不变；置换判断 $`\delta\lt d_{j+1}`$ 的两边同乘 $`k`$，判断不变。因此精确计算、同样规则下 $`Z`$ 也不变。然而实际 RTKLIB 使用绝对容差 $`10^{-6}`$，极端缩放或有限精度可能改变迭代行为。

### 9.4 Correctness-tuned 与 Position-tuned 的阈值优化目标

可根据整数正确性或定位误差标定阈值。错误接受率 FAR 指错误候选中被接受的比例，错误拒绝率 FRR 指正确候选中被拒绝的比例。

```math
BA=1-\frac{\mathrm{FAR}+\mathrm{FRR}}{2}
```

以 BA 最大为目标标定时，对错误候选更谨慎；以平均 3D 定位误差最小为目标时，常常会得到更宽松的阈值。原因是正确候选被拒绝会损失固定带来的精度增益，而某些仅有少量整数错误的固定解仍可能比未收敛的浮点解更准确。但真实车载环境的错误固定可能造成分米级甚至更大误差，因此不能只凭平均误差评价可靠性。FFRT（Fixed Failure-Rate Ratio Test）根据随机模型和目标失败率确定验收阈值。[FFRT 参考](https://doi.org/10.3390/s16070945)

<a name="chapter-10"></a>

## 10　PAR、BIE 与固定后位置更新

### 10.1 Partial Ambiguity Resolution（PAR）

PAR 选取参与固定的模糊度子集，再用 LAMBDA 求解该子集的 ILS 问题。

例如一共有 10 个模糊度，3 个观测弧段较短或方差较大，可以先选择较可靠的 7 个模糊度，使用对应子向量及子协方差进行搜索。如果检验失败，再按照既定策略缩小子集。可使用高度角、弧长、条件方差、理论成功率、Ratio 等选择依据。PAR 也可以在经过合法整数变换的空间中选择整数线性组合，不局限于剔除原始卫星。

![选择部分模糊度参与固定](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/PPP-and-Estimation/assets/ar/figure_17.png)

*图 17 · PAR 教学示意：先选择较可靠的 7 个模糊度，再进行整数搜索；实际子集选择依据不止单个方差。*

需要注意：从已过度乐观的形式协方差计算的理论成功率可能也过度乐观。并且反复尝试不同子集会影响总体错误固定风险，不能简单把每次检验的名义风险视作整个过程的风险。被保留的浮点参数也可通过互协方差受到整数约束的更新。

### 10.2 Best Integer Equivariant（BIE）

BIE 与仅输出一个 ILS 最优整数向量不同。在高斯模型下，可以通过对整数格上的候选加权来理解：

```math
\hat{\boldsymbol a}_{\mathrm{BIE}}=\frac{\sum_{\boldsymbol a_i\in\mathbb Z^n}\boldsymbol a_i\exp(-R_i/2)}{\sum_{\boldsymbol a_i\in\mathbb Z^n}\exp(-R_i/2)}
```

实际通常使用有限候选集进行近似，权重归一化后求加权平均。为避免数值下溢，可以等价地使用 $`\exp[-(R_i-R_1)/2]`$ 计算权重。输出不一定是整数。

用[第 2 章](AR-Integer-Estimation)的假设距离 $`R=[1.5,4.2,5.8,7.3,8.5]`$ 比较截断的影响。表中分别保留 2、3、5 个候选，再归一化权重。

| 候选排名 | $`R`$ | $`m=2`$ | $`m=3`$ | $`m=5`$ |
| --- | --- | --- | --- | --- |
| 1 | 1.5 | 79.41% | 72.69% | 68.45% |
| 2 | 4.2 | 20.59% | 18.84% | 17.74% |
| 3 | 5.8 | — | 8.47% | 7.97% |
| 4 | 7.3 | — | — | 3.77% |
| 5 | 8.5 | — | — | 2.07% |

若协方差在各方向上都按同一比例缩小，距离会整体放大。对固定候选集，当最优距离唯一且缩放足够强时，最优候选的权重趋近 1。

### 10.3 固定模糊度后的坐标更新

假设位置与模糊度的联合浮点估计和协方差为：

```math
\begin{bmatrix}\hat{\boldsymbol x}\\\hat{\boldsymbol a}\end{bmatrix},\qquad Q=\begin{bmatrix}Q_{xx}&Q_{xa}\\Q_{ax}&Q_{aa}\end{bmatrix}
```

接受整数候选 $`\check{\boldsymbol a}`$ 后，利用 [条件估计](AR-Conditional-Search) 更新位置及相关状态。

```math
\boxed{\check{\boldsymbol x}=\hat{\boldsymbol x}+Q_{xa}Q_{aa}^{-1}(\check{\boldsymbol a}-\hat{\boldsymbol a})}
```

```math
Q_{\check x}=Q_{xx}-Q_{xa}Q_{aa}^{-1}Q_{ax}
```

对于 PAR，只将 $`Q_{aa}`$ 与 $`Q_{xa}`$ 替换为固定子集对应的协方差块（其他未固定状态也可一起更新）。在随机模型正确、约束正确的理想情形下，固定解的理论协方差降低；但单次实际误差并不保证减小。

<a name="104-为什么错误固定有时仍能提高定位精度"></a>

### 10.4 错误固定仍可能改善定位的条件

令 $`K_a=Q_{xa}Q_{aa}^{-1}`$，整数候选相对于真实整数的偏差记为 $`\delta\boldsymbol a`$。错误固定解相对于正确固定解的位置差如下。

```math
\boxed{\delta\boldsymbol x=K_a\delta\boldsymbol a}
```

如果只有第 $`i`$ 个模糊度偏差一周，位置偏差由 $`K_a`$ 的第 $`i`$ 列决定。可见错误整数数量、错误周数、卫星几何、互协方差和不同误差的抵消都会影响最终位置。不能仅根据“有一个错误模糊度”就推断实际位置偏差一定很大或很小。

令 $`\boldsymbol e_f`$ 为浮点位置误差，$`\boldsymbol d`$ 为固定引起的位置变化，则固定后的误差为 $`\boldsymbol e_f+\boldsymbol d`$。下式给出固定前后误差平方范数的变化。

```math
\|\boldsymbol e_f+\boldsymbol d\|^2-\|\boldsymbol e_f\|^2=2\boldsymbol e_f^T\boldsymbol d+\|\boldsymbol d\|^2
```

如果更新方向恰好抵消部分浮点误差，错误固定也可能使位置改善。反过来，即使整数完全正确，某次浮点解恰好更接近真值时，固定解的实际误差也可能稍大。理论方差降低不等于每次实现的误差降低；时间相关多路径等未建模误差还可能改变误差分配。

因此，科研评价应同时考虑 Mean、RMS、P95/P99、严重误差发生概率、固定失败风险和收敛性能。可定义位置域理想检验（仅用于离线评价）：若固定解优于浮点解则接受，否则拒绝，用来对比整数正确性理想检验。不能在实时处理中直接使用未知的真实误差作为输入。

---

[AR 学习路线](AR) · [上篇 · LAMBDA 完整算例](AR-LAMBDA-Example) · [下篇 · RTKLIB 源码与复现实验](AR-RTKLIB)
