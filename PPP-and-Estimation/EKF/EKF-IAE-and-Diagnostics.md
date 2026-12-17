# 3.3 创新自适应估计与 MI8 调参记录

[返回 EKF 导读](EKF-and-Adaptive-Stochastic-Models) · [3.2 YorkUPPP 矩阵](EKF-YorkU-Implementation) · [YorkU 数据索引](YorkU-Smartphone-Multi-Sensor-Data)

## 从创新二阶矩反推 R

当模型与量测基准匹配时，验前创新近似零均值，其二阶矩为 S。对截止在 k、长度 L 的窗口，取最近 L 个同类型创新外积的均值。窗口中 H 和 P 可能变化，因此对状态预测贡献也采用同一窗口的均值。

```math
\begin{aligned}
\widehat S_k &= \frac{1}{L}\sum_{j=k-L+1}^{k}\nu_j\nu_j^{\mathsf T}, \\ \widehat R_k &\simeq \widehat S_k-\frac{1}{L}\sum_{j=k-L+1}^{k}H_jP_j^-H_j^{\mathsf T}.
\end{aligned}
```

原笔记在预测贡献近似平稳时用当前历元的 H 与 P 代替其窗口均值，上式把窗口下标统一为 L 个样本。若创新均值持续偏离零，先查卫星钟、信号偏差、时间同步与天线改正，再调整噪声。若换用验后残差，须同步换成验后残差的理论协方差。

| 情形 | 统计和更新方式 |
| --- | --- |
| 卫星或频点每历元变化 | 按码、相位、星座或相同类型的子组统计，保留行 ID。 |
| 窗口方差出现负估计 | 排查观测模型和样本质量，再采用正方差下限或受约束的估计。 |
| 创新成簇离群 | 保存未裁剪统计与用于更新的样本，检查共同钟差、改正中断和周跳。 |
| 需要比较不同维度的历元 | 按创新协方差白化。在线性高斯条件下，归一化创新平方的期望为观测维数。 |

```math
\mathrm{NIS}_k=\nu_k^{\mathsf T}S_k^{-1}\nu_k .
```

原稿的 Q 推导位置仅写到等号，并引用 Mohamed 与 Schwarz 的 INS/GPS 自适应滤波。由预测式和最优增益的更新式可得以下恒等式。

```math
Q_k=P_k^+-F_kP_{k-1}^+F_k^{\mathsf T}+K_kS_kK_k^{\mathsf T}.
```

用同类历元的状态改正外积估计最后一项时，仍须约束 Q 的结构和半正定性，评估系统可观性，并考虑当前 K 依赖假定的 Q/R。仅凭同一组创新方差通常无法联合辨识任意的 Q 和 R。IAE 连续调整噪声参数，MMAE 对一组预设模型按各自的创新似然更新模型概率。

## 白噪声加速度模型

无 IMU 的简化动态模型可用位置和速度组成一轴状态。以连续白噪声加速度驱动速度，PSD 为 qₐ。每个有效历元间隔 Δt 内，噪声到位置和速度的作用对应时间积分。

```math
F_{pv}=\begin{bmatrix}1&\Delta t\\ 0&1\end{bmatrix}
```

```math
\begin{aligned}
Q_{pv}&=q_a\int_0^{\Delta t}\begin{bmatrix}\tau\\ 1\end{bmatrix}
\begin{bmatrix}\tau&1\end{bmatrix}\,\mathrm d\tau \\ &=q_a\begin{bmatrix}\Delta t^3/3&\Delta t^2/2\\ \Delta t^2/2&\Delta t\end{bmatrix}.
\end{aligned}
```

当间隔 2 s、qₐ 为 0.3 m²/s³ 时，位置方差是 0.8 m²，速度方差是 0.6 m²/s²，两个交叉项都是 0.6 m²/s。原笔记的链式赋值示例里，部分 Z 轴速度方差或交叉项写到了位置对角元。复现时逐轴赋值并分别检查位置、速度及成对的交叉项。

## 静态、动态与融合的对照

- **GNSS-only 静态**。关闭位置对速度的传播，保留位置静态先验。若初始速度为零且其初始方差与过程噪声都为零、没有其他传播或约束耦合，速度会保持为零。历史结果与 SLS 数值接近，还应检查是否每历元重置了先验。单位状态转移阵仍会保留前历元的信息。
- **GNSS-only 动态**。位置—速度项使用实际间隔。原笔记中填 1 对应 1 s。缺失历元后仍填 1 会低估传播时间。历史记录尝试过加速度 PSD 100 与大方差 10⁶，复盘应同时查单位、初始协方差和剔除门限。
- **GNSS/INS**。机械编排直接用 IMU 驱动状态传播。零速更新、固定静态位置和屏蔽 IMU 反馈分别改变不同的环节。比较时逐项开关，用同一初值与对齐后的观测，验证关闭 IMU 时是否回到预期的 GNSS 路径。

## 2021 年 6 月 2 日 MI8 两条测线

| 数据与试验 | 笔记记录 | 复盘检查 |
| --- | --- | --- |
| 原始 `MI8_210602_track1.21o` | 约 2–3 分钟静态起步，对照 SLS、EKF-only、EKF-integration。 | 标注初始化结束和开始运动的真实历元。 |
| 去掉起步段的 `MI8_210602_track1_k.21o` | 积分式 PSD 试验中出现连续 epoch reject。 | 定位首次拒绝，查 IMU 初姿态、位置速度 Q 块、标准化创新和卫星集合。 |
| 固定对角 Q 的对照 | 试过位置方差 0.1、速度方差 0.01，交叉项为零。去起步版本记录结果很差。 | 按状态单位核对实际写入值，保留原始时间掩码。 |
| 大位置方差的对照 | 去起步版本尝试把位置过程方差设为 10⁶，其余对应项清零。轨迹稍合理，误差仍偏大。 | 并排报告拒绝率、位置与速度误差。 |

`process_pos_20210602` 是结果分析入口。对照图应同时保留 GNSS、IMU 的时间对齐、运动起点、有效卫星数以及异常历元。原稿另列了粒子滤波路线，用提议分布传播粒子、根据似然更新并归一化权重，再在权重退化时重采样，适用于学习明显非高斯或多峰的估计问题。

## OneNote 来源

- **PPP equations.docx** → 「IAE 推导」「EKFGNSSONLY重要参数调整心得」「EKFGNSSonly于EKFintegration的对比以及静态与动态的问题」「20210629_EKFGNSSintegration重要参数调整心得」「Dataset2:MI8_210602_track1_k.21o」「0630meeting」「0707 meeting」「0714 meeting」「粒子滤波」
- Mohamed 与 Schwarz，*Adaptive Kalman Filtering for INS/GPS*，1999。
