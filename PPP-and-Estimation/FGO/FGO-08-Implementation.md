[上一篇 4.7](FGO-07-Sliding-Window) · [第 4 章 因子图优化（FGO）](FGO-Home)

# 12. FGO 和 EKF 的数学关系到底有多近？

这一部分我觉得对你之后做科研尤其重要。

## 12.1 EKF 的观测更新也可以写成最小二乘

假设 EKF 经过预测以后，获得

```math
\hat{\mathbf{x}}_k^-,\quad\mathbf{C}_k^-
```

现在有新的 GNSS 观测。

```math
\mathbf{y}_k=h(\mathbf{x}_k)+\boldsymbol{\varepsilon}_k
```

我们可以将 EKF 的预测结果当做一组先验观测。

```math
\mathbf{x}_k\approx\hat{\mathbf{x}}_k^-
```

于是可以建立如下优化问题。

```math
\boxed{
\begin{aligned}
J=&
\|\mathbf{x}_k-\hat{\mathbf{x}}_k^-\|_{\mathbf{C}_k^-}^2\\
&+\|\mathbf{y}_k-h(\mathbf{x}_k)\|_{\mathbf{R}_k}^2
\end{aligned}
}
```

在预测状态处进行线性化。

令

```math
\delta\mathbf{x}=
\mathbf{x}_k-\hat{\mathbf{x}}_k^-
```

```math
\mathbf{l}=\mathbf{y}_k-h(\hat{\mathbf{x}}_k^-)
```

则

```math
J=
\delta\mathbf{x}^T(\mathbf{C}_k^-)^{-1}\delta\mathbf{x}
+
(\mathbf{l}-\mathbf{H}\delta\mathbf{x})^T
\mathbf{R}^{-1}
(\mathbf{l}-\mathbf{H}\delta\mathbf{x})
```

求偏导得到

```math
\left[
(\mathbf{C}_k^-)^{-1}
+\mathbf{H}^T\mathbf{R}^{-1}\mathbf{H}
\right]\delta\mathbf{x}
=\mathbf{H}^T\mathbf{R}^{-1}\mathbf{l}
```

所以

```math
\delta\mathbf{x}=
\left[
(\mathbf{C}_k^-)^{-1}+
\mathbf{H}^T\mathbf{R}^{-1}\mathbf{H}
\right]^{-1}
\mathbf{H}^T\mathbf{R}^{-1}\mathbf{l}
```

利用矩阵求逆引理，可以证明

```math
\begin{aligned}
&\left[
(\mathbf{C}_k^-)^{-1}+
\mathbf{H}^T\mathbf{R}^{-1}\mathbf{H}
\right]^{-1}
\mathbf{H}^T\mathbf{R}^{-1}\\
=&\mathbf{C}_k^-\mathbf{H}^T
(\mathbf{H}\mathbf{C}_k^-\mathbf{H}^T+\mathbf{R})^{-1}
\end{aligned}
```

右边恰好就是 Kalman Gain。

因此

```math
\boxed{
\delta\mathbf{x}=\mathbf{K}\mathbf{l}
}
```

最终得到了 EKF 的观测更新公式。

所以从优化的角度来看，**EKF 的一次观测更新可以理解为一次带有先验约束的线性化加权最小二乘。**

## 12.2 那么 EKF 和 FGO 真正的区别在哪里？

| 对比维度 | 标准 EKF | 典型滑窗 FGO |
|---|---|---|
| 数学基础 | 递推状态估计 | 联合状态估计 |
| 主要估计对象 | 当前历元 | 窗口内多个历元 |
| 先验信息 | 状态和协方差 | Prior Factor |
| 过程噪声 | 时间更新中的 Q | 状态转移因子的协方差 |
| GNSS 观测 | Measurement Update | GNSS Factor |
| IMU 观测 | 机械编排和预测 | IMU Preintegration Factor |
| 模糊度 | 状态递推 | 跨历元共享或约束 |
| 历史状态修改 | 通常不支持 | 支持 |
| 历史观测重新线性化 | 通常不支持 | 窗口内可以 |
| 非线性迭代 | 标准实现通常一次 | 通常多次 |
| 边缘化 | 每次递推隐式进行 | 显式或增量消元 |
| 计算量 | 通常较小 | 通常较大 |
| 实时性 | 高 | 可以实时运行 |

---

# 13. 为什么有些论文中 FGO 的定位精度比 EKF 好？

结合你之前一直研究的 Smartphone PPP/IMU，我觉得主要有以下几个值得关注的原因。

## 13.1 可以重新线性化历史观测

例如车辆在城市峡谷中，某一个历元的位置误差很大。

EKF 在错误较大的位置进行线性化，并将结果传递给下一个历元。

FGO 在获得后续更好的观测之后，可以重新修改之前的位置，并重新计算之前的 Jacobian。

这一点对于 IMU 姿态、视觉、LiDAR 等强非线性观测尤其有意义。

但对于已经具有较好初值的普通 PPP 几何距离模型，重新线性化带来的提升可能有限。

## 13.2 可以重新评估历史粗差

假设手机在城市峡谷中，某颗卫星存在 NLOS，伪距误差为 30 m。

标准 EKF 在当前历元可能没有成功检测出这个异常观测，导致位置、钟差、电离层等参数受到污染。

FGO 可以在后续历元获得更多信息后，重新检查这一条历史观测的残差，并结合 Huber、Cauchy 等鲁棒核函数重新定权。

```math
J=\sum_i\rho\left(
\mathbf{r}_i^T\mathbf{R}_i^{-1}\mathbf{r}_i
\right)
```

当然，EKF 也可以实现鲁棒估计。FGO 的便利之处在于窗口内的历史观测可以反复参与判断。

## 13.3 可以更方便地处理周跳和模糊度重置

这一点与你之前做的 CEPPP 和手机周跳探测研究非常相关。

假设某颗卫星在第 3 个历元出现 LLI，但你不确定是否真的发生了周跳。

可以考虑两个模型。

| 假设 | 模糊度处理 |
|---|---|
| H0：没有周跳 | 前后历元共享同一个模糊度 |
| H1：发生周跳 | 第 3 个历元开始建立新的模糊度 |

甚至可以进一步显式建立周跳参数。

```math
B_{k+1}=B_k+\lambda\Delta N_k
```

其中 $`\Delta N_k`$ 表示可能发生的整周跳变。

这样就可以利用窗口内周跳前后的观测、IMU 约束以及模糊度信息来辅助判断。

需要注意，H1 增加了自由参数，不能简单地认为哪个模型的残差平方和更小，哪个模型就一定正确。还需要考虑统计检验、模型复杂度以及整数约束。

我认为这对于你的智能手机 PPP 研究是一个值得深入探索的方向。

## 13.4 可以利用 GNSS 恢复后的信息修正失锁期间的轨迹

例如车辆经过隧道。

- 第 1～10 秒，GNSS 正常。
- 第 11～20 秒，GNSS 完全失锁。
- 第 21 秒，GNSS 恢复。

EKF 在第 21 秒进行 GNSS 观测更新，可以修正当前的位置和 IMU 零偏估计。

如果 FGO 的窗口覆盖整个隧道区间，第 21 秒恢复的 GNSS 观测还可以通过 IMU 因子，重新调整第 11～20 秒的轨迹。

这对于你之前的 Toronto 车载隧道数据非常适合做实验。

不过，如果你的研究目标是严格实时定位，只输出当前时刻的位置，就需要公平比较相同信息条件下的结果，避免把利用未来观测的平滑结果直接和实时 EKF 进行比较。

---

# 14. 如果自己写代码，FGO 到底怎么写？

你甚至可以先不使用 GTSAM 或 Ceres。

直接在你现有的 PPP 代码基础上，使用 Eigen 写一个最简单的多历元联合最小二乘。

伪代码如下。

```cpp
// 初始化滑动窗口
Window window;

for (int k = 0; k < numEpochs; k++)
{
    // 1. 添加新的历元状态
    window.addState(initialState[k]);

    // 2. 添加 PPP 观测因子
    for (auto& sat : observations[k])
    {
        addPseudorangeFactor(sat, k);
        addCarrierPhaseFactor(sat, k);

        // 周跳后建立新的模糊度
        if (sat.cycleSlip)
        {
            startNewAmbiguityArc(sat);
        }
    }

    // 3. 添加历元间约束
    if (k > 0)
    {
        addTroposphereFactor(k-1, k);
        addIonosphereFactor(k-1, k);

        // PPP/IMU 紧组合
        preintegrateIMU(k-1, k);
        addIMUFactor(k-1, k);
    }

    // 4. Gauss-Newton 迭代
    for (int iter = 0; iter < maxIter; iter++)
    {
        // 重新计算所有因子的残差和 Jacobian
        buildDesignMatrix(H);
        buildResidualVector(l);
        buildWeightMatrix(P);

        // 建立法方程
        N = H.transpose() * P * H;
        u = H.transpose() * P * l;

        // 求解参数改正数
        dx = N.ldlt().solve(u);

        // 更新窗口内全部状态
        updateAllStates(dx);

        if (converged(dx))
            break;
    }

    // 5. 输出当前历元结果
    outputCurrentState();

    // 6. 边缘化最早的历元
    if (window.size() > maxWindowSize)
    {
        marginalizeOldestState();
    }
}
```

上面是为了说明整体计算流程的伪代码。实际实现时，应当先判断周跳并选择对应的模糊度弧段，再创建载波因子，同时在首次优化前加入必要的先验约束。姿态则需要采用旋转增量更新。

你会发现，真正需要在原有 PPP 代码中进行较大修改的地方主要有三个。

1. 将单历元状态向量扩展为多历元状态向量。
2. 将时间更新模型转换为历元间的约束方程。
3. 增加滑动窗口管理和边缘化。

原有 PPP 中的卫星位置计算、精密产品处理、误差改正、观测方程、定权模型等，大部分都可以继续使用。

---

# 15. 我建议你按照什么顺序学习 FGO？

考虑到你已经有比较成熟的 PPP 和 PPP/IMU 代码，我建议按照下面的顺序学习。

| 阶段 | 学习内容 | 目标 |
|---|---|---|
| 第一阶段 | 两历元一维 LS | 理解联合估计和共享参数 |
| 第二阶段 | 三历元 SPP-FGO | 理解运动约束和稀疏矩阵 |
| 第三阶段 | 双频 PPP-FGO | 理解模糊度共享、电离层和对流层约束 |
| 第四阶段 | Sliding Window | 理解 Schur 补和边缘化 |
| 第五阶段 | PPP/Doppler-FGO | 理解位置与速度的历元间联系 |
| 第六阶段 | PPP/IMU-FGO | 理解预积分和零偏估计 |
| 第七阶段 | GTSAM、Ceres | 学习高效的工程实现 |

相关学习资料可以优先看以下三个。

- [GTSAM 官方因子图入门教程](https://gtsam.org/tutorials/intro.html)，帮助建立因子图与非线性最小二乘之间的联系。
- [Forster 等人的 IMU Preintegration 经典论文](https://arxiv.org/abs/1512.02363)，重点看预积分测量模型和残差方程。
- [GICI-LIB 论文](https://arxiv.org/abs/2306.13268)，适合结合 GNSS 精密定位和多传感器融合的实际实现进行学习。[⁷](https://gtsam.org/tutorials/intro.html) [⁸](https://arxiv.org/abs/1512.02363) [⁹](https://arxiv.org/abs/2306.13268)

---

# 16. 最后，用四句话总结

**LS**

我利用当前历元的观测值，估计当前历元的参数。

**SLS**

我将历史观测提供的信息累积起来，不断更新一组共同的待估参数。

**EKF**

我通过运动模型预测当前状态，将历史信息保存在预测状态和协方差中，再利用当前观测进行更新。

**FGO**

我保留多个历元的待估参数，将所有观测模型、运动模型和先验信息转换为带有权重的约束方程，统一进行联合优化。

对于你而言，最值得记住的就是下面这个公式。

```math
\boxed{
\begin{aligned}
\mathrm{FGO}=&
\text{多历元联合最小二乘}\\
&+\text{历元间约束}\\
&+\text{非线性迭代}\\
&+\text{稀疏矩阵求解}
\end{aligned}
}
```

这是对导航领域典型 FGO 实现的直观概括。

**你已经掌握了 FGO 所需要的大部分数学基础。接下来真正需要学习的是，如何组织多历元的未知参数，如何建立参数之间的联系，以及如何高效地保留和消除历史信息。**

---

[上一篇 4.7](FGO-07-Sliding-Window) · [第 4 章 因子图优化（FGO）](FGO-Home)
