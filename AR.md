# GNSS 模糊度固定与 LAMBDA

[Wiki 首页](Home)

模糊度固定（Ambiguity Resolution，AR）从浮点模糊度 $\hat{\boldsymbol a}$ 及其协方差 $Q_a$ 出发。整数最小二乘（ILS）按加权距离给整数候选排序。LAMBDA 先做整数约化，再逐层求解 ILS。通过候选检验后，才能用整数约束更新位置和其他状态。

阅读时需要了解 GNSS 载波相位、最小二乘和协方差。这里从已经具备整数性质的模糊度入手。RTK 常以双差模糊度为例，PPP-AR 则需要在正确的相位偏差和基准下恢复整数性质。

## 学习顺序

1. [整数估计与搜索范围](AR-Integer-Estimation) · 从同一个二维浮点解出发，比较 IR、IB 和 ILS，再用椭球投影验证最优和次优整数。
2. [条件估计与逐层搜索](AR-Conditional-Search) · 把二维马氏距离分解成非负的逐层代价，并用固定上界比较两种搜索顺序。
3. [LAMBDA 整数约化](AR-LAMBDA-Reduction) · 用幺模变换保持整数格和距离，再由 LDL 分解、整数 Gauss 变换和相邻置换构造 Z。
4. [LAMBDA 完整算例](AR-LAMBDA-Example) · 手算从置换、Gauss 变换到反变换的全过程，并对照四种搜索策略的检验次数。
5. [模糊度检验与位置更新](AR-Validation) · 从最佳两组候选计算 Ratio、GLR 和 VSD，了解 PAR、BIE 和固定解的位置更新。
6. [RTKLIB 源码与复现实验](AR-RTKLIB) · 把数学步骤映射到 RTKLIB 的 lambda.c，用 Python 枚举复现主算例。

## 用同一个二维算例串起搜索、约化和检验

$$
\hat{\boldsymbol a}=\begin{bmatrix}2.1\\21.2\end{bmatrix},\qquad
Q_a=\begin{bmatrix}1&10\\10&100.04\end{bmatrix},\qquad C=4
$$

1. **搜索范围** 先用椭球的轴投影列出 160 个整数组合，再用条件距离剪枝。交换两个模糊度的搜索顺序，可将外层范围内的分支数从 40 减到 4。
2. **整数约化** 构造 $z_1=a_1$、$z_2=a_2-10a_1$，把外层范围内的分支数减到 1。最优与次优候选仍是 $(2,20)$ 和 $(3,30)$，对应距离为 1.01 和 1.81。
3. **候选检验** 计算 $R_2/R_1\approx1.79$。若示例采用 Ratio 阈值 3，最优候选会被拒绝。
4. **独立复现** 运行 [Python 实验](AR-RTKLIB)，核对固定上界下四种方法的完整向量距离检验次数 160、43、7、4，以及返回的三个候选。

$C=4$ 是该教学算例的搜索距离平方上界。本文统一采用列向量、$Q=L^\mathsf{T}DL$ 和 $\hat{\boldsymbol z}=Z^\mathsf{T}\hat{\boldsymbol a}$。各二维算例使用构造数据。
