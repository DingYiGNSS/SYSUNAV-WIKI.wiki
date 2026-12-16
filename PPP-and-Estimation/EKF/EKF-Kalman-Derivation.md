# 2.1 随机状态模型、创新与最优增益

[返回 EKF 导读](EKF-and-Adaptive-Stochastic-Models) · [2.2 从 KF 到 EKF 与 YorkUPPP 矩阵](EKF-YorkU-Implementation)

## 状态模型与白噪声假设

帽号表示估计值，上标减号与加号分别表示使用当前观测前后的估计。原笔记的 Φ 和 Γ 分别对应状态转移矩阵 F 和过程噪声映射矩阵 G。u 是已知控制输入，z 是实际观测。

```math
\begin{aligned}
x_k &= F_k x_{k-1}+B_k u_k+G_k w_{k-1}, \\ z_k &=H_k x_k+v_k .
\end{aligned}
```

设过程噪声 w、量测噪声 v、初始状态误差互不相关，w 和 v 都是零均值白噪声。Kronecker 符号在两个历元相同时为 1，其他时候为 0。W 用于噪声输入空间，Q 用于状态空间。若程序已经定义离散状态噪声 Q，就以 Q 传播一次。

```math
\begin{aligned}
\operatorname E[w_iw_j^{\mathsf T}]&=W_i\delta_{ij}, \\ \operatorname E[v_i v_j^{\mathsf T}]&=R_i\delta_{ij}, \\ \operatorname E[w_i v_j^{\mathsf T}]&=0,\qquad Q_k=G_k W_{k-1}G_k^{\mathsf T}.
\end{aligned}
```

## 展开先验误差的二阶矩

取条件均值时，过程噪声的期望为零。真值减去预测值得到先验误差。

```math
\begin{aligned}
\hat x_k^-&=F_k\hat x_{k-1}^+ + B_k u_k, \\ e_k^-&=x_k-\hat x_k^- = F_k e_{k-1}^+ + G_k w_{k-1}.
\end{aligned}
```

展开外积有四项。两个混合项分别含上一历元误差与过程噪声的交叉矩，按上述假设为零。其余两项分别来自上一历元后验和本次传播新增的过程噪声。

```math
P_k^-=\operatorname E[e_k^-(e_k^-)^{\mathsf T}]=F_kP_{k-1}^+F_k^{\mathsf T}+Q_k .
```

## 创新和状态误差的互协方差

实际观测减预测观测得到创新 ν。把观测模型代入后，创新由投影后的状态误差与量测噪声组成。交叉项为零时，创新协方差 S 及状态误差与创新的互协方差 C 为

```math
\begin{aligned}
\nu_k &= z_k-H_k\hat x_k^- = H_k e_k^- + v_k, \\ S_k &= \operatorname E[\nu_k\nu_k^{\mathsf T}]=H_kP_k^-H_k^{\mathsf T}+R_k, \\ C_k &= \operatorname E[e_k^-\nu_k^{\mathsf T}]=P_k^-H_k^{\mathsf T}.
\end{aligned}
```

观测有 m 行、状态有 n 项时，S 为 m×m，C 为 n×m。同一条码残差可能同时牵动接收机钟差、斜电离层和位置。在具有先验交叉协方差时，即使状态在这行 H 中的系数为零，也可能被这条观测更新。

## 从更新误差到 Joseph 形式

用待求的 K 将创新映射为状态改正。后验误差由两部分组成，一部分是更新后仍保留的先验误差，另一部分是增益引入的量测噪声。

```math
\begin{aligned}
\hat x_k^+&=\hat x_k^-+K_k\nu_k, \\ e_k^+&=(I-K_kH_k)e_k^- - K_kv_k.
\end{aligned}
```

```math
\begin{aligned}
P_k^+(K_k)={}&(I-K_kH_k)P_k^-(I-K_kH_k)^{\mathsf T}\\ &+K_kR_kK_k^{\mathsf T}.
\end{aligned}
```

## 对迹求导并验证最小值

省略历元下标，先展开 Joseph 式并对 P⁺ 取迹。P⁻ 对称，两个交叉项的迹相同。迹等于各状态均方误差之和。

```math
\begin{aligned}
P^+(K)&=P^- - KC^{\mathsf T}-CK^{\mathsf T}+KSK^{\mathsf T}, \\ J(K)&=\operatorname{tr}(P^-)-2\operatorname{tr}(KC^{\mathsf T})\\ &\quad+\operatorname{tr}(KSK^{\mathsf T}) .
\end{aligned}
```

由迹的循环性质，线性项梯度来自 C，二次项的梯度来自两个 K。S 是对称矩阵，因此两项二次梯度相同。令总梯度为零。

```math
\begin{aligned}
\nabla_K J&=-2C+K(S+S^{\mathsf T})=2(KS-C), \\ K_* S&=C,\qquad K_*=P^-H^{\mathsf T}S^{-1}.
\end{aligned}
```

当 R 正定且 P⁻ 半正定，S 正定。把任意增益写成最优增益加扰动，代回可见任意扰动都会增加一个半正定项。这也说明驻点确为最小值。

```math
P^+(K)=P^+(K_*)+(K-K_*)S(K-K_*)^{\mathsf T}.
```

代入最优增益，在精确算术下得到简化式。数值计算可优先保留 Joseph 形式所显式表达的对称结构。

```math
P^+(K_*)=(I-K_*H)P^- .
```

## 一条码观测的手算

假设这一行只更新一个以米表示的等效距离状态。先验估计为 10 m，先验方差 4 m²。观测为 13 m，观测标准差 1 m，H 为 1。

| 量 | 结果 |
| --- | ---: |
| 创新 | 3 m |
| 创新方差 | 5 m² |
| 增益 | 0.8 |
| 状态改正 | 2.4 m |
| 后验估计 | 12.4 m |
| 验后残差 | 0.6 m |
| 后验方差 | 0.8 m² |

用 Joseph 式复算，两个贡献分别为 0.16 m² 和 0.64 m²。提高观测噪声会降低增益，让观测对本历元估计的影响减小。

## OneNote 来源

- **PPP equations.docx** → 「EKF 推导」「EKF」
