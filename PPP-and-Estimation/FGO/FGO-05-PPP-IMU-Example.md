# 4.5 PPP/IMU 手算与 KF 对照

[上一篇 4.4](FGO-04-Uncombined-PPP) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.6](FGO-06-IMU-Preintegration)

<a name="7-一维运动约束与-pppimu-紧组合"></a>
<a name="fgo-4-5-1"></a>

## 4.5.1 一维运动约束与 PPP/IMU 紧组合

从纯 PPP 转到 PPP/IMU 时，先看 IMU 带来的历元间联系。

<a name="71-ekf-中的-imu-预测与-gnss-更新"></a>
<a name="fgo-4-5-1-1"></a>

### 4.5.1.1 EKF 中的 IMU 预测与 GNSS 更新

以手机或车载设备采集的数据为例。

- GNSS 采样率为 1 Hz。
- IMU 采样率为 100 Hz。

传统 EKF 的处理过程为

```mermaid
flowchart TB
    A["历元 1 PPP/IMU 更新"]
    B["100 次 IMU 机械编排和协方差传播"]
    C["历元 2 状态预测"]
    D["GNSS 伪距和载波更新"]
    E["历元 2 PPP/IMU 更新"]
    F["继续处理下一秒 IMU"]
    A --> B --> C --> D --> E --> F
```

IMU 主要参与时间更新，GNSS 主要参与观测更新。

<a name="72-将-imu-递推写成历元间约束"></a>
<a name="fgo-4-5-1-2"></a>

### 4.5.1.2 将 IMU 递推写成历元间约束

先取一维运动。

假设车辆在一个方向上运动，已知初始位置、速度和加速度。

按匀加速运动关系写出

```math
p_2=p_1+v_1\Delta t+\frac{1}{2}a\Delta t^2
```

```math
v_2=v_1+a\Delta t
```

在传统 EKF 中，这些公式用于预测下一个历元的位置和速度。

放到 FGO 中，把各项移到等号同一侧。

```math
\boxed{
r_p=
p_2-p_1-v_1\Delta t-\frac{1}{2}a\Delta t^2
}
```

```math
\boxed{
r_v=
v_2-v_1-a\Delta t
}
```

理论上，如果位置、速度和加速度完全准确，这两个残差都应该等于零。

因此把这两个残差作为约束方程，和其他观测一起做最小二乘平差。

这两条约束构成一维算例中的 IMU 因子。

---

<a name="73-手算-pppimu-并对照-kf"></a>
<a name="fgo-4-5-1-3"></a>

### 4.5.1.3 手算 PPP/IMU 并对照 KF

假设 GNSS 的位置观测为

| 参数 | 数值 | 标准差 |
|---|---:|---:|
| 第一个历元 GNSS 位置 | 0 m | 1 m |
| 第二个历元 GNSS 位置 | 12 m | 1 m |
| IMU 推算的两历元位移 | 10 m | 0.1 m |

为了单独看 IMU 对结果的影响，把已知初速度、姿态等条件下的惯性推算简化成一条独立位移观测。

这样得到三个方程。

```math
\begin{aligned}
0&=p_1+\varepsilon_1\\
12&=p_2+\varepsilon_2\\
10&=p_2-p_1+\varepsilon_3
\end{aligned}
```

写成矩阵形式。

```math
\begin{bmatrix}
0\\
12\\
10
\end{bmatrix}
=\begin{bmatrix}
1&0\\
0&1\\
-1&1
\end{bmatrix}
\begin{bmatrix}
p_1\\
p_2
\end{bmatrix}
+
\boldsymbol{\varepsilon}
```

权阵为

```math
\mathbf{P}=
\begin{bmatrix}
1&0&0\\
0&1&0\\
0&0&100
\end{bmatrix}
```

法方程为

```math
\begin{bmatrix}
101&-100\\
-100&101
\end{bmatrix}
\begin{bmatrix}
p_1\\
p_2
\end{bmatrix}
=\begin{bmatrix}
-1000\\
1012
\end{bmatrix}
```

求解得到

```math
\boxed{
\begin{aligned}
\hat p_1&=0.995\ \mathrm{m}\\
\hat p_2&=11.005\ \mathrm{m}
\end{aligned}
}
```

两个历元的位移为

```math
\Delta p=10.010\ \mathrm{m}
```

保持相同的观测和条件，再用标准 Kalman Filter 计算一次。

<a name="用-kf-复算"></a>
<a name="fgo-4-5-1-3-1"></a>

#### 4.5.1.3.1 用 KF 复算

第一个历元

```math
\hat p_1=0,\qquad C_1=1
```

IMU 预测

```math
\hat p_2^-=0+10=10
```

```math
C_2^-=1+0.1^2=1.01
```

Kalman Gain 为

```math
K=\frac{1.01}{1.01+1}=0.50249
```

观测更新

```math
\hat p_2^+=10+0.50249(12-10)
```

```math
\boxed{\hat p_2^+=11.005\ \mathrm{m}}
```

把各方法的结果并排比较。

| 方法 | 历元 1 位置 | 历元 2 位置 |
|---|---:|---:|
| 独立 GNSS | 0.000 m | 12.000 m |
| KF 前向滤波 | 0.000 m | 11.005 m |
| FGO 联合优化 | 0.995 m | 11.005 m |
| KF + RTS 后向平滑 | 0.995 m | 11.005 m |

**FGO 和 KF 对最新历元的估计结果完全一样。**

回到第一个历元，FGO 用第二个历元的信息对原来的位置估计作了修正。

这也说明，在相同的线性高斯模型、相同的观测、相同的先验条件下，FGO 并不会凭空产生额外的信息。KF 加上适当的后向平滑，同样能够获得联合最优结果。

---

[上一篇 4.4](FGO-04-Uncombined-PPP) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.6](FGO-06-IMU-Preintegration)
