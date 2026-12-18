# 4.6 IMU 预积分与紧组合

[PPP 与参数估计](PPP-and-Estimation) · [第 4 章 因子图优化（FGO）](FGO-Home) · [上一篇 4.5](FGO-05-PPP-IMU-Example) · [下一篇 4.7](FGO-07-Sliding-Window)

我用每秒一次 GNSS 和每秒约 100 组 IMU 数据的情形推导预积分。两个 GNSS 历元之间的角速度和比力都参与递推，因子连接两个整秒的导航状态。

## 4.6.1 初速度与加速度积分的位移贡献

一辆车以 10 m/s 匀速直行一秒，姿态保持不变，水平加速度为零。它走了 10 m，但水平方向的加速度二次积分为零。那 10 m 来自初速度项 $`v_iT`$。

因此，预积分得到的 $`\Delta\mathbf p_{ij}`$ 一般不能直接当作车辆从 $`i`$ 到 $`j`$ 的位移。还要加上初速度和重力的贡献，并把增量转到正确的坐标系。

## 4.6.2 坐标系与旋转约定

采用短时间、固定局部导航系 $`n`$，$`\mathbf R_k`$ 将载体系 $`b_k`$ 的向量旋转到 $`n`$ 系，$`\mathbf g`$ 是 $`n`$ 系中的重力向量。若选 ENU，重力向下。为突出预积分原理，这里忽略地球自转、导航系旋转、重力变化、圆锥和划桨等效应。长时间或高精度实现要按选定的惯导模型补齐。

陀螺仪测角速度，加速度计测比力。定义去零偏的读数

```math
\boldsymbol\omega_k=\tilde{\boldsymbol\omega}_k-\bar{\mathbf b}_g,
\qquad \mathbf f_k=\tilde{\mathbf f}_k-\bar{\mathbf b}_a.
```

横线表示这次预积分使用的零偏近似值。加速度计静止时通常也有读数，因为导航系加速度为 $`\mathbf R_k\mathbf f_k+\mathbf g`$，静止时两项应相互抵消。

## 4.6.3 由机械编排推导相对运动量

用 $`\tau_k`$ 表示单个 IMU 采样间隔，用 $`T=t_j-t_i`$ 表示整个关键帧间隔。采用每个小间隔起点的姿态和比力近似，先忽略噪声。

```math
\begin{aligned}
\mathbf R_{k+1}&=\mathbf R_k\mathrm{Exp}(\boldsymbol\omega_k\tau_k),\\
\mathbf v_{k+1}&=\mathbf v_k+(\mathbf g+\mathbf R_k\mathbf f_k)\tau_k,\\
\mathbf p_{k+1}&=\mathbf p_k+\mathbf v_k\tau_k
+\tfrac12(\mathbf g+\mathbf R_k\mathbf f_k)\tau_k^2.
\end{aligned}
```

$`\mathrm{Exp}`$ 把三维旋转向量转为旋转矩阵。现在把速度更新从 $`i`$ 累加到 $`j-1`$，中间的速度项相消，得到

```math
\mathbf v_j-\mathbf v_i-\mathbf gT
=\sum_{k=i}^{j-1}\mathbf R_k\mathbf f_k\tau_k.
```

两边左乘 $`\mathbf R_i^T`$，令 $`\Delta\mathbf R_{ik}=\mathbf R_i^T\mathbf R_k`$，于是

```math
\underbrace{\mathbf R_i^T(\mathbf v_j-\mathbf v_i-\mathbf gT)}_{\text{from states}}
=\underbrace{\sum_{k=i}^{j-1}\Delta\mathbf R_{ik}\mathbf f_k\tau_k}_{\text{from IMU}}.
```

左边用的是待估状态，右边只需要相对旋转、去偏后的比力和时间。**把右边提前算好，迭代时就可以反复修改左边的起点和终点。** 对姿态和位置做同样的整理，得到三组预积分量。

## 4.6.4 100 组 IMU 数据的递推

从 $`\Delta\mathbf R_{ii}=\mathbf I`$、$`\Delta\mathbf v_{ii}=\Delta\mathbf p_{ii}=\mathbf 0`$ 开始。每次使用更新前的增量计算下一步。写代码时可按位置、速度、姿态的顺序更新，避免误用刚更新的速度或姿态。

```math
\begin{aligned}
\Delta\mathbf p_{i,k+1}
&=\Delta\mathbf p_{ik}+\Delta\mathbf v_{ik}\tau_k
+\tfrac12\Delta\mathbf R_{ik}\mathbf f_k\tau_k^2,\\
\Delta\mathbf v_{i,k+1}
&=\Delta\mathbf v_{ik}+\Delta\mathbf R_{ik}\mathbf f_k\tau_k,\\
\Delta\mathbf R_{i,k+1}
&=\Delta\mathbf R_{ik}\mathrm{Exp}(\boldsymbol\omega_k\tau_k).
\end{aligned}
```

真实手机数据要按时间戳积分。若 GNSS 时刻落在两条 IMU 数据之间，需要切分边界间隔或采用与积分方法匹配的插值。检查 $`\sum_k\tau_k=T`$，不要默认取 100 行就一定是一秒。

**简单验算**　若无旋转，水平比力恒为 $`2\ \mathrm{m/s^2}`$，$`T=1`$ s，则水平预积分速度增量为 2 m/s，位置增量为 1 m。若起点速度为 10 m/s，真实水平位移为 11 m。

## 4.6.5 预积分因子的残差

记带帽的量为由 IMU 计算、并按当前零偏修正后的预积分测量。令三个残差均表示状态给出的相对运动与测量之间的差。

```math
\begin{aligned}
\mathbf r_R&=\mathrm{Log}
(\widehat{\Delta\mathbf R}_{ij}^{\,T}\mathbf R_i^T\mathbf R_j),\\
\mathbf r_v&=\mathbf R_i^T(\mathbf v_j-\mathbf v_i-\mathbf gT)
-\widehat{\Delta\mathbf v}_{ij},\\
\mathbf r_p&=\mathbf R_i^T(\mathbf p_j-\mathbf p_i-\mathbf v_iT-\tfrac12\mathbf gT^2)
-\widehat{\Delta\mathbf p}_{ij}.
\end{aligned}
```

$`\mathrm{Log}`$ 将旋转误差矩阵变成三个旋转误差分量。若两边旋转一致，括号里的矩阵是单位阵，残差为零。可以用右扰动 $`\mathbf R\leftarrow\mathbf R\mathrm{Exp}(\delta\boldsymbol\theta)`$ 更新姿态。求导、预积分和状态更新要统一扰动约定。

位置残差对几个变量的偏导很直观

```math
\frac{\partial\mathbf r_p}{\partial\mathbf p_i}=-\mathbf R_i^T,\quad
\frac{\partial\mathbf r_p}{\partial\mathbf p_j}=\mathbf R_i^T,\quad
\frac{\partial\mathbf r_p}{\partial\mathbf v_i}=-T\mathbf R_i^T.
```

这三块就是第 4.5 篇 $`[-1,1,-T]`$ 对应的三维形式。完整实现还要对姿态、零偏等求导。

## 4.6.6 零偏修正与协方差传播

预积分时使用 $`\bar{\mathbf b}`$，优化后得到 $`\mathbf b_i`$。若变化很小，令 $`\delta\mathbf b=\mathbf b_i-\bar{\mathbf b}`$，以速度为例，

```math
\widehat{\Delta\mathbf v}_{ij}\approx
\Delta\bar{\mathbf v}_{ij}
+\mathbf J_{v,a}\delta\mathbf b_a+\mathbf J_{v,g}\delta\mathbf b_g.
```

位置有类似修正。旋转通常通过 $`\Delta\bar{\mathbf R}_{ij}\mathrm{Exp}(\mathbf J_{R,g}\delta\mathbf b_g)`$ 修正。偏离线性化点过大时重新积分。

若零偏按随机游走，残差为 $`\mathbf b_{a,j}-\mathbf b_{a,i}`$ 和 $`\mathbf b_{g,j}-\mathbf b_{g,i}`$。常见组织方式有两种。

| 实现 | 残差 | 注意事项 |
|---|---|---|
| 9 维运动因子加零偏因子 | 旋转、速度、位置各 3 维，零偏另建 6 维约束 | 明确采用的噪声近似 |
| 15 维联合因子 | 同时放入运动和零偏 | 使用与残差顺序匹配的联合协方差，避免再加同一份零偏信息 |

预积分协方差传播的基本结构与 EKF 相似。若误差递推为 $`\delta\mathbf z_{k+1}=\mathbf F_k\delta\mathbf z_k+\mathbf G_k\mathbf n_k`$，离散噪声协方差为 $`\mathbf Q_k`$，则

```math
\boldsymbol\Sigma_{k+1}
=\mathbf F_k\boldsymbol\Sigma_k\mathbf F_k^T+
\mathbf G_k\mathbf Q_k\mathbf G_k^T.
```

这里传播的是这一段预积分误差。它与起点导航状态本身的不确定性要分开处理。位置和速度来自同一段比力积分，协方差中的非对角块有物理意义。

## 4.6.7 PPP 原始观测与惯性状态组装

每个关键帧保留 $`\mathbf p,\mathbf v,\mathbf R,\mathbf b_a,\mathbf b_g,b,Z,\mathbf I`$。弧段模糊度仍按第 4.4 篇单独管理。设 $`\boldsymbol\ell^b`$ 为从 IMU 中心指向 GNSS 天线的杆臂，在载体系表达。则

```math
\mathbf p_{\mathrm{ant}}^n=\mathbf p_{\mathrm{IMU}}^n+\mathbf R_k\boldsymbol\ell^b.
```

若卫星位置在 ECEF 系，先用局部原点和坐标转换将天线位置转到 ECEF，再计算几何距离。例如固定局部框架中，$`\mathbf p_{\mathrm{ant}}^e=\mathbf p_0^e+\mathbf C_n^e\mathbf p_{\mathrm{ant}}^n`$。把这个位置代回第 4.4 篇的逐星伪距和载波方程。

```mermaid
flowchart TB
    P1["伪距 i"] --- X1(("状态 i"))
    P2["伪距 j"] --- X2(("状态 j"))
    X1 --- M["IMU 预积分"] --- X2
    X1 --- A["大气随机游走"] --- X2
    X1 --- L1["载波 i"]
    X2 --- L2["载波 j"]
    L1 --- B(("弧段 B"))
    L2 --- B
```

图中省略了先验。采用联合 IMU 因子、先验统一计入一次时，

```math
J_{\mathrm{total}}=J_{\mathrm{PPP}}
+\sum_{(i,j)}\mathbf r_{ij}^T\boldsymbol\Sigma_{ij}^{-1}\mathbf r_{ij}.
```

这就是紧组合。GNSS 端直接使用原始伪距和载波，位置由 IMU 状态和杆臂确定。如果已经使用这批原始观测，再把同源的 PPP 坐标当作独立观测加入，就会重复使用信息。把 PPP 坐标用作数值初值则没有这个问题。

每秒增加一组导航状态会扩大图的规模。第 4.7 篇沿用第 4.2 篇的数据，消去旧位置并保留它对模糊度的约束。

延伸阅读可看 Forster 等的 [On-Manifold Preintegration for Real-Time Visual-Inertial Odometry](https://arxiv.org/abs/1512.02363)，重点对照预积分测量模型、零偏修正与残差三部分。

---

[第 4 章 因子图优化（FGO）](FGO-Home) · [上一篇 4.5](FGO-05-PPP-IMU-Example) · [下一篇 4.7 滑动窗口与边缘化](FGO-07-Sliding-Window)
