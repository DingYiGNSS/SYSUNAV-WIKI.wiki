# EKF 与自适应随机模型

[返回 PPP 与参数估计](PPP-and-Estimation) · [GNSS/INS 松组合与紧组合](GNSS-INS-Integration)

先从线性 KF 的误差模型推导更新，再把状态和观测在实际运行点线性化，最后用创新和控制变量实验复查 Q、R 与初始化。

## 学习目录

| 章节 | 内容 |
| --- | --- |
| [3.1 随机状态模型、创新与最优增益](EKF-Kalman-Derivation) | 高斯白噪声、预测误差、创新与互协方差、Joseph 形式、迹最小化和手算。 |
| [3.2 从 KF 到 EKF 与 YorkUPPP 矩阵](EKF-YorkU-Implementation) | 非线性线性化、量测行、状态列、48 与 50 个公共槽位的差异，以及验后残差。 |
| [3.3 创新自适应估计与 MI8 调参记录](EKF-IAE-and-Diagnostics) | IAE、MMAE、加速度 PSD、静态和动态切换、两种初始化的历史对照。 |

## OneNote 来源

- **PPP equations.docx** → 「EKF 推导」「EKF」「IAE 推导」「20210629_EKFGNSSintegration重要参数调整心得」「Dataset2:MI8_210602_track1_k.21o」
- **Software.docx** → 「EKF增加矩阵维度总结」
