[上一篇 4.6](FGO-06-IMU-Preintegration) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.8](FGO-08-Implementation)

# 10. 每来一个新的历元，FGO 具体怎么运行？

假设我们采用一个 5 秒的 Sliding Window，GNSS 为 1 Hz。

## 第一步，初始化

使用 SPP、PPP 或者已有 EKF 结果，获得位置、速度、姿态、钟差等初值。

建立先验因子。

## 第二步，添加第一个历元

建立第一个历元的状态变量。

添加对应的伪距因子、载波因子等。

## 第三步，第二个历元到来

进行以下操作。

1. 添加第二个历元的待估参数。
2. 添加第二个历元的 PPP 观测因子。
3. 将连续跟踪的卫星连接到已有模糊度节点。
4. 添加电离层、对流层随机游走约束。
5. 对两个历元之间的 IMU 数据进行预积分。
6. 添加 IMU Factor。
7. 联合优化两个历元的参数。

## 第四步，不断增加历元

当第五个历元到来时，联合优化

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

## 第五步，第六个历元到来

此时产生一个问题。

如果一直增加历史历元，计算量会越来越大。

因此需要将第一个历元移出窗口。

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

但第一个历元的观测信息不能直接丢掉，否则 PPP 已经积累的模糊度收敛信息可能会损失。

这就涉及 FGO 中非常重要的一个概念。

**Marginalization（边缘化）。**

---

# 11. Marginalization 边缘化到底是什么？

其实你在学习测量平差时可能已经学过了。

它的核心数学操作就是 Schur Complement（舒尔补）消元。

假设当前法方程为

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

展开第一行。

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

代入第二行。

```math
\begin{aligned}
(&\mathbf{N}_{22}-
\mathbf{N}_{21}\mathbf{N}_{11}^{-1}\mathbf{N}_{12})
\delta\mathbf{x}_2\\
=&\mathbf{u}_2-
\mathbf{N}_{21}\mathbf{N}_{11}^{-1}\mathbf{u}_1
\end{aligned}
```

定义新的法方程。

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

在 FGO 中，可以把涉及被消元变量的历史信息转化为新的 Prior Factor。

是不是和 SLS 非常像？

实际上，在线性高斯条件下，它们都是利用法方程或者等价的信息形式保存历史信息。

需要注意，非线性 FGO 边缘化之后的先验通常固定在当时的线性化点，已经被消除的历史观测无法像窗口内的原始因子一样自由地重新线性化。

---

[上一篇 4.6](FGO-06-IMU-Preintegration) · [第 4 章 因子图优化（FGO）](FGO-Home) · [下一篇 4.8](FGO-08-Implementation)
