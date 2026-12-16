# GNSS 模糊度固定与 LAMBDA

[Wiki 首页](Home)

模糊度固定（Ambiguity Resolution，AR）从浮点模糊度 $`\hat{\boldsymbol a}`$ 及其协方差 $`Q_a`$ 出发。整数最小二乘（ILS）按加权距离给整数候选排序。LAMBDA 先做整数约化，再逐层求解 ILS。通过候选检验后，才能用整数约束更新位置和其他状态。

阅读时需要了解 GNSS 载波相位、最小二乘和协方差。这里从已经具备整数性质的模糊度入手。RTK 常以双差模糊度为例，PPP-AR 则需要在正确的相位偏差和基准下恢复整数性质。

## 学习路线

这 11 章从整数搜索与 LAMBDA 约化讲到候选检验和 RTKLIB 复现实验。

1. [模糊度固定的基本原理与经典方法](AR-Integer-Estimation#chapter-01)
2. [ILS 整数搜索与搜索范围确定](AR-Integer-Estimation#chapter-02)
3. [条件估计与加权平方距离的严格推导](AR-Conditional-Search#chapter-03)
4. [逐层搜索、剪枝与搜索顺序](AR-Conditional-Search#chapter-04)
5. [LAMBDA 整数去相关的数学原理](AR-LAMBDA-Reduction#chapter-05)
6. [LDL 分解与高维条件距离的数学基础](AR-LAMBDA-Reduction#chapter-06)
7. [Z 矩阵的构造：Integer Gauss 与 Permutation](AR-LAMBDA-Reduction#chapter-07)
8. [LAMBDA 完整数值算例：Reduction 到 Search](AR-LAMBDA-Example#chapter-08)
9. [模糊度检验：Ratio、GLR 与 VSD](AR-Validation#chapter-09)
10. [PAR、BIE 与固定后位置更新](AR-Validation#chapter-10)
11. [RTKLIB 源码学习与参考资料](AR-RTKLIB#chapter-11)

## 用同一个二维算例串起搜索、约化和检验

```math
\hat{\boldsymbol a}=\begin{bmatrix}2.1\\21.2\end{bmatrix},\qquad
Q_a=\begin{bmatrix}1&10\\10&100.04\end{bmatrix},\qquad C=4
```

1. **搜索范围** 先用椭球的轴投影列出 160 个整数组合，再用条件距离剪枝。交换两个模糊度的搜索顺序，可将外层范围内的分支数从 40 减到 4。
2. **整数约化** 构造 $`z_1=a_1,\quad z_2=a_2-10a_1`$，把外层范围内的分支数减到 1。最优与次优候选仍是 $`(2,20)`$ 和 $`(3,30)`$，对应距离为 1.01 和 1.81。
3. **候选检验** 计算 $`R_2/R_1\approx1.79`$。若示例采用 Ratio 阈值 3，最优候选会被拒绝。
4. **独立复现** 运行 [Python 实验](AR-RTKLIB)，核对固定上界下四种方法的完整向量距离检验次数 160、43、7、4，以及返回的三个候选。

$`C=4`$ 是该教学算例的搜索距离平方上界。本文使用列向量，并统一采用 $`Q=L^\mathsf{T}DL`$ 和 $`\hat{\boldsymbol z}=Z^\mathsf{T}\hat{\boldsymbol a}`$ 的记号。各二维算例使用构造数据。
