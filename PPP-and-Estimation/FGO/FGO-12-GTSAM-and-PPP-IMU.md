# 4.12 从 Eigen 自编平差到 GTSAM 的 PPP 与 PPP/IMU 实现

[上一篇 4.11　滑动窗口、iSAM 与 iSAM2](FGO-11-iSAM-and-iSAM2)　·　[第 4 章 因子图优化](FGO-Home)

GTSAM 的全称是 Georgia Tech Smoothing and Mapping。它将变量、因子、噪声模型和求解算法组织在一个 C++ 库中。

如果已有一套完整的 PPP 或 PPP/IMU 程序，几何距离、卫星钟差、OSB、观测残差和设计矩阵都能自行计算，为什么还需要 GTSAM？从一段最简单的 Eigen 程序开始，可以逐项区分哪些工作已经完成，哪些工作会随着窗口和传感器数量增加而变得复杂。

## 4.12.1 一个基本的 FGO 需要多少代码？

对一条观测 $`\mathbf y_i=h_i(\mathbf X_i)+\boldsymbol\varepsilon_i`$，定义

```math
\boldsymbol\ell_i=\mathbf y_i-h_i(\bar{\mathbf X}_i),\qquad
\mathbf H_i=\left.\frac{\partial h_i}{\partial\mathbf X_i}\right|_{\bar{\mathbf X}_i}.
```

以下沿用协方差加权记号 $`\|\mathbf v\|_{\boldsymbol\Sigma}^2=\mathbf v^T\boldsymbol\Sigma^{-1}\mathbf v`$。在第 $`j`$ 轮，高斯牛顿法求解

```math
\delta\mathbf X=\arg\min_{\delta\mathbf X}
\sum_i\|\boldsymbol\ell_i-\mathbf H_i\delta\mathbf X_i\|_{\boldsymbol\Sigma_i}^2.
```

在各组噪声独立、权阵 $`\mathbf W`$ 已知且法矩阵满秩的前提下，组装全局矩阵以后，核心流程可以写成下面几行。文中的 C++ 片段说明接口和计算顺序，GNSS 因子、误差状态、数据读取及异常处理由具体程序提供。

```cpp
for (int iter = 0; iter < maxIter; ++iter) {
    buildDesignMatrix(H);
    buildResidualVector(l);
    buildWeightMatrix(W);

    Eigen::MatrixXd N = H.transpose() * W * H;
    Eigen::VectorXd u = H.transpose() * W * l;

    Eigen::LDLT<Eigen::MatrixXd> solver(N);
    if (solver.info() != Eigen::Success || !solver.isPositive())
        throw std::runtime_error("Normal matrix factorization failed");

    Eigen::VectorXd dx = solver.solve(u);
    if (!dx.allFinite())
        throw std::runtime_error("Non-finite increment");

    updateState(dx);
    if (convergedByStateBlock(dx)) break;
}
```

这段程序已经给出一个基本的批量求解流程。位置、钟差、模糊度等欧氏变量可以直接加改正数，姿态要按约定的旋转扰动更新。矩阵分解成功也不能证明模型一定可观，工程实现仍要检查秩、参数尺度、条件数和异常观测。

真正耗费开发时间的往往是 `buildDesignMatrix` 和 `updateState` 背后的处理。第 7 秒出现周跳以后，哪一条相位连接哪个模糊度？窗口左端移出一个状态以后，原来的先验还应填到哪几列？一段 IMU 的协方差是否已经包含零偏噪声？每个问题都会直接改变最终估计。

## 4.12.2 一条 G03 载波从原始观测到矩阵的全过程

设卫星轨道、钟差和其他已知改正已经处理，信号与偏差基准一致。取 GPS G03 的 L1 载波，以米为单位，接收机钟差也用米。令 $`a`$ 为连续跟踪弧段编号，简化观测函数为

```math
h_{k,1}^{03}=\rho_k^{03}+b_k+m_k^{03}Z_k-I_k^{03}+B_{1,a}^{03}.
```

在一次线性化内固定映射函数，$`\mathbf e`$ 为从接收机指向卫星的单位向量。若局部变量排列为 $`[\mathbf p_k,b_k,Z_k,I_k^{03},B_{1,a}^{03}]`$，则

```math
\mathbf H_L=[-\mathbf e^T,\ 1,\ m_k^{03},\ -1,\ 1].
```

一条观测只涉及 7 个标量参数。假设窗口已有 5000 个标量未知量，另外 4993 个系数都是零。这个数字针对当前简化的天线位置模型。若用 IMU 位姿和杆臂计算天线位置，还会涉及姿态偏导。多系统、多信号模型还可能增加其他偏差参数。

### 自行组装全局矩阵时

设 $`\mathbf E_i`$ 从全局改正向量中提取本条观测涉及的变量，即 $`\delta\mathbf X_i=\mathbf E_i\delta\mathbf X`$。那么这条观测往法方程中填入

```math
\Delta\mathbf N_i=\mathbf E_i^T\mathbf H_i^T\mathbf W_i\mathbf H_i\mathbf E_i,
\qquad
\Delta\mathbf u_i=\mathbf E_i^T\mathbf H_i^T\mathbf W_i\boldsymbol\ell_i.
```

实际代码通常用列号列表完成这个操作，无需显式创建 $`\mathbf E_i`$。如果卫星升落、周跳或窗口移动使列号发生变化，列号列表也要同步变化。

### 使用 GTSAM 时

每个变量具有持续有效的标识 Key。下面的标识是工程约定，具体编码由应用程序决定。

| 物理量 | 第 6 秒 | 第 7 秒，连续 | 第 7 秒，确认发生周跳 |
|---|---|---|---|
| 位置 | `pos(6)` | `pos(7)` | `pos(7)` |
| 钟差 | `clock(6)` | `clock(7)` | `clock(7)` |
| 对流层 | `zwd(6)` | `zwd(7)` | `zwd(7)` |
| G03 电离层 | `iono(6,G03)` | `iono(7,G03)` | `iono(7,G03)` |
| G03 L1 模糊度 | `amb(G03,L1,1)` | `amb(G03,L1,1)` | `amb(G03,L1,2)` |

确定 G03 L1 在第 7 秒已经开新弧段以后，第 6 秒的相位仍读取旧参数，第 7 秒及其后连续的相位读取新参数。若其他信号也同步失锁，应按信号状态单独判断。新模糊度刚建立不会自动使旧模糊度失效，窗口内更早的观测仍可能需要旧键。

```cpp
// 应用层先判断连续性，决定弧段编号。
const auto arc = arcs.select(satellite, signal, epoch, trackingStatus);
const gtsam::Key amb = ambiguityKey(satellite, signal, arc);

if (isNewKey(amb))
    newValues.insert(amb, initialFloatBiasMeters);

newFactors.emplace_shared<CarrierPhaseFactor>(
    positionKey(epoch), clockKey(epoch), zwdKey(epoch),
    ionosphereKey(epoch, satellite), amb,
    correctedPhaseMeters, satellitePosition, noiseModel);
```

这里的 `CarrierPhaseFactor`、`arcs.select` 和各类 GNSS 键函数是自定义接口。GTSAM 根据因子声明的键确定局部偏导应该放到哪几个块、怎样重排并求解。应用程序仍负责物理模型、Key 的唯一性和弧段归属。

### 两种代码中最容易混淆的符号

原 PPP 平差若采用 $`\boldsymbol\ell=\mathbf y-h`$，设计矩阵是观测函数的偏导 $`\mathbf H`$。在因子函数中若返回 $`\mathbf r=h-\mathbf y`$，残差偏导正好是 $`\mathbf H`$。若返回 $`\mathbf r=\mathbf y-h`$，则残差偏导为 $`-\mathbf H`$。两种定义都能得到相同的最小二乘改正量，但必须成对使用。

因子若已经绑定标准差为 $`\sigma`$ 的噪声模型，通常返回未白化的残差和 Jacobian，让噪声模型统一白化。若手工除以 $`\sigma`$ 后再绑定相同噪声模型，就会重复定权。这个错误足以让两套程序的结果明显不同。

参考 [GTSAM CustomFactor](https://borglab.github.io/gtsam/customfactor/) 对残差和逐个变量 Jacobian 块的定义。C++ 也可以继承适当的噪声模型因子类型实现专用因子。

## 4.12.3 稀疏矩阵为什么不能只看零元素数量？

5000 维的完整 double 法矩阵需要 $`5000^2\times8=200`$ MB。纯 Eigen 实现也可以使用 `SparseMatrix<double>`、`SimplicialLLT`、`SimplicialLDLT` 或 `SparseQR`。其中前两种稀疏分解用于合适的对称正定系统，SparseQR 可以直接处理白化后的设计矩阵。

在满列秩条件下，白化设计矩阵 $`\bar{\mathbf A}`$ 与法矩阵满足

```math
\kappa_2(\bar{\mathbf A}^T\bar{\mathbf A})=\kappa_2(\bar{\mathbf A})^2.
```

因此当伪距与载波权重差距大、参数尺度差异明显或存在弱可观方向时，直接 QR 与组成法方程后再分解的数值表现可能不同。精度诊断时需要同时检查模型基准和线性求解过程。

即使输入矩阵十分稀疏，消元过程中也可能出现大量原本为零的元素。这个现象称为填充（fill-in）。PPP 的共享模糊度提供了一个可以手算的例子。

## 4.12.4 五个位置和一个模糊度，先消谁更省计算？

设五个历元的位置是 $`x_1,\ldots,x_5`$，同一颗卫星的载波保持连续，共用一个 $`B`$。采用一维教学模型

```math
P_i=x_i+\varepsilon_{P_i},\qquad
L_i=x_i+B+\varepsilon_{L_i}.
```

每个历元的伪距权为 $`w_P=1`$，载波权为 $`w_L=10000`$。暂时没有 IMU 和相邻位置约束。把 $`B`$ 排在最后一列。

```mermaid
flowchart TB
    B(("共享 B")) --- F1["载波 1"] --- X1(("x₁"))
    B --- F2["载波 2"] --- X2(("x₂"))
    B --- F3["载波 3"] --- X3(("x₃"))
    B --- F4["载波 4"] --- X4(("x₄"))
    B --- F5["载波 5"] --- X5(("x₅"))
```

*图 4.12-1　五条载波共用同一列 B。每个位置另有一条伪距，图中省略。*

第 $`i`$ 个位置的对角元来自一条伪距和一条相位，等于 $`1+10000`$。位置与 $`B`$ 的交叉项只来自相位，等于 10000。$`B`$ 的对角元收到五条相位贡献，等于 50000。令 $`\mathbf1`$ 为五维全 1 列向量，

```math
\mathbf N=
\begin{bmatrix}
10001\mathbf I_5&10000\mathbf1\\
10000\mathbf1^T&50000
\end{bmatrix}.
```

### 顺序 A　先消去共享模糊度

利用舒尔补，剩余五个位置的信息矩阵为

```math
\begin{aligned}
\mathbf N_{X\mid\mathrm{elim}\, B}
&=10001\mathbf I_5-
(10000\mathbf1)\frac{1}{50000}(10000\mathbf1^T)\\
&=10001\mathbf I_5-2000\mathbf1\mathbf1^T\\
&=\begin{bmatrix}
8001&-2000&-2000&-2000&-2000\\
-2000&8001&-2000&-2000&-2000\\
-2000&-2000&8001&-2000&-2000\\
-2000&-2000&-2000&8001&-2000\\
-2000&-2000&-2000&-2000&8001
\end{bmatrix}.
\end{aligned}
```

原来的五个位置之间没有交叉项。消去 $`B`$ 后，五个位置两两相连，增加了 $`5\times4/2=10`$ 对非零交叉项。若一个共享变量连接 $`m`$ 个原本彼此独立的标量位置，最多会引入 $`m(m-1)/2`$ 对连接。

这个结果也可以从载波观测本身理解。消去共同的 $`B`$ 以后，相位差约束的就是位置之间的相对变化。共同模糊度承载的关系被转移到了各位置之间。

### 顺序 B　逐个消去位置，最后保留 B

每个 $`x_i`$ 只和 $`B`$ 直接相连。消去一个位置时，只需修改 $`B`$ 的对角元和右端项。五个位置全部消完以后，

```math
\begin{aligned}
N_{B\mid\mathrm{elim}\, X}
&=50000-5\frac{10000^2}{10001}\\
&=\frac{50000}{10001}\approx4.999500.
\end{aligned}
```

这也可从 $`L_i-P_i=B+\varepsilon_{L_i}-\varepsilon_{P_i}`$ 验证。每份模糊度估计的方差是 $`0.01^2+1^2=1.0001`$ m²，五份独立信息相加正好是 $`5/1.0001`$。

两条路线最后分别保留不同的变量。对各自消掉的变量再回代，完整状态解相同，分解时需要存储和计算的非零块却不同。

| 观察对象 | 先消 B | 先消各位置 |
|---|---|---|
| 第一步的邻居 | 5 个位置 | 只有 B |
| 新增的位置间连接 | 10 对 | 0 对 |
| 最后主要计算 | 一个 5 维稠密子系统 | 一个标量 B 加逐项回代 |
| 还原完整结果 | 回代 B | 回代各位置 |

### 用同一组 P 和 L 把两条路线算到底

取一组一维等效观测，单位为米。这里把每个未知位置看成沿观测方向的一个标量，已知项已经减去。

| 历元 | 伪距 P | 载波 L | L 减 P |
|---|---:|---:|---:|
| 1 | 0.10 | 2.31 | 2.21 |
| 2 | 10.80 | 12.32 | 1.52 |
| 3 | 20.20 | 22.33 | 2.13 |
| 4 | 29.90 | 32.32 | 2.42 |
| 5 | 39.60 | 42.31 | 2.71 |

先消位置时，五条 $`L_i-P_i`$ 等权，故 $`\hat B=10.99/5=2.198`$ m。再把它代入每个位置对应的法方程，

```math
\hat x_i=\frac{P_i+10000(L_i-\hat B)}{10001}.
```

例如，第 1 秒的载波扣掉模糊度后为 $`2.31-2.198=0.112`$ m，与伪距 0.10 m 加权平均后得到 0.111999 m。相位权很大，结果靠近 0.112 m。

先消 $`B`$ 时，原右端项为 $`\mathbf u_X=\mathbf P+10000\mathbf L`$ 与 $`u_B=10000\sum_i L_i`$。把右端项连同矩阵一起消元，得到

```math
\mathbf u_X'=\mathbf P+10000\mathbf L-\frac{10000}{50000}\mathbf1 u_B.
```

用前面的五阶稠密矩阵解出 $`\hat{\mathbf X}`$，再由 $`\hat B=(u_B-10000\sum_i\hat x_i)/50000`$ 回代。两条路线的结果为

```math
[\hat x_1,\hat x_2,\hat x_3,\hat x_4,\hat x_5,\hat B]
\approx[0.111999,10.122068,20.132007,30.121978,40.111949,2.198000]\ \mathrm{m}.
```

### 为什么这个结论不能直接推广到所有 PPP？

在真实 PPP 中，一个位置还连接多颗卫星、多条模糊度、钟差和大气参数。消去位置同样可能让多个模糊度相互连接。PPP/IMU 又增加前后时刻的导航状态。因而不能规定始终先消位置或始终先消模糊度。

变量排序的目标之一是减少这类新增连接。GTSAM 提供包括 COLAMD 在内的排序工具。Eigen 也有稀疏排序能力。使用 GTSAM 的便利在于变量连接、排序、消元和增量更新可以在同一框架内配合。数学上要区分临时的求解消元顺序和固定滞后平滑中永久移除旧状态的决策。

参考 [GTSAM Ordering](https://borglab.github.io/gtsam/ordering/) 与 [Marginals](https://borglab.github.io/gtsam/marginals/)。若后续还要做 PPP-AR，通常需要所选浮点模糊度的联合协方差及正确的基准变换，仅提取每个模糊度自身的方差会漏掉相关项。

## 4.12.5 从纯 PPP 扩展到 PPP/IMU 时，哪些工作量增长最快？

考虑 GNSS 1 Hz、IMU 100 Hz。每一秒用实际时间戳把两次 GNSS 更新之间的 IMU 数据归入一个区间，生成相对旋转、速度增量、位置增量及相应协方差。位姿和零偏进入联合优化以后，原有 PPP 程序还需要处理下列依赖。

1. 从 IMU 读数中去除零偏，并在一致的坐标系下完成姿态、速度和位置积分。
2. 传播预积分误差的协方差，保留位置、速度、姿态误差之间的相关性。
3. 计算预积分量对陀螺仪和加速度计零偏的偏导，估计改变后进行一阶修正。偏离过大时重新积分。
4. 根据旋转群的局部扰动定义处理 Exp、Log 和状态更新，保持两端位姿、速度及零偏 Jacobian 的符号一致。
5. 根据选用的预积分模型描述零偏的时间变化，并把 IMU 中心与 GNSS 天线通过杆臂联系起来。

| GTSAM 对象 | 承担的计算 | 应用层仍需确定的条件 |
|---|---|---|
| `Rot3`、`Pose3` | 三维旋转和位姿的组合、局部增量与更新 | 姿态方向、坐标系、扰动约定 |
| `NavState` | 姿态、位置和速度的导航状态运算 | 初始状态及其物理含义 |
| `imuBias::ConstantBias` | 表达单个状态中加速度计和陀螺仪零偏 | 零偏初值、随时间变化的模型 |
| `PreintegratedImuMeasurements` | 普通 IMU 预积分与不确定性传播 | 噪声参数、采样间隔、初始零偏 |
| `ImuFactor` | 连接两端位姿、速度和起始零偏 | 若零偏随历元变化，需另建适当的演化约束 |
| `PreintegratedCombinedMeasurements`、`CombinedImuFactor` | 联合建模运动与两端零偏及相关项 | 与联合噪声模型相配，避免重复添加同一份零偏随机游走信息 |

普通 `ImuFactor` 的运动残差为 9 维。`CombinedImuFactor` 的联合残差为 15 维。两者的噪声处理不同，不能仅根据维数互换。

例如令 $`\mathbf R_k`$ 从载体系旋转到局部导航系，$`\boldsymbol\ell^b`$ 从 IMU 指向 GNSS 天线。天线位置为

```math
\mathbf p_{\mathrm{ant}}^n=\mathbf p_{\mathrm{IMU}}^n+\mathbf R_k\boldsymbol\ell^b.
```

采用右乘小旋转 $`\mathbf R_k'=\mathbf R_k\mathrm{Exp}(\delta\boldsymbol\theta)`$，暂把导航系平移增量独立处理，则

```math
\delta\mathbf p_{\mathrm{ant}}^n\approx
\delta\mathbf p_{\mathrm{IMU}}^n-\mathbf R_k[\boldsymbol\ell^b]_\times\delta\boldsymbol\theta.
```

如果 PPP 在 ECEF 中计算距离，设 $`\mathbf C_n^e`$ 为局部导航系到 ECEF 的旋转，视线向量在 ECEF 中表达，

```math
\delta\rho\approx
-\mathbf e^T\mathbf C_n^e\delta\mathbf p_{\mathrm{IMU}}^n
+\mathbf e^T\mathbf C_n^e\mathbf R_k[\boldsymbol\ell^b]_\times\delta\boldsymbol\theta.
```

原 PPP 的几何行只需要三个位置偏导，接入杆臂后还出现姿态项。若程序采用 `Pose3` 的局部位姿坐标，平移增量也可能在局部切空间表达，需要再乘对应局部更新的 Jacobian。用中心差分检查时，应通过同一种姿态更新接口施加正负扰动。

GTSAM 能减少旋转、预积分和协方差传播的开发量。GNSS 与 IMU 时间同步、杆臂方向、重力符号、地球自转及导航系旋转的取舍、噪声密度单位等仍要与自主惯导模型逐项核对。对高精度惯导尤其需要检查具体实现采用的近似。

参考 [预积分测量](https://borglab.github.io/gtsam/preintegratedimumeasurements/) · [ImuFactor](https://borglab.github.io/gtsam/imufactor/) · [CombinedImuFactor](https://borglab.github.io/gtsam/combinedimufactor/)。

## 4.12.6 第 11 秒的数据来了，GTSAM 实际接手了哪些计算？

第 10 秒结束时，程序已经得到一套位置、速度、姿态、钟差、大气参数和模糊度估计。第 11 秒到来后，即使沿用原来的 GNSS 和惯导模型，求解过程仍有几种写法。

### 路径一　用 Eigen 重解活动窗口

保留 10 个 GNSS 历元。先考虑第 1 秒到第 10 秒的方程。第 11 秒到来后，设 $`\delta\mathbf a`$ 是准备移出的第 1 秒专属变量，$`\delta\mathbf b`$ 是所有和它直接连接、需要继续保留的变量。取出旧边界先验以及所有接触 $`\mathbf a`$ 的因子，这一部分方程写成

```math
\begin{bmatrix}
\mathbf N_{aa}&\mathbf N_{ab}\\
\mathbf N_{ba}&\mathbf N_{bb}
\end{bmatrix}
\begin{bmatrix}\delta\mathbf a\\\delta\mathbf b\end{bmatrix}
=\begin{bmatrix}\mathbf u_a\\\mathbf u_b\end{bmatrix}.
```

若 $`\mathbf N_{aa}`$ 可逆，第一行给出

```math
\delta\mathbf a=\mathbf N_{aa}^{-1}(\mathbf u_a-\mathbf N_{ab}\delta\mathbf b).
```

代入第二行，得到下一窗口所需的先验

```math
\begin{aligned}
\mathbf N_p&=\mathbf N_{bb}-\mathbf N_{ba}\mathbf N_{aa}^{-1}\mathbf N_{ab},\\
\mathbf u_p&=\mathbf u_b-\mathbf N_{ba}\mathbf N_{aa}^{-1}\mathbf u_a.
\end{aligned}
```

实现时可对 $`\mathbf N_{aa}`$ 分解一次，分别解出以 $`\mathbf N_{ab}`$ 和 $`\mathbf u_a`$ 为右端项的结果。上式中的逆矩阵无需显式求出。若存在秩亏，还需要先检查基准、约束与数值秩，或在白化方程上采用适当的秩揭示分解。

到这里有两个容易影响实际定位结果的细节。

**第一个细节是保留了哪些因子。** 假设第 2 秒的某条伪距只涉及第 2 秒状态，它在新窗口中还要作为原始观测继续使用。若对整个旧窗口做 Schur 补，把全部结果作为先验，又把第 2 到第 10 秒的原始因子全部加回来，这些信息就用重了。正确做法是把被吸收进先验的因子从活动集合移除，每份信息只贡献一次。

**第二个细节是先验定义在哪个点。** 令被保留变量在边缘化时的线性化点为 $`\bar{\mathbf b}_0`$。一轮迭代以后，欧氏变量的当前值变成 $`\bar{\mathbf b}_1=\bar{\mathbf b}_0+\mathbf d`$。同一个物理量在两个参考点下满足

```math
\delta\mathbf b_0=\mathbf d+\delta\mathbf b_1.
```

将它代回原二次型

```math
J_p=\tfrac{1}{2}\delta\mathbf b_0^T\mathbf N_p\delta\mathbf b_0
-\delta\mathbf b_0^T\mathbf u_p+\mathrm{const}
```

并整理与 $`\delta\mathbf b_1`$ 有关的项，就有

```math
\mathbf N_p'=\mathbf N_p,\qquad
\mathbf u_p'=\mathbf u_p-\mathbf N_p\mathbf d.
```

这说明即使保留同一个线性先验，右端项也要与当前改正数的参考点一致。姿态需要通过相应的局部坐标变换处理。移走的非线性因子已经被压缩，调整参考点并不能恢复这些因子的原始非线性信息。

### 路径二　保留历史，直接用 iSAM2 更新

第 11 秒只提交新因子和新变量的初值。以下示意接在已完成初始化的第 10 秒之后，`isam` 在各历元之间持续存在。前面的历元已加入初始位姿、速度、零偏和其他必要的基准约束。

```cpp
// 初始化一次，在历元循环外执行。
gtsam::ISAM2Params parameters;
gtsam::ISAM2 isam(parameters);

// 以下是一次更新。X、V、B 分别表示位姿、速度和 IMU 零偏的键。
gtsam::NonlinearFactorGraph newFactors;
gtsam::Values newValues;
newValues.insert(X(k), initialPose);
newValues.insert(V(k), initialVelocity);
newValues.insert(B(k), initialImuBias);

// 应用层建立钟差、大气参数、新弧段及其初值，加入相应的 PPP 因子。
appendPppEpoch(k, observations, newFactors, newValues);
newFactors.add(imuFactor);       // 此处假定使用 ImuFactor
newFactors.add(biasWalkFactor);  // 零偏随机游走

const auto summary = isam.update(newFactors, newValues);
const auto pose = isam.calculateEstimate<gtsam::Pose3>(X(k));
```

代码中的 `B(k)` 是 IMU 零偏的键，4.12.4 的 $`B`$ 则是以米表示的载波模糊度，两类变量应使用不同的键空间。若采用 `CombinedImuFactor`，零偏演化已经包含在联合模型内，同一份零偏随机游走约束不再重复添加。

`newValues` 只放新键。第 10 秒的位姿和老弧段模糊度已经在求解器里，新因子可以直接引用它们。原有的第 1 至第 10 秒观测也不再重复提交。以上操作没有设置任何窗口，运行到一小时仍可能保留一小时的状态。

只有需要全部状态时才调用无参数的 `isam.calculateEstimate()`。如果导航端每次只发布当前位姿，单独读取当前键可以减少构造和复制完整结果的开销。做运行时间比较时，这两种读取方式也要统一。

### 路径三　在 iSAM2 外增加固定滞后管理

同样的新因子也可交给增量固定滞后平滑器。以下是另一种独立实现。平滑器从第一个历元开始维护自己的历史，前述 `isam.update()` 和下面的 `smoother.update()` 分别属于两套方案。

```cpp
// 循环外。lag 和传入的时间戳均以秒为单位。
gtsam::ISAM2Params parameters;
gtsam::IncrementalFixedLagSmoother smoother(10.0, parameters);

// 每个历元构造一次。newFactors 和 newValues 的构造与前例相同。
gtsam::FixedLagSmoother::KeyTimestampMap timestamps;
for (const auto key : newEpochKeys)
    timestamps[key] = timeSeconds;

for (const auto key : observedContinuousArcKeys)
    timestamps[key] = timeSeconds;  // 更新已有弧段的最近观测时刻

const auto updateInfo = smoother.update(newFactors, newValues, timestamps);
const auto result = smoother.calculateEstimate();
```

这里假设 `newEpochKeys` 包含本次全部新增且按时间管理的变量，`observedContinuousArcKeys` 包含本次仍在使用的连续弧段键。时间戳表可以更新已有键的时刻，已有键不重复插入 `newValues`。两个集合由 PPP 前端生成。不同 GTSAM 版本的固定滞后接口所在目录和链接目标可能不同，编译时应以所用版本的头文件和示例为准。

**10 秒和 10 个历元的差别在这里会真正影响程序。** 若删除条件是 $`t<t_k-10`$，在 1 Hz 且无缺测的第 11 秒，时刻 1 到 11 都在边界内，共有 11 个历元。若目标是恰好保留 10 个等间隔历元，时间跨度为 9 秒。采样不规则时，按时间截断与按个数截断还会进一步分开。

### 连续跟踪的模糊度，为什么会被窗口提前移走？

G03 从第 1 秒连续跟踪到第 12 秒。它的 L1 模糊度只在第 1 秒建立一次。若时间戳也只写一次，到了第 12 秒，时间界限为第 2 秒。平滑器看到模糊度键的时间仍是 1 秒，就可能把正在使用的模糊度一起边缘化。下一秒的相位因子再引用这个键，求解器中已经没有对应变量了。

一种与连续弧段模型一致的管理方式如下。

| 时刻 | 相位情况 | 模糊度键 | 初值操作 | 时间戳操作 |
|---|---|---|---|---|
| 1 s | 首次锁定 | $`B_a`$ | 插入一次 | 记为 1 |
| 2 到 12 s | 连续跟踪 | $`B_a`$ | 沿用 | 随有效观测更新到 12 |
| 13 s | 已确认周跳 | $`B_b`$ | 新键插入一次 | 新键记为 13，旧键停在 12 |
| 14 到 22 s | 新弧连续 | $`B_b`$ | 沿用 | 更新新键，老观测仍归旧键 |
| 23 s | 时间下界到 13 s | $`B_b`$ | 沿用 | 旧键及其关联信息可按策略处理 |

这个例子假定严格按时间戳下界处理，且周跳发生在第 12 与第 13 秒之间。短时缺测是否保留弧段、重捕获后能否继续使用原模糊度，都属于前端的连续性判断。若允许延迟到达的改正数更新旧观测，还需检查相应的历元和弧段是否仍然可用。因子一旦被吸收到边界先验中，原始观测就不能再按普通活动因子的方式直接替换。要精确修订它，通常需回到保留的原始数据或检查点重新构建。

### 为什么不直接把 iSAM2 也自己写出来？

从上面的代码往下展开，一次 `update` 对应许多相互依赖的步骤。

| 自研增量后端要处理的工作 | PPP 或 PPP/IMU 中的具体情形 |
|---|---|
| 因子索引、增删和变量关联 | 第 8 秒相位在第 10 秒才被判为异常，需要找到原因子并替换 |
| 稀疏排序和消元 | 同一颗星的模糊度跨越整个窗口，提前消去可能造成大量填充 |
| 贝叶斯树维护 | 新因子涉及哪些团，哪些子树可以原样接回 |
| 选择性重新线性化 | 钟差变化以米计，姿态以弧度计，零偏又是其他量纲 |
| 增量回代 | 父变量修正后，哪些历史变量要继续向下更新 |
| 边缘化与先验维护 | 旧位姿退出，连续跟踪的模糊度和它与其他状态的相关性需要保留 |
| 边缘和联合协方差 | 当前定位精度、多个浮点模糊度的协方差与交叉项都可能需要提取 |
| 数值与异常测试 | 弱几何、突然失锁、新弧段缺少约束、线性化点大幅变化 |

例如，1 Hz 下持续一小时的一个模糊度可以关联 3600 条相位观测。若该键排在消元树较高位置，新增一条相位有时只须修改局部结构。若它被选中重新线性化，或其附近的连接关系大幅变化，受影响的因子数也可能很大。由于相位对以米计的加性模糊度的导数恒为 1，模糊度数值变化本身并不意味着每一条相位的所有几何偏导都发生了变化。通用求解器能否利用这种特殊结构取决于具体实现。

因此，SLAM 中常见的局部更新收益在 PPP 中还要结合弧段结构重新评估。对 4.11 的五历元、170 个标量参数算例，稠密法矩阵只有约 231 kB。键查找、内存分配、图维护和重排成本完全可能抵消节省的分解时间。窗口扩大以后，决定耗时的量又会变成消元填充、被重新处理的团和边界先验的大小。

接口参考 [ISAM2](https://borglab.github.io/gtsam/isam2/) · [IncrementalFixedLagSmoother](https://borglab.github.io/gtsam/incrementalfixedlagsmoother/) · [GTSAM 源码与版本](https://github.com/borglab/gtsam)。


## 4.12.7 已有 PPP 程序中，哪些部分值得继续保留？

把 4.12.2 的相位因子拆开，残差中的卫星位置、钟差、改正后观测值、映射函数和权重，都在因子求值之前或求值过程中由导航模型给出。求解器只从接口看到这个因子涉及哪些键、当前误差多大、误差随各个变量怎样变化。由此可以划分现有程序和通用库的分工。

| 环节 | 原有 PPP 或 PPP/IMU 程序负责的内容 | 可以交给 GTSAM 的部分 |
|---|---|---|
| 数据与时间 | RINEX、手机原始量、IMU、时间系统与同步、异常时标 | 用键和时间戳表达已对齐的数据 |
| 精密改正 | 精密轨道钟差、Galileo HAS、GDGPS SSR、龄期、信号及钟基准匹配 | 将已处理的观测传给相应因子 |
| 物理改正 | OSB、天线相位中心、相位缠绕、相对论效应等 | 按给定模型计算误差并参与优化 |
| PPP 参数化 | 电离层符号与频率系数、对流层、钟差和 ISB、基准约束 | 变量存储、随机游走和先验因子、稀疏组装 |
| 原始伪距和相位 | 定义专用残差、局部偏导、噪声与相关性 | 因子接口、白化、鲁棒噪声模型、线性化和求解 |
| 质量控制 | LLI、周跳、失锁、新弧段、NLOS 和降权规则 | 按指定索引增删或替换仍然活动的因子 |
| PPP-AR | 偏差一致性、整数可恢复性、LAMBDA 搜索、验证与固定策略 | 浮点解、所需联合协方差、通过验证后的约束更新 |
| 惯性组合 | 传感器标定、坐标系、时间同步、杆臂与惯导模型选取 | 旋转和位姿运算、预积分及相应 IMU 因子 |
| 求解管理 | 选择时间范围、状态生命周期和数值阈值 | 批量迭代、稀疏消元、iSAM2、固定滞后与边缘化 |

例如，若已经在 PPP 前端把信号偏差改正错了 0.3 m，通用库仍会根据收到的残差和权重求解。一个数值上收敛得很好的解，也可能带着这个系统偏差。类似地，把接收机输出的三维位置直接送入位置因子，得到的是位置层面的组合。若研究目标是非差非组合 PPP 紧组合，单星、单频伪距和相位与钟差、大气、模糊度之间的关系还需自行表达。

### 一套前端如何支撑三种解算？

```mermaid
flowchart TB
    G["GNSS 原始观测与精密产品"] --> P["改正、定权、弧段与时间对齐"]
    I["IMU 采样与标定"] --> P
    P --> R["统一观测模型与状态定义"]
    R --> E["已有 EKF"]
    R --> A["Eigen 批量或滑窗"]
    R --> B["GTSAM 批量、iSAM2 或固定滞后"]
    E --> C["按相同时间与参考轨迹评测"]
    A --> C
    B --> C
```

*图 4.12-2　三种实现共用观测处理和参考轨迹。各后端按自己的状态坐标组织方程。*

对单星单频观测，公共模型可以返回预测值 $`h`$、观测值 $`y`$、协方差 $`\boldsymbol\Sigma`$ 和按物理参数分块的偏导。若公共坐标改正量与某后端的局部改正量满足 $`\delta\mathbf x=\mathbf T\delta\boldsymbol\xi`$，链式法则给出

```math
\mathbf H_{\xi}=\mathbf H_x\mathbf T.
```

这一步很重要。原 EKF 的位置可能是 ECEF 加性误差，GTSAM 中的位姿采用局部扰动。即使两端预测出的伪距都为同一个数，直接复制三个位置偏导也可能出错。先固定同一个物理点，分别比较预测值、残差、变换后的 Jacobian 和白化后的误差，再比较完整轨迹，误差来源就能逐层定位。

### 两条可以独立推进的实现路线

**路线 A　自编轻量级 PPP 滑窗。** 保留已有的单历元 P、L 方程，把参数表扩展到多个历元。ZWD 和逐星电离层按设定的随机模型连接，连续弧段共享模糊度列。先用高斯牛顿和稠密 QR 或分解建立小规模基准，再加入边缘化、稀疏排序和稀疏分解。这条路线方便直接检查法方程、协方差和每一条约束的贡献。若问题集中在手机伪距、CEPPP 的 code-only 卫星、周跳误报、模糊度重置或 PPP-AR，修改和诊断都比较直接。

**路线 B　用 GTSAM 管理多传感器图。** 保持相同的 PPP 观测模型，先在同一窗口做批量优化，核对后接入 IMU 预积分、iSAM2 与固定滞后。进一步加入相机、激光雷达、UWB、道路或重复路线约束时，新增传感器可各自声明关联的变量。学习模型给出的观测方差或异常概率同样要经过标定，再进入噪声模型或质量控制。通用库的开发收益主要来自复用这些不同因子共同需要的求解和管理功能。

### 以 TDCP 为例，哪些问题换库也不会消失？

设相邻两秒载波噪声 $`\epsilon_1,\epsilon_2`$ 相互独立，方差同为 $`\sigma^2`$。若保留两条原始相位，又把同一对相位作差构造 TDCP，三条观测的噪声为

```math
\mathbf e=
\begin{bmatrix}\epsilon_1\\\epsilon_2\\\epsilon_2-\epsilon_1\end{bmatrix}
=\begin{bmatrix}1&0\\0&1\\-1&1\end{bmatrix}
\begin{bmatrix}\epsilon_1\\\epsilon_2\end{bmatrix}.
```

因此

```math
\mathrm{Cov}(\mathbf e)=\sigma^2
\begin{bmatrix}
1&0&-1\\
0&1&1\\
-1&1&2
\end{bmatrix}.
```

第三行等于第二行减第一行，秩只有 2。若把三条观测分别建成独立因子，给它们设置方差 $`\sigma^2,\sigma^2,2\sigma^2`$，就会重复利用相位差方向的信息。即使 TDCP 的单独方差算对了，交叉协方差也不能忽略。

若只保留第一条相位和相位差，相当于对原来两行做可逆变换。它们的协方差为 $`\sigma^2\begin{bmatrix}1&-1\\-1&2\end{bmatrix}`$，正确处理相关性可以保留原始信息。若 TDCP 仅参与周跳探测，或某些原始载波没有进入估计，问题又不同。比较两种后端时，应先写清究竟保留了哪几条观测、使用了哪套协方差。

## 4.12.8 公开实验中，增量 FGO 相对 EKF 的收益来自哪里？

### 车载 PPP 和 RTK 的四秒窗口

Dome 等在 ION GNSS+ 2026 的研究中使用原始 GNSS 观测、IMU 与里程计，采用 iSAM2 和 4 秒固定窗口。数据约 25 小时，覆盖伦敦及英格兰南部。会议摘要给出了最具挑战性的伦敦 u-blox 路段上的结果。

| 该路段的 EN 平面误差第 95 百分位 | EKF 基准 | 增量 FGO 方案 |
|---|---:|---:|
| 浮点 PPP | 7.42 m | 3.16 m |
| 浮点 RTK | 20.90 m | 6.08 m |

以 PPP 为例，该路段这一指标的相对降幅为 $`(7.42-3.16)/7.42\approx57.4\%`$。这个数字的适用范围是特定路线、设备、指标和两套完整实现。它没有单独隔离稀疏分解、窗口保留、重新线性化和异常观测处理各自的影响。4 秒也只描述所报方案的窗口长度，单凭这一点不能推出定位输出延迟。

来源　[Advancing High Precision GNSS Positioning through Incremental Factor Graph Optimization for PPP and RTK](https://www.ion.org/publications/abstract.cfm?articleID=20761) · [DOI](https://doi.org/10.33012/2026.20761)。这里采用公开摘要所列数字。

### 手机载波差分定位的前向回放

另一项研究采用 154 个路线与手机配对、59 次等权驾驶会话，比较 12 组辅助观测配置。它研究的是手机载波差分定位，与前面的绝对 PPP 有不同的观测模型。离线回放按时间前进，每次只使用当时已经可用的信息，过去已经发布的结果不回写。这个设置适合讨论实时算法的信息使用范围，仍需单独测试计算耗时。

| 配置 | EKF 平均 GSDC Score | 增量 FGO 平均 GSDC Score | FGO 减 EKF |
|---|---:|---:|---:|
| Base，基础配置 | 2.825 m | 3.600 m | +0.775 m |
| All，全部辅助观测 | 2.864 m | 2.622 m | −0.242 m |

该指标越小越好。采用 All 配置后，FGO 相对 EKF 的平均分数降低约 8.4%，但 59 次会话中只有 29 次由 FGO 取得更低分数。论文给出的配对均值差探索性 95% 置信区间为 $`[-1.427,\,+0.599]`$ m，包含零。少量影响较大的会话可以改变总体均值。

还有两处结果与手机 PPP/IMU 实验设计直接有关。

- 从 All 中拿掉 TDCP，EKF 的表现改善，FGO 的表现变差。统一 TDCP 接受规则和不确定度后，这个方向相反的现象仍然存在。它提示需要分析不同估计器怎样使用跨历元信息，不能直接把原因归结为前面推导的重复定权。
- 论文另行讨论了一组两种方法可输出范围不对称的案例。将它纳入后，All 配置的排名发生反转。只在双方都有结果的时刻比较精度，还需同时列出各自缺失了哪些时段。

来源　[Matched Forward-Processing Comparison of EKF and Incremental FGO for Smartphone Carrier-Phase Differential GNSS Positioning](https://doi.org/10.3390/s26227157) · [开放全文](https://pmc.ncbi.nlm.nih.gov/articles/PMC13807501/)。

这两项研究分别展示了短窗口方案的可行性和手机实验对辅助观测配置的敏感性。要回答“同一套 PPP 方程交给 GTSAM 后会快多少”，还缺少一个只改变求解方式的实验。

## 4.12.9 怎样把模型差异、求解差异和实时性分开验证？

本节的实验组独立编号为 M0 到 M6。除前一节明确列出的文献结果外，以下均为拟议的对照方案，尚未在真实车载数据上跑出结果。

| 编号 | 实现 | 活动状态 | 主要比较目标 |
|---|---|---|---|
| M0 | 现有前向 EKF | 当前状态及保留的持续参数 | 已有导航基准 |
| M1 | Eigen Dense，高斯牛顿 | 滑动窗口 | 小规模、可逐项核查的参考 |
| M2 | Eigen Sparse，高斯牛顿 | 同一滑动窗口 | 固定方程后的稠密与稀疏代价 |
| M3 | GTSAM Gauss–Newton | 同一滑动窗口批量重解 | 因子实现与矩阵实现的一致性 |
| M4 | GTSAM Levenberg–Marquardt | 同一滑动窗口批量重解 | 阻尼对初值、迭代和收敛的影响 |
| M5 | GTSAM iSAM2 | 保留全部历史 | 历史增长时的增量更新代价 |
| M6 | GTSAM IncrementalFixedLagSmoother | 以时间戳管理活动窗口 | 固定范围内的增量更新与边界处理 |

### 第一轮　把非线性和窗口移动都暂时关掉

从同一个位置、钟差、大气参数和浮点模糊度出发，冻结卫星状态、观测筛选、权重、鲁棒核权值及线性化点。只比较一次改正。把各端的列排列、局部坐标和残差正负号对齐，在满秩小算例上比较

```math
\Delta_N=\frac{\|\mathbf N_A-\mathbf N_B\|_F}{\max(1,\|\mathbf N_A\|_F)},\qquad
\Delta_u=\frac{\|\mathbf u_A-\mathbf u_B\|_2}{\max(1,\|\mathbf u_A\|_2)}.
```

再比较 $`\delta\mathbf X`$、改正后的加权残差平方和，以及指定参数的联合协方差。两套 QR 分解的三角阵可能相差行符号，消元顺序也可能不同，直接逐元素比较两张三角阵容易误判。

在线性高斯、相同先验和相同信息截止时刻下，正确边缘化后的当前状态与 KF 的当前边缘结果应一致。第 4.11 节的旧历元回代例子体现的是平滑作用。若把平滑后的第 1 秒与只用第 1 秒数据的前向解比较，就已经改变了信息截止时刻。

### 第二轮　逐项恢复非线性、边缘化和增量更新

1. M1、M2、M3 使用同一个初值、同一套先验、迭代上限和停止条件，检查收敛点与代价函数。
2. M3 与 M4 只改变非线性迭代策略，分别测试正常初值、较大的初始位置误差和短时 GNSS 遮挡后的恢复。
3. M3 与 M6 对齐实际活动键、过期边界、边缘化参考点和历史先验。先比较更充分的重新线性化与回代设置，再逐步放宽阈值，记录节省的时间及解的变化。
4. M5 与逐历元增长的全历史批量基准在短数据上比较。长数据上单独观察 M5 的累计内存、每次更新范围和耗时。M5 与 M6 直接比较时，两者同时改变了历史保留范围和边缘化工作量。
5. 最后恢复各自完整的周跳与质量控制。若 EKF 和 FGO 使用不同残差判断并接受了不同观测，再单独报告观测集合差异。

窗口按 $`W=2,5,10,20,30,60,120`$ 个历元依次测试。等间隔 1 Hz 时相应的首尾跨度为 1、4、9、19、29、59、119 秒。若有缺测，则按实际时间戳记录每次的活动历元数和活动参数维数。

### 第三轮　让 PPP 的弧段结构发生变化

保持观测总量相近，分别构造长弧连续、频繁周跳、卫星集中失锁、重捕获和延迟观测几个片段。记录每颗星的弧长、活动模糊度数、每秒新开弧数、被替换的旧因子数。这样，当一次更新突然变慢时，可以区分是重新线性化范围扩大、变量重排、边界消元，还是前端在处理刚恢复的卫星。

| 需要记录的量 | 对应的工程问题 |
|---|---|
| 水平、垂直 RMSE，绝对误差 P95、P99 | 平均精度与较大误差是否同步改善 |
| 有效输出率、双方共同有效率、最长中断及恢复时间 | 是否因跳过困难历元而获得更好的统计值 |
| 前端、因子构造、求解、边缘化、结果提取分别耗时 | 时间主要花在哪里，无法拆开的步骤按整体计时 |
| 每次更新耗时均值、P95、P99、观测最大值与超时比例 | 实时输出是否经常错过目标时刻 |
| 峰值内存、活动状态维数、非零元与分解填充 | 窗口扩大时内存增长来自哪里 |
| 批量迭代次数，增量重新线性化和重新消元的变量数 | 旧计算实际复用了多少 |
| 活动弧段数、受影响因子数及团数 | 共享模糊度是否扩大了更新范围 |
| 当前解时间戳、最后观测时刻、实际发布时间 | 分开计算使用未来信息的时长与程序处理延迟 |

直接调用 `ISAM2::update` 时，可按版本从 `ISAM2Result` 读取 `getVariablesRelinearized()`、`getVariablesReeliminated()`、`getFactorsRecalculated()`、`getCliques()` 等统计量。`getNewFactorsIndices()` 可用于保存新因子索引，后续替换活动因子时使用。团总数与本轮被修改的团数含义不同。固定滞后平滑器外层 `update` 返回的结果类型与 `ISAM2Result` 不同，需要按实际版本检查可用接口或在后端单独埋点。参见 [ISAM2Result](https://borglab.github.io/gtsam/isam2result/)。

实时评测可以把每次更新需要的时间记为 $`T_k`$，应用允许的时间记为 $`D_k`$，则

```math
r_{\mathrm{late}}=\frac{1}{K}\sum_{k=1}^{K}\mathbf 1(T_k>D_k).
```

例如 GNSS 每秒到达一次，即使 99 次更新各用 20 ms，余下一次用了 2 s，100 次的平均值仍只有 39.8 ms。若每次预算为 1 s，已经有一次超时。还要检查这次积压是否影响下一次输出。测试中的最大值只能说明已经观察到的情况，无法据此给出最坏执行时间保证。

### 由研究问题决定实现范围

| 当前要回答的问题 | 优先实现 | 选择理由 |
|---|---|---|
| 多历元平差怎样与 EKF 对上 | 小规模 Eigen 稠密解 | 设计矩阵、先验和协方差可逐项检查 |
| 手机 PPP、CEPPP、TDCP、周跳与模糊度管理 | 原有 PPP 前端加自主滑窗 | 观测与弧段假设可以独立变化 |
| 小窗口实时纯 GNSS | 先测 Eigen 稠密和稀疏基准 | 量化是否确实存在求解瓶颈 |
| 实时 PPP/IMU 紧组合 | 自定义 PPP 因子加预积分，比较批量与固定滞后增量 | 分开评估模型正确性与在线开销 |
| 相机、激光雷达、UWB、地图或跨路段约束 | GTSAM 多传感器图 | 复用异构变量、稀疏消元和增量更新机制 |
| 研究求解器本身 | 保留自主实现并以成熟库对照 | 直接控制排序、边缘化和重新线性化规则 |

回到最初那条 G03 相位观测，物理模型决定这条观测应当怎样写，弧段管理决定它与哪几秒共享模糊度，窗口决定哪些状态仍能调整，消元顺序决定分解过程中产生多少连接，增量算法决定前一次算出的哪些结果还可以使用。沿着这条观测逐项追踪，就能明确一次定位结果的变化发生在哪一步，也能判断引入 GTSAM 具体节省了哪部分开发和计算工作。

五位置共享模糊度例子可用[增量求解复算脚本](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/PPP-and-Estimation/FGO/examples/fgo_incremental.py)复算。脚本仅依赖 Python 3 与 NumPy，用于检验线性代数关系。文中 C++ 片段说明接口组织方式，未包含业务函数、完整工程和真实观测数据。

---

[上一篇 4.11　滑动窗口、iSAM 与 iSAM2](FGO-11-iSAM-and-iSAM2)　·　[第 4 章 因子图优化](FGO-Home)
