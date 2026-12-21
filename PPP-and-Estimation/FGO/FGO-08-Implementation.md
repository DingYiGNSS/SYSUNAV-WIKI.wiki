# 4.8 EKF 对照、代码与学习路线

[上一篇 4.7](FGO-07-Sliding-Window) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.9](FGO-09-Multi-Epoch-Estimation)

<a name="12-ekf-与-fgo-的数学关系"></a>
<a name="fgo-4-8-1"></a>

## 4.8.1 EKF 与 FGO 的数学关系

<a name="121-将-ekf-的观测更新写成最小二乘"></a>
<a name="fgo-4-8-1-1"></a>

### 4.8.1.1 将 EKF 的观测更新写成最小二乘

从 EKF 预测得到的状态和协方差写起。

```math
\hat{\mathbf{x}}_k^-,\quad\mathbf{C}_k^-
```

再加入一组新的 GNSS 观测。

```math
\mathbf{y}_k=h(\mathbf{x}_k)+\boldsymbol{\varepsilon}_k
```

把 EKF 的预测结果当作一组先验观测。

```math
\mathbf{x}_k\approx\hat{\mathbf{x}}_k^-
```

观测项和先验项合在一起，得到下面的优化问题。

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

利用矩阵求逆引理，可以将它整理成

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

这样就回到了 EKF 的观测更新公式。

**从优化角度看，EKF 的一次观测更新就是带先验约束的线性化加权最小二乘。**

<a name="122-标准-ekf-与滑窗-fgo-的对照"></a>
<a name="fgo-4-8-1-2"></a>

### 4.8.1.2 标准 EKF 与滑窗 FGO 的对照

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

<a name="13-fgo-定位精度可能改善的条件"></a>
<a name="fgo-4-8-2"></a>

## 4.8.2 FGO 定位精度可能改善的条件

结合既有 Smartphone PPP/IMU 实验，从重线性化、粗差、周跳和失锁恢复四方面对照论文中报告的精度差异。

<a name="131-历史观测重新线性化"></a>
<a name="fgo-4-8-2-1"></a>

### 4.8.2.1 历史观测重新线性化

例如车辆在城市峡谷中，某一个历元的位置误差很大。

EKF 在错误较大的位置进行线性化，并将结果传递给下一个历元。

FGO 在获得后续更好的观测之后，可以重新修改之前的位置，并重新计算之前的 Jacobian。

这一点对于 IMU 姿态、视觉、LiDAR 等强非线性观测尤其有意义。

但对于已经具有较好初值的普通 PPP 几何距离模型，重新线性化带来的提升可能有限。

<a name="132-历史粗差的重新定权"></a>
<a name="fgo-4-8-2-2"></a>

### 4.8.2.2 历史粗差的重新定权

假设手机在城市峡谷中，某颗卫星存在 NLOS，伪距误差为 30 m。

标准 EKF 在当前历元可能没有成功检测出这个异常观测，导致位置、钟差、电离层等参数受到污染。

FGO 可以在后续历元获得更多信息后，重新检查这一条历史观测的残差，并结合 Huber、Cauchy 等鲁棒核函数重新定权。

```math
J=\sum_i \rho\bigl(\mathbf{r}_i^T\,\mathbf{R}_i^{-1}\,\mathbf{r}_i\bigr)
```

当然，EKF 也可以实现鲁棒估计。FGO 的便利之处在于窗口内的历史观测可以反复参与判断。

<a name="133-周跳判断与模糊度重置"></a>
<a name="fgo-4-8-2-3"></a>

### 4.8.2.3 周跳判断与模糊度重置

把这个问题和之前的 CEPPP 与手机周跳探测放在一起看。

假设某颗卫星在第 3 个历元出现 LLI，仅凭 LLI 还无法确定是否发生了周跳。

先列出两种模型。

| 假设 | 模糊度处理 |
|---|---|
| H0：没有周跳 | 前后历元共享同一个模糊度 |
| H1：发生周跳 | 第 3 个历元开始建立新的模糊度 |

也可以进一步把周跳量写成显式参数。

```math
B_{k+1}=B_k+\lambda\Delta N_k
```

其中 $`\Delta N_k`$ 表示可能发生的整周跳变。

这样就可以利用窗口内周跳前后的观测、IMU 约束以及模糊度信息来辅助判断。

H1 增加了自由参数。比较残差平方和时，还要结合统计检验、模型复杂度和整数约束判断。

这个问题可在智能手机 PPP 实验中继续核对。

<a name="134-用恢复后的-gnss-观测修正失锁轨迹"></a>
<a name="fgo-4-8-2-4"></a>

### 4.8.2.4 用恢复后的 GNSS 观测修正失锁轨迹

例如车辆经过隧道。

- 第 1～10 秒，GNSS 正常。
- 第 11～20 秒，GNSS 完全失锁。
- 第 21 秒，GNSS 恢复。

EKF 在第 21 秒进行 GNSS 观测更新，可以修正当前的位置和 IMU 零偏估计。

如果 FGO 的窗口覆盖整个隧道区间，第 21 秒恢复的 GNSS 观测还可以通过 IMU 因子，重新调整第 11～20 秒的轨迹。

可以用之前的 Toronto 车载隧道数据对照这种情况。

若目标是严格实时定位，在相同信息条件下比较两种方法，只比较当前时刻的输出。利用恢复后观测得到的平滑轨迹另作对照。

---

<a name="14-在已有-ppp-代码中实现多历元平差"></a>
<a name="fgo-4-8-3"></a>

## 4.8.3 在已有 PPP 代码中实现多历元平差

在现有 PPP 代码上用 Eigen 写一个基本的多历元联合最小二乘，GTSAM 和 Ceres 留到后续实现。

伪代码按历元组织。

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

实际实现时，先判断周跳并选择对应的模糊度弧段，再创建载波因子，在首次优化前加入必要的先验约束。姿态采用旋转增量更新。

回到现有的 PPP 程序，主要改动落在三处。

1. 将单历元状态向量扩展为多历元状态向量。
2. 将时间更新模型转换为历元间的约束方程。
3. 增加滑动窗口管理和边缘化。

卫星位置计算、精密产品处理、误差改正、观测方程和定权模型大多可以沿用。

---

<a name="15-fgo-学习与复算顺序"></a>
<a name="fgo-4-8-4"></a>

## 4.8.4 FGO 学习与复算顺序

以现有的 PPP 和 PPP/IMU 代码为起点，按下列顺序把推导接到程序里。

| 阶段 | 学习内容 | 目标 |
|---|---|---|
| 第一阶段 | 两历元一维 LS | 理解联合估计和共享参数 |
| 第二阶段 | 三历元 SPP-FGO | 理解运动约束和稀疏矩阵 |
| 第三阶段 | 双频 PPP-FGO | 理解模糊度共享、电离层和对流层约束 |
| 第四阶段 | Sliding Window | 理解 Schur 补和边缘化 |
| 第五阶段 | PPP/Doppler-FGO | 理解位置与速度的历元间联系 |
| 第六阶段 | PPP/IMU-FGO | 理解预积分和零偏估计 |
| 第七阶段 | GTSAM、Ceres | 学习高效的工程实现 |

把下面三份资料和对应的推导放在一起。

- 用 GTSAM 的入门算例对照因子图和非线性最小二乘的关系。[GTSAM 官方因子图入门教程](https://gtsam.org/tutorials/intro.html)
- 回查 IMU 预积分的测量模型和残差方程时，用 Forster 等人的推导对照符号。[IMU Preintegration 论文](https://arxiv.org/abs/1512.02363)
- 到 GNSS 精密定位与多传感器融合的程序实现时，再对照 GICI-LIB。[GICI-LIB 论文](https://arxiv.org/abs/2306.13268) [⁷](https://gtsam.org/tutorials/intro.html) [⁸](https://arxiv.org/abs/1512.02363) [⁹](https://arxiv.org/abs/2306.13268)

---

<a name="16-lsslsekf-与-fgo-的估计过程"></a>
<a name="fgo-4-8-5"></a>

## 4.8.5 LS、SLS、EKF 与 FGO 的估计过程

**LS**

利用当前历元的观测值，估计当前历元的参数。

**SLS**

将历史观测提供的信息累积起来，不断更新一组共同的待估参数。

**EKF**

通过运动模型预测当前状态，将历史信息保存在预测状态和协方差中，再利用当前观测进行更新。

**FGO**

保留多个历元的待估参数，将所有观测模型、运动模型和先验信息转换为带有权重的约束方程，统一进行联合优化。

将上面的 FGO 估计过程写成一个目标函数。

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

**接下来沿着目标函数核对多历元参数的组织、历元间约束以及历史信息的保留和消元。**

---

[上一篇 4.7](FGO-07-Sliding-Window) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.9](FGO-09-Multi-Epoch-Estimation)
