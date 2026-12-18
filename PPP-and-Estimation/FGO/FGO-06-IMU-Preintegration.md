# 4.6 IMU 预积分与紧组合

[上一篇 4.5](FGO-05-PPP-IMU-Example) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.7](FGO-07-Sliding-Window)

<a name="8-从-imu-机械编排到预积分"></a>
<a name="fgo-4-6-1"></a>

## 4.6.1 从 IMU 机械编排到预积分

前面的算例里，把 IMU 推算结果简化成 10 m 的位移观测。

回到原始观测，IMU 直接测得的是比力和角速度。

接下来从 100 Hz 的加速度计和陀螺仪数据出发，推导 GNSS 历元间的约束。

这一步引入 IMU 预积分。

<a name="81-将高频-imu-观测归并到-gnss-历元间"></a>
<a name="fgo-4-6-1-1"></a>

### 4.6.1.1 将高频 IMU 观测归并到 GNSS 历元间

假设 GNSS 为 1 Hz，IMU 为 100 Hz。

两个 GNSS 历元之间有 100 个 IMU 采样间隔。

如果每一个 IMU 时刻都建立一组位置、速度、姿态、零偏参数，那么仅仅一秒钟，就可能额外增加约 1500 个状态自由度。

计算量很大。

先对这一秒内的 IMU 测量值积分，保留三个相对运动量。

| 预积分结果 | 含义 |
|---|---|
| $`\Delta\mathbf{R}_{ij}`$ | 相对姿态变化 |
| $`\Delta\mathbf{v}_{ij}`$ | 比力积分产生的速度增量 |
| $`\Delta\mathbf{p}_{ij}`$ | 比力二次积分产生的位置增量 |

这三个量构成相邻两个 GNSS 关键帧之间的 IMU 预积分观测。

```mermaid
flowchart TB
    A["历元 i 的导航状态"]
    B["100 组 IMU 加速度和角速度"]
    C["IMU 预积分"]
    D["相对旋转 ΔR<br/>速度增量 Δv<br/>位置增量 Δp<br/>协方差 Σ"]
    E["IMU Factor"]
    F["历元 j 的导航状态"]
    B --> C --> D --> E
    A --- E --- F
```

预积分还有另一个重要好处。当 FGO 迭代修改起始位置、速度和姿态时，通常不需要从头重新积分全部 IMU 原始数据。零偏的小幅变化也可以通过 Jacobian 进行一阶修正。[⁵](https://infoscience.epfl.ch/record/221508/files/TRO16_forster.pdf#page=9) [⁶](https://gtsam.org/notes/imu-factor/)

<a name="82-从-imu-机械编排方程开始推导"></a>
<a name="fgo-4-6-1-2"></a>

### 4.6.1.2 从 IMU 机械编排方程开始推导

这里采用局部导航坐标系，暂时略去地球自转和导航系旋转等项。

假设 $`\mathbf{R}_k`$ 表示载体系到导航系的旋转矩阵。

IMU 的测量模型为

```math
\tilde{\boldsymbol{\omega}}_k=
\boldsymbol{\omega}_k+
\mathbf{b}_{g,k}+\mathbf{n}_{g,k}
```

```math
\tilde{\mathbf{a}}_k=
\mathbf{R}_k^T(\mathbf{a}_k-\mathbf{g})
+\mathbf{b}_{a,k}+\mathbf{n}_{a,k}
```

忽略噪声项，离散机械编排方程为

<a name="姿态更新"></a>
<a name="fgo-4-6-1-2-1"></a>

#### 4.6.1.2.1 姿态更新

```math
\mathbf{R}_{k+1}=
\mathbf{R}_k
\mathrm{Exp}
\left[
(\tilde{\boldsymbol{\omega}}_k-\mathbf{b}_g)\Delta t
\right]
```

<a name="速度更新"></a>
<a name="fgo-4-6-1-2-2"></a>

#### 4.6.1.2.2 速度更新

```math
\mathbf{v}_{k+1}=
\mathbf{v}_k+\mathbf{g}\Delta t+
\mathbf{R}_k
(\tilde{\mathbf{a}}_k-\mathbf{b}_a)\Delta t
```

<a name="位置更新"></a>
<a name="fgo-4-6-1-2-3"></a>

#### 4.6.1.2.3 位置更新

```math
\begin{aligned}
\mathbf{p}_{k+1}=&
\mathbf{p}_k+\mathbf{v}_k\Delta t\\
&+\frac12\mathbf{g}\Delta t^2\\
&+\frac12\mathbf{R}_k
(\tilde{\mathbf{a}}_k-\mathbf{b}_a)\Delta t^2
\end{aligned}
```

上面三式沿用 INS 机械编排中姿态、速度和位置的更新关系。

<a name="83-在起始载体系中递推预积分"></a>
<a name="fgo-4-6-1-3"></a>

### 4.6.1.3 在起始载体系中递推预积分

把这段运动表达在起始时刻 $`i`$ 的载体坐标系中。

先初始化

```math
\Delta\mathbf{R}_{ii}=\mathbf{I}
```

```math
\Delta\mathbf{v}_{ii}=\mathbf{0}
```

```math
\Delta\mathbf{p}_{ii}=\mathbf{0}
```

再按每组 IMU 数据依次递推。

```math
\Delta\mathbf{R}_{i,k+1}
=\Delta\mathbf{R}_{ik}
\mathrm{Exp}
[(\tilde{\boldsymbol{\omega}}_k-\mathbf{b}_g)\Delta t]
```

```math
\Delta\mathbf{v}_{i,k+1}
=\Delta\mathbf{v}_{ik}
+
\Delta\mathbf{R}_{ik}
(\tilde{\mathbf{a}}_k-\mathbf{b}_a)\Delta t
```

```math
\begin{aligned}
\Delta\mathbf{p}_{i,k+1}
=&\Delta\mathbf{p}_{ik}
+\Delta\mathbf{v}_{ik}\Delta t\\
&+\frac12\Delta\mathbf{R}_{ik}
(\tilde{\mathbf{a}}_k-\mathbf{b}_a)\Delta t^2
\end{aligned}
```

经过 100 次递推，得到

```math
\Delta\mathbf{R}_{ij},\quad
\Delta\mathbf{v}_{ij},\quad
\Delta\mathbf{p}_{ij}
```

这一步用 IMU 测量值和零偏线性化值完成，起始时刻的绝对位置、速度和姿态留在状态里。

<a name="84-从预积分量构造-imu-因子"></a>
<a name="fgo-4-6-1-4"></a>

### 4.6.1.4 从预积分量构造 IMU 因子

前面从 IMU 数据得出了一组相对运动观测量。

与此同时，FGO 中也有两个历元的待估位置、速度、姿态。

从两组待估参数反算相对运动，再与 IMU 预积分结果比较。

<a name="①-姿态残差"></a>
<a name="fgo-4-6-1-4-1"></a>

#### 4.6.1.4.1 ① 姿态残差

```math
\boxed{
\mathbf{r}_R=
\mathrm{Log}
\left(
\Delta\mathbf{R}_{ij}^{T}
\mathbf{R}_i^T\mathbf{R}_j
\right)
}
```

它代表两个历元估计出来的相对姿态变化，与陀螺仪积分得到的相对姿态变化之间的差异。

这里用 $`\mathrm{Log}`$ 将旋转矩阵之间的误差写成三个旋转误差分量。

<a name="②-速度残差"></a>
<a name="fgo-4-6-1-4-2"></a>

#### 4.6.1.4.2 ② 速度残差

```math
\boxed{
\mathbf{r}_v=
\mathbf{R}_i^T
(\mathbf{v}_j-\mathbf{v}_i-\mathbf{g}\Delta t_{ij})
-\Delta\mathbf{v}_{ij}
}
```

<a name="③-位置残差"></a>
<a name="fgo-4-6-1-4-3"></a>

#### 4.6.1.4.3 ③ 位置残差

```math
\boxed{
\begin{aligned}
\mathbf{r}_p=
\mathbf{R}_i^T
\bigg(
&\mathbf{p}_j-\mathbf{p}_i
-\mathbf{v}_i\Delta t_{ij}\\
&-\frac12\mathbf{g}\Delta t_{ij}^2
\bigg)
-\Delta\mathbf{p}_{ij}
\end{aligned}
}
```

这三个残差统一写成状态推算量和预积分量的差。

```math
\boxed{
\text{残差}=\text{两个历元状态推算的运动量}-\text{IMU测量的运动量}
}
```

除此之外，还需要考虑加速度计和陀螺仪零偏的变化。

<a name="④-加速度计零偏残差"></a>
<a name="fgo-4-6-1-4-4"></a>

#### 4.6.1.4.4 ④ 加速度计零偏残差

```math
\mathbf{r}_{ba}=
\mathbf{b}_{a,j}-\mathbf{b}_{a,i}
```

<a name="⑤-陀螺仪零偏残差"></a>
<a name="fgo-4-6-1-4-5"></a>

#### 4.6.1.4.5 ⑤ 陀螺仪零偏残差

```math
\mathbf{r}_{bg}=
\mathbf{b}_{g,j}-\mathbf{b}_{g,i}
```

最终可以组成一组 15 维残差。

```math
\boxed{
\mathbf{r}_{IMU}=
\begin{bmatrix}
\mathbf{r}_p\\
\mathbf{r}_v\\
\mathbf{r}_R\\
\mathbf{r}_{ba}\\
\mathbf{r}_{bg}
\end{bmatrix}
}
```

对应代价函数为

```math
J_{IMU}=
\mathbf{r}_{IMU}^T
\boldsymbol{\Sigma}_{IMU}^{-1}
\mathbf{r}_{IMU}
```

实际实现时还需要进行预积分协方差传播和零偏修正。也可以采用 9 维预积分因子加独立零偏随机游走因子的形式，具体取决于所采用的噪声模型。

---

<a name="9-pppimu-fgo-的状态因子与目标函数"></a>
<a name="fgo-4-6-2"></a>

## 4.6.2 PPP/IMU-FGO 的状态、因子与目标函数

<a name="91-待估参数"></a>
<a name="fgo-4-6-2-1"></a>

### 4.6.2.1 待估参数

每个历元的待估参数为

```math
\mathbf{x}_k=
\begin{bmatrix}
\mathbf{p}_k\\
\mathbf{v}_k\\
\mathbf{R}_k\\
\mathbf{b}_{a,k}\\
\mathbf{b}_{g,k}\\
b_k\\
Z_k\\
\mathbf{I}_k
\end{bmatrix}
```

再加上跨历元共享的模糊度。

```math
\mathbf{X}=
\begin{bmatrix}
\mathbf{x}_1\\
\mathbf{x}_2\\
\vdots\\
\mathbf{x}_n\\
\mathbf{B}
\end{bmatrix}
```

对于车载或者手机实验，还需要考虑 GNSS 天线与 IMU 之间的杆臂。

```math
\mathbf{p}_{GNSS,k}
=\mathbf{p}_{IMU,k}
+\mathbf{R}_k\mathbf{l}_{IMU}^{GNSS}
```

把这个天线位置代入 PPP 的几何距离。

这样，GNSS 原始观测就可以直接参与 IMU 导航状态的估计。

<a name="92-完整因子图"></a>
<a name="fgo-4-6-2-2"></a>

### 4.6.2.2 完整因子图

```mermaid
flowchart TB
    G1["PPP 伪距与载波 1"] --- X1(("导航及PPP状态 1"))
    G2["PPP 伪距与载波 2"] --- X2(("导航及PPP状态 2"))
    G3["PPP 伪距与载波 3"] --- X3(("导航及PPP状态 3"))

    G1 --- B(("共享模糊度"))
    G2 --- B
    G3 --- B

    X1 --- I1["IMU 预积分 1–2"] --- X2
    X2 --- I2["IMU 预积分 2–3"] --- X3

    X1 --- T1["大气参数约束"] --- X2
    X2 --- T2["大气参数约束"] --- X3

    PR["先验因子"] --- X1

    style B fill:#fce8bd,stroke:#bc811b,color:#333
    style I1 fill:#d4edda,stroke:#39874b,color:#333
    style I2 fill:#d4edda,stroke:#39874b,color:#333
```

把这些量画在同一张图中后，三个历元的联系可以按作用列出来。

| 联系方式 | 作用 |
|---|---|
| 共享模糊度 | 利用连续载波相位 |
| 电离层约束 | 限制电离层的不合理变化 |
| 对流层约束 | 限制 ZWD 的不合理变化 |
| IMU 预积分 | 约束位置、速度、姿态变化 |
| IMU 零偏约束 | 限制传感器零偏漂移 |
| GNSS 伪距和载波 | 提供绝对定位信息及精密测距信息 |

<a name="93-完整目标函数"></a>
<a name="fgo-4-6-2-3"></a>

### 4.6.2.3 完整目标函数

在前面写出的 PPP 目标函数中加入 IMU 因子。

```math
\boxed{
J_{PPP/IMU}
=J_{PPP}
+
\sum_{k=1}^{n-1}
\|\mathbf{r}_{IMU,k,k+1}\|_{\boldsymbol{\Sigma}_{IMU,k}}^2
}
```

再对同一个目标函数做非线性最小二乘优化。

后续加入 LiDAR、相机或 UWB 时，可以沿用这个结构，根据各自的观测模型和噪声模型增加因子。

```math
\begin{aligned}
J_{total}=&J_{prior}+J_{GNSS}+J_{IMU}\\
&+J_{LiDAR}+J_{Camera}+J_{UWB}
\end{aligned}
```

多传感器的观测和约束由此可以放进同一套因子图。

---

[上一篇 4.5](FGO-05-PPP-IMU-Example) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.7](FGO-07-Sliding-Window)
