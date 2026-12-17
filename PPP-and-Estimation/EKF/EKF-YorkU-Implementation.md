# 3.2 从 KF 到 EKF 与 YorkUPPP 矩阵

[返回 EKF 导读](EKF-and-Adaptive-Stochastic-Models) · [3.1 KF 推导](EKF-Kalman-Derivation) · [3.3 IAE 与噪声调参](EKF-IAE-and-Diagnostics)

## 线性化点与残差符号

GNSS 几何距离随接收机位置非线性变化。PPP/INS 的机械编排也涉及姿态旋转。先按非线性函数传播状态，再用雅可比传播小误差和协方差。对当前观测，以先验状态计算理论观测以及量测雅可比。

```math
\begin{aligned}
\hat x_k^- &= f_{k-1}(\hat x_{k-1}^+,u_k), \\ F_k&=\left.\frac{\partial f_{k-1}}{\partial x}\right|_{\hat x_{k-1}^+}, \\ H_k&=\left.\frac{\partial h_k}{\partial x}\right|_{\hat x_k^-}, \\ \nu_k&=z_k-h_k(\hat x_k^-).
\end{aligned}
```

位置部分可用接收机到卫星方向的单位向量核对。若模型是卫星位置减接收机位置的范数，模型对接收机坐标的导数带负号。采用观测减模型时，验前创新减去本次改正的观测投影得到线性验后残差。对非线性模型也可用更新后的状态重算理论观测。

```math
\Delta x_k=K_k\nu_k,\qquad r_k^{\mathrm{post}}\simeq\nu_k-H_k\Delta x_k.
```

姿态采用乘法误差时，先把小角度改正注入名义姿态，再按误差定义重置协方差。紧组合的观测可能同时改变 IMU 零偏、斜电离层和模糊度。

## 原笔记的状态、观测与矩阵尺寸

YorkU 笔记列有 38 个接收机相关槽位、10 个 IMU 相关槽位与每颗卫星 5 个槽位。IMU 项包括姿态 3、加计零偏 3、陀螺零偏 3、里程计比例 1。每星项包括斜电离层及最多四频相位模糊度。原预测截图使用 50 个公共槽位，代码更新截图给出 48 个。前者的额外两项在原页未确认，以运行配置和状态 ID 表复核。

```math
n_{\mathrm{notes}}=38+10+5N,\qquad m=\mathrm{NSValid}+\mathrm{NumConstraints}.
```

N 为卫星数。每星双频码相位齐全时，原始观测行数为 4N，三频为 6N，四频为 8N。三频且每星另有一条 GIM 约束时，进入滤波的行数可为 7N。实际运行中缺测和剔除会减少物理观测行，跨星座或先验约束也可能增加行数。若有 12 颗双频卫星、没有额外约束且每星仍预留 5 项，采用 48 个公共槽位时有 108 个状态与 48 行观测。

| 原稿变量或切片 | 数学对象 | 尺寸 |
| --- | --- | --- |
| `Phi` | 状态传播雅可比 F | n×n，同一状态集合 |
| `PX_mat.SubMatrix(1, NPAR, 1, NPAR)` | 活动状态先验或后验 P | n×n |
| `A_mat` 的活动切片 | 量测雅可比 H | m×n |
| `W_mat.Rows(1, NSValid + NumConstraints)` | 创新 ν | m×1 |
| `VX1_mat` | 创新协方差 S | m×m |
| `Kgain` | 增益 K | n×m |
| `dx` | 状态改正 | n×1 |
| `Postfit` | 量测验后残差 | m×1 |

## 按同一历元走查代码

1. 打印活动状态 ID、卫星弧段和观测行标签，对照矩阵切片边界，特别检查 `NSValid` 与约束的起始行。
2. 确认先验写回 `PX_mat` 之后才用当前 `A_mat` 和 R 生成 `VX1_mat`。
3. 用 Cholesky 或适当的分解求解线性系统。对于对称的 S，可解 S 乘 K 的转置等于 C 的转置。原代码显式求逆属于当时的实现。
4. 比较 `dx`、`AX_mat` 和 `Postfit`。重排观测行时同步重排 R 的两轴。重排状态时同步修改 P 的两轴和 H 的列。
5. 用同一历元保存先验方差、验后方差和拒绝标志。失锁后的新弧段按当前初始化模型赋予方差。

## OneNote 来源

- **PPP equations.docx** → 「EKF」「EKF 推导」
- **Software.docx** → 「EKF增加矩阵维度总结」
