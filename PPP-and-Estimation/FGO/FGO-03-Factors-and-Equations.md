# 4.3 从因子图到法方程

[PPP 与参数估计](PPP-and-Estimation) · [第 4 章 因子图优化（FGO）](FGO-Home) · [上一篇 4.2](FGO-02-Two-Epoch-PPP) · [下一篇 4.4](FGO-04-Uncombined-PPP)

我沿用第 4.2 篇第二历元的相位 $`L_2=110`$ m。它只涉及 $`x_2`$ 与 $`B`$，所以这个因子只访问两个未知量。整张图的规模变大时，这条观测仍只填这两列。

## 4.3.1 因子和参数在设计矩阵中的对应

| 因子图或程序中的名称 | 对应的平差概念 | 第二秒相位的例子 |
|---|---|---|
| Variable / Key | 未知量或未知量的编号 | $`x_2,B`$ |
| Factor | 对相关变量的一组带权约束 | $`L_2=x_2+B+\varepsilon`$ |
| Edge | 方程依赖哪个变量 | 分别连到 $`x_2`$ 和 $`B`$ |
| Noise model | 观测协方差或等价权重 | $`\sigma_L=0.01`$ m |
| Residual | 当前观测与模型的差 | $`110-x_2-B`$ |
| Jacobian | 模型或残差的偏导，取决于约定 | 观测函数对局部参数的偏导为 $`[1,1]`$ |
| Prior factor | 已有估计及其不确定性 | 上一窗口留下的联合约束 |

一元因子（unary）连接一个变量块，二元因子（binary）连接两个变量块。一个三维位置可以是一整个变量块。因此一元因子也可能有很多个标量残差。

## 4.3.2 残差和加权目标函数

对独立的标量观测，最简单的规则是先把每条残差除以自己的标准差，再平方求和。

```math
J=x_1^2+\frac{(100-x_1-B)^2}{0.01^2}
+(12-x_2)^2+\frac{(110-x_2-B)^2}{0.01^2}.
```

如果伪距差了 1 m，相当于差一个标准差。如果相位差了 1 m，相当于差一百个标准差。它们对代价的贡献分别是 1 和 10000。

对于一组相关观测，使用

```math
\|\mathbf r\|_{\boldsymbol\Sigma}^{2}
\equiv\mathbf r^T\boldsymbol\Sigma^{-1}\mathbf r.
```

若 $`\boldsymbol\Sigma=\mathbf L\mathbf L^T`$，解三角方程 $`\mathbf L\tilde{\mathbf r}=\mathbf r`$，就得到白化残差。此时 $`\|\tilde{\mathbf r}\|^2=\mathbf r^T\boldsymbol\Sigma^{-1}\mathbf r`$。设计矩阵也要用相同方式白化。

> 如果相邻的两条差分观测共用了同一条原始相位，噪声一般相关。把它们当作两条独立观测会改变定权。可以把相关残差放进同一因子，使用完整协方差。

## 4.3.3 从贝叶斯公式推导 MAP

给定所有观测 $`\mathbf Y`$，希望找到最可能的一组参数 $`\mathbf X`$。贝叶斯公式把后验拆成先验与似然。假设在给定状态后各观测块条件独立，

```math
p(\mathbf X\mid\mathbf Y)\propto
p(\mathbf X)\prod_i p(\mathbf y_i\mid\mathbf X_i).
```

$`\mathbf X_i`$ 只是第 $`i`$ 个因子真正用到的那几个变量。高斯噪声、给定且与状态无关的协方差对应

```math
p(\mathbf y_i\mid\mathbf X_i)
\propto\exp\left(-\tfrac12\mathbf r_i^T
\boldsymbol\Sigma_i^{-1}\mathbf r_i\right).
```

取负对数以后，连乘变为求和。去掉与未知量无关的常数和公共系数，若先验也是高斯，就得到

```math
\hat{\mathbf X}=\arg\min_{\mathbf X}
\left(\|\mathbf r_0\|_{\boldsymbol\Sigma_0}^{2}
+\sum_i\|\mathbf r_i\|_{\boldsymbol\Sigma_i}^{2}\right).
```

这就是最大后验估计（MAP）在上述假设下的加权最小二乘形式。若同时估计噪声方差，概率密度中的归一化项可能也依赖待估参数，就不能照搬这一步。

## 4.3.4 非线性观测的线性化与法方程

令 $`\mathbf X^{(j)}`$ 是当前近似值，$`\delta\mathbf X`$ 是改正数。先只看普通欧氏参数。对每个观测函数求偏导

```math
\mathbf H_i=\left.\frac{\partial h_i}{\partial\mathbf X_i}\right|_{\mathbf X_i^{(j)}},
\qquad
\boldsymbol\ell_i=\mathbf y_i-h_i(\mathbf X_i^{(j)}).
```

一阶展开后有 $`\mathbf r_i\approx\boldsymbol\ell_i-\mathbf H_i\delta\mathbf X_i`$。先将各块按全局列号排列。对代价求导

```math
\frac{\partial J}{\partial\delta\mathbf X}
=-2\mathbf H^T\mathbf W
(\boldsymbol\ell-\mathbf H\delta\mathbf X)=\mathbf 0.
```

于是

```math
\boxed{\mathbf H^T\mathbf W\mathbf H\delta\mathbf X
=\mathbf H^T\mathbf W\boldsymbol\ell}.
```

更新近似值并重算残差和偏导，直到改正数或代价变化足够小。这就是高斯牛顿法。若初值较差或几何较弱，可以用 Levenberg–Marquardt 阻尼来控制步长。阻尼无法解决缺少基准导致的不可观问题。

## 4.3.5 单个因子的法方程贡献

设当前 $`[x_1,x_2,B]=[0,12,100]`$ m。第二秒相位的计算值为 112 m，观测值为 110 m，因此 $`\ell=-2`$ m。全局设计行是 $`[0,1,1]`$，权重是 10000。

```math
\Delta\mathbf N=
10000\begin{bmatrix}0&0&0\\0&1&1\\0&1&1\end{bmatrix},
\qquad
\Delta\mathbf u=
\begin{bmatrix}0\\-20000\\-20000\end{bmatrix}.
```

这个因子只填了第 2 和第 3 列对应的块。加上其余三条观测后，完整法矩阵和第 4.2 篇一样，右端项现在表示改正数方程。求得

```math
\delta\mathbf X\approx [0.9999,-0.9999,-1]^T\ \mathrm m.
```

把改正数加回初值就得到上一章的结果。这里观测全是线性的，一次就够了。真实 PPP 的几何距离需要根据更新后的位置重新计算。

## 4.3.6 残差及雅可比的符号

本系列使用 $`\boldsymbol\ell=\mathbf y-h`$ 和 $`\mathbf H=\partial h/\partial\mathbf X`$。有些优化库要求返回残差本身的 Jacobian。若残差定义为 $`\mathbf r=\mathbf y-h`$，就要返回 $`\mathbf J_r=-\mathbf H`$。

```math
\mathbf J_r^T\mathbf W\mathbf J_r\delta\mathbf X
=-\mathbf J_r^T\mathbf W\mathbf r.
```

两套约定给出的改正数一样。调试时把某个参数扰动一个很小的量，用中心差分检查残差偏导，通常比逐行找负号更快。

第 4.4 篇把第 4.2 篇的一维位置 $`x_k`$ 扩展到三维位置、钟差、对流层与电离层。每条观测仍只填它用到的列。

---

[第 4 章 因子图优化（FGO）](FGO-Home) · [上一篇 4.2](FGO-02-Two-Epoch-PPP) · [下一篇 4.4 非差非组合 PPP 因子图](FGO-04-Uncombined-PPP)
