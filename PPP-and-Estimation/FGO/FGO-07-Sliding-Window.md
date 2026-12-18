# 4.7 滑动窗口与边缘化

[上一篇 4.6](FGO-06-IMU-Preintegration) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.8](FGO-08-Implementation)

<a name="10-新历元到来时的滑动窗口更新"></a>
<a name="fgo-4-7-1"></a>

## 4.7.1 新历元到来时的滑动窗口更新

先取一个 5 秒的滑动窗口，GNSS 采样率为 1 Hz。

<a name="初始化"></a>
<a name="fgo-4-7-1-1"></a>

### 4.7.1.1 初始化

用 SPP、PPP 或已有 EKF 结果获得位置、速度、姿态和钟差等初值。

再根据初值建立先验因子。

<a name="第一个历元的状态与观测"></a>
<a name="fgo-4-7-1-2"></a>

### 4.7.1.2 第一个历元的状态与观测

先建立第一个历元的状态变量。

再加上对应的伪距因子、载波因子等。

<a name="第二个历元的因子与连接"></a>
<a name="fgo-4-7-1-3"></a>

### 4.7.1.3 第二个历元的因子与连接

第二个历元到来时，按下面的顺序把两组状态连起来。

1. 添加第二个历元的待估参数。
2. 添加第二个历元的 PPP 观测因子。
3. 将连续跟踪的卫星连接到已有模糊度节点。
4. 添加电离层、对流层随机游走约束。
5. 对两个历元之间的 IMU 数据进行预积分。
6. 添加 IMU Factor。
7. 联合优化两个历元的参数。

<a name="窗口内逐步加入历元"></a>
<a name="fgo-4-7-1-4"></a>

### 4.7.1.4 窗口内逐步加入历元

第五个历元到来时，联合优化

```math
\mathbf{X}=
\begin{bmatrix}
\mathbf{x}_1\\
\mathbf{x}_2\\
\mathbf{x}_3\\
\mathbf{x}_4\\
\mathbf{x}_5\\
\mathbf{B}
\end{bmatrix}
```

<a name="第六个历元入窗与旧历元移出"></a>
<a name="fgo-4-7-1-5"></a>

### 4.7.1.5 第六个历元入窗与旧历元移出

如果一直增加历史历元，计算量会越来越大。

在第六个历元入窗时移出第一个历元。

| 当前时间 | 参与优化的历元 |
|---|---|
| 1 s | 1 |
| 2 s | 1、2 |
| 3 s | 1、2、3 |
| 4 s | 1、2、3、4 |
| 5 s | 1、2、3、4、5 |
| 6 s | 2、3、4、5、6 |
| 7 s | 3、4、5、6、7 |
| 8 s | 4、5、6、7、8 |

第一个历元移出后，还要保留它提供的观测信息，避免丢失 PPP 已积累的模糊度收敛信息。

这里用 **Marginalization（边缘化）** 将信息传给窗口中保留的变量。

---

<a name="11-用舒尔补消元得到边缘化先验"></a>
<a name="fgo-4-7-2"></a>

## 4.7.2 用舒尔补消元得到边缘化先验

沿用测量平差中的 Schur Complement（舒尔补）消元。

先写出当前的法方程。

```math
\begin{bmatrix}
\mathbf{N}_{11}&\mathbf{N}_{12}\\
\mathbf{N}_{21}&\mathbf{N}_{22}
\end{bmatrix}
\begin{bmatrix}
\delta\mathbf{x}_1\\
\delta\mathbf{x}_2
\end{bmatrix}
=\begin{bmatrix}
\mathbf{u}_1\\
\mathbf{u}_2
\end{bmatrix}
```

其中

- $`\mathbf{x}_1`$ 为需要移出窗口的参数。
- $`\mathbf{x}_2`$ 为需要保留的参数，包括仍然有效的模糊度。

先展开第一行。

```math
\mathbf{N}_{11}\delta\mathbf{x}_1+
\mathbf{N}_{12}\delta\mathbf{x}_2=
\mathbf{u}_1
```

得到

```math
\delta\mathbf{x}_1=
\mathbf{N}_{11}^{-1}
(\mathbf{u}_1-\mathbf{N}_{12}\delta\mathbf{x}_2)
```

再将结果代入第二行。

```math
\begin{aligned}
(&\mathbf{N}_{22}-
\mathbf{N}_{21}\mathbf{N}_{11}^{-1}\mathbf{N}_{12})
\delta\mathbf{x}_2\\
=&\mathbf{u}_2-
\mathbf{N}_{21}\mathbf{N}_{11}^{-1}\mathbf{u}_1
\end{aligned}
```

整理成新的法方程。

```math
\boxed{
\mathbf{N}_{new}=
\mathbf{N}_{22}-
\mathbf{N}_{21}\mathbf{N}_{11}^{-1}\mathbf{N}_{12}
}
```

```math
\boxed{
\mathbf{u}_{new}=
\mathbf{u}_2-
\mathbf{N}_{21}\mathbf{N}_{11}^{-1}\mathbf{u}_1
}
```

这样，第一个历元的未知数已经被消除了，但是它对剩余变量的影响仍然被保留。

把涉及被消元变量的历史信息转化为新的 Prior Factor。

和 SLS 对照，在线性高斯条件下，两者都通过法方程或等价的信息形式保存历史信息。

在非线性 FGO 中，通常把边缘化先验固定在消元时的线性化点。已消除的历史观测也就无法像窗口内的原始因子那样重新线性化。

---

[上一篇 4.6](FGO-06-IMU-Preintegration) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.8](FGO-08-Implementation)
