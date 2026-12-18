# 4.1 从 LS、SLS 和 EKF 到 FGO

[PPP 与参数估计](PPP-and-Estimation) · [第 4 章 因子图优化（FGO）](FGO-Home) · [第 3 章 EKF](EKF-01-KF-and-EKF-Derivation) · [下一篇 4.2](FGO-02-Two-Epoch-PPP)

我从 PPP 程序里的两项处理开始对照。一项继承上一历元的模糊度，在图里对应两个历元共用一列。另一项给对流层增加过程噪声，在图里对应相邻历元的一行差分约束。

## 4.1.1 设计矩阵中的状态连接

假设每秒都能得到一个标量观测 $`y_k`$。是否允许车辆移动，直接决定了设计矩阵的列数。

**静止，只有一个未知位置**。若三个历元观测同一个 $`x`$，就有

```math
\begin{bmatrix}y_1\\y_2\\y_3\end{bmatrix}
=\begin{bmatrix}1\\1\\1\end{bmatrix}x+\boldsymbol\varepsilon.
```

**在运动，三个位置互相独立**。改用三个未知数时，设计矩阵变成单位阵。三个历元即使一起求解，结果仍然是各自的观测值。

**在运动，还知道相邻位移**。假设另一个传感器给出 $`d_{12}`$ 和 $`d_{23}`$，现在多出两行。

```math
\begin{bmatrix}y_1\\y_2\\y_3\\d_{12}\\d_{23}\end{bmatrix}
=\begin{bmatrix}
1&0&0\\0&1&0\\0&0&1\\
-1&1&0\\0&-1&1
\end{bmatrix}
\begin{bmatrix}x_1\\x_2\\x_3\end{bmatrix}
+\boldsymbol\varepsilon.
```

最后两行让相邻位置互相影响。要是 $`y_3`$ 有变化，$`x_3`$ 会先受影响。为了满足 $`d_{23}`$，$`x_2`$ 也可能跟着变，进而影响 $`x_1`$。这里说的“先”和“跟着”描述信息之间的关系，求解器实际上可以同时解出三个位置。

## 4.1.2 SLS 累积的观测信息

对固定未知量、独立观测块和统一的线性化基准，令 $`\boldsymbol\ell_k=\mathbf H_k\delta\mathbf x+\boldsymbol\varepsilon_k`$。把所有观测堆起来做一次加权 LS，法方程的左右两边恰好是逐个历元相加的。

```math
\begin{aligned}
\mathbf N_k&=\mathbf N_{k-1}+\mathbf H_k^T\mathbf W_k\mathbf H_k,\\
\mathbf u_k&=\mathbf u_{k-1}+\mathbf H_k^T\mathbf W_k\boldsymbol\ell_k,\\
\mathbf N_k\delta\hat{\mathbf x}&=\mathbf u_k.
\end{aligned}
```

所以不必把第一天的观测重新读一遍。只要保留上一时刻的 $`\mathbf N`$ 和 $`\mathbf u`$，就能继续加。这是最简单的序贯最小二乘（SLS）。

若静态 PPP 还估计每秒独立的钟差，钟差就必须另设参数或先消元。接收机静止只说明位置不变。

## 4.1.3 EKF 的状态传播与过程噪声

写出状态转移和观测模型

```math
\mathbf x_k=f(\mathbf x_{k-1})+\mathbf w_k,
\qquad
\mathbf y_k=h(\mathbf x_k)+\boldsymbol\varepsilon_k.
```

设两种噪声独立，协方差为 $`\mathbf Q_k`$ 和 $`\boldsymbol\Sigma_k`$。EKF 先预测

```math
\hat{\mathbf x}_k^-=f(\hat{\mathbf x}_{k-1}^+),\qquad
\mathbf C_k^-=\mathbf F_k\mathbf C_{k-1}^+\mathbf F_k^T+\mathbf Q_k.
```

这里 $`\mathbf F_k`$ 是 $`f`$ 对上一状态的偏导。固定参数模型 $`f(\mathbf x)=\mathbf x`$ 对应 $`\mathbf F=\mathbf I`$、$`\mathbf Q=\mathbf 0`$。采用相同先验、相同线性模型和相同观测权重时，这样的 KF 更新就给出前面的 SLS 解。对非线性模型还需保证线性化基准一致。

在 $`\mathbf F=\mathbf I`$ 的情况下取非零 $`\mathbf Q`$，模型就允许状态随时间随机游走。PPP 中常用这一模型描述 ZWD。

## 4.1.4 从加权最小二乘推导卡尔曼增益

只看第 $`k`$ 个历元，先省略下标。令

```math
\delta\mathbf x=\mathbf x-\hat{\mathbf x}^-,
\qquad
\boldsymbol\ell=\mathbf y-h(\hat{\mathbf x}^-).
```

预测给了一个带精度的初值，GNSS 又给了一组新观测。把这两份信息上下排好

```math
\begin{bmatrix}\mathbf 0\\\boldsymbol\ell\end{bmatrix}
\approx
\begin{bmatrix}\mathbf I\\\mathbf H\end{bmatrix}\delta\mathbf x,
\qquad
\mathbf W=\mathrm{diag}\big((\mathbf C^-)^{-1},\boldsymbol\Sigma^{-1}\big).
```

第一组希望改正数别太大，第二组希望改正以后能符合 GNSS。直接按加权 LS 写法方程

```math
\big[(\mathbf C^-)^{-1}+\mathbf H^T\boldsymbol\Sigma^{-1}\mathbf H\big]\delta\mathbf x
=\mathbf H^T\boldsymbol\Sigma^{-1}\boldsymbol\ell.
```

使用矩阵求逆引理，改正数可写成

```math
\delta\mathbf x=
\underbrace{\mathbf C^-\mathbf H^T
(\mathbf H\mathbf C^-\mathbf H^T+\boldsymbol\Sigma)^{-1}}_{\mathbf K}
\boldsymbol\ell.
```

这就是 EKF 的一次观测更新。若想检查这个等式，可以把右侧代回法方程，左边会化简成 $`\mathbf H^T\boldsymbol\Sigma^{-1}\boldsymbol\ell`$。

## 4.1.5 因子图保留的历元状态

预测之前的状态也可以暂时留在未知数列表里。把 $`\mathbf x_k-f(\mathbf x_{k-1})`$ 当作期望为零、协方差为 $`\mathbf Q_k`$ 的残差，就得到一个连接相邻状态的因子。若某个量严格不变，可以直接共享同一个变量，避免对零方差求逆。

| 方法 | 通常保留什么 | 新数据到来后可以改什么 |
|---|---|---|
| 逐历元独立 LS | 当前观测和参数 | 当前解 |
| 固定参数 SLS | 累积法方程或等价估计 | 共同参数 |
| 标准前向 EKF | 当前状态和协方差 | 当前状态，包括持续跟踪的模糊度 |
| 固定滞后平滑 | 窗口内状态和窗口外传来的先验 | 窗口内的历史状态和当前状态 |
| 全批次平滑 | 整段数据的状态和约束 | 整段轨迹 |

因子图描述哪些变量被哪些方程联系起来。消去哪些变量、是否回代、哪些观测可以重新线性化，才决定最后实现的是滤波还是平滑。后文用 FGO 指导航中常见的多历元因子图优化。

纯动态 PPP 即使没有位置运动约束，相邻历元的载波也可能通过同一弧段的模糊度耦合。第 4.2 篇用两历元数据复算这项联系。

---

[第 4 章 因子图优化（FGO）](FGO-Home) · [第 3 章 EKF](EKF-01-KF-and-EKF-Derivation) · [下一篇 4.2 两历元 PPP 联合平差](FGO-02-Two-Epoch-PPP)
