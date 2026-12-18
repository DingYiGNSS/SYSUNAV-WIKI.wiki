[上一篇 4.4](FGO-04-Uncombined-PPP) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.6](FGO-06-IMU-Preintegration)

# 7. 第二个实际案例：如何使用 FGO 做 PPP/IMU 紧组合？

相比纯 PPP，我认为 PPP/IMU 更适合理解 FGO 的优势。

因为 IMU 天然就可以在不同历元之间建立联系。

## 7.1 先回忆传统 PPP/IMU EKF

假设我们使用手机或者车载设备采集数据。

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

那么 FGO 怎么处理？

## 7.2 FGO 把 IMU 递推方程变成观测约束

先从最简单的一维运动开始。

假设车辆在一个方向上运动，已知初始位置、速度和加速度。

根据高中物理，

```math
p_2=p_1+v_1\Delta t+\frac{1}{2}a\Delta t^2
```

```math
v_2=v_1+a\Delta t
```

在传统 EKF 中，这些公式用于预测下一个历元的位置和速度。

在 FGO 中，只需要把它们移到等号的一边。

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

因此我们可以将其作为两条约束方程参与最小二乘平差。

这就是最简单的 IMU Factor。

---

## 7.3 再举一个可以手算的 PPP/IMU 例子

假设 GNSS 的位置观测为

| 参数 | 数值 | 标准差 |
|---|---:|---:|
| 第一个历元 GNSS 位置 | 0 m | 1 m |
| 第二个历元 GNSS 位置 | 12 m | 1 m |
| IMU 推算的两历元位移 | 10 m | 0.1 m |

这里为了单独展示 IMU 的作用，将已知初速度、姿态等条件下的惯性推算简化为一条独立位移观测。

建立三个方程。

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

现在我们看一下相同条件下，标准 Kalman Filter 会得到什么结果。

### 使用 KF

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

对比结果。

| 方法 | 历元 1 位置 | 历元 2 位置 |
|---|---:|---:|
| 独立 GNSS | 0.000 m | 12.000 m |
| KF 前向滤波 | 0.000 m | 11.005 m |
| FGO 联合优化 | 0.995 m | 11.005 m |
| KF + RTS 后向平滑 | 0.995 m | 11.005 m |

这里有一个非常重要的发现。

**FGO 和 KF 对最新历元的估计结果完全一样。**

FGO 的优势体现在利用第二个历元的信息重新修正了第一个历元。

这也说明，在相同的线性高斯模型、相同的观测、相同的先验条件下，FGO 并不会凭空产生额外的信息。KF 加上适当的后向平滑，同样能够获得联合最优结果。

---

[上一篇 4.4](FGO-04-Uncombined-PPP) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.6](FGO-06-IMU-Preintegration)
