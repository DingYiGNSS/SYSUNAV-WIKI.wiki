# 4 因子图优化（FGO）

[PPP 与参数估计](PPP-and-Estimation) · [第 3 章 EKF、自适应估计与粒子滤波](EKF-01-KF-and-EKF-Derivation) · [第 5 章 GNSS 模糊度固定与 LAMBDA](AR)

<a name="fgo-chapters"></a>

## 章节目录

| 章节 | 主要内容 |
|---|---|
| [4.1 从 LS、SLS 和 EKF 到 FGO](FGO-01-LS-SLS-EKF) | [普通最小二乘 LS](FGO-01-LS-SLS-EKF#fgo-4-1-1)、[序贯最小二乘 SLS](FGO-01-LS-SLS-EKF#fgo-4-1-2)、[扩展卡尔曼滤波 EKF](FGO-01-LS-SLS-EKF#fgo-4-1-3)、[多历元联合平差](FGO-01-LS-SLS-EKF#fgo-4-1-4) |
| [4.2 两个历元手算 PPP](FGO-02-Two-Epoch-PPP) | [两个历元的 PPP 观测](FGO-02-Two-Epoch-PPP#fgo-4-2-1)、[建立待估参数](FGO-02-Two-Epoch-PPP#fgo-4-2-2)、[建立观测方程](FGO-02-Two-Epoch-PPP#fgo-4-2-3)、[将上面的矩阵画成因子图](FGO-02-Two-Epoch-PPP#fgo-4-2-4) |
| [4.3 因子图与数学推导](FGO-03-Factors-and-Equations) | [因子图中的变量、因子与连接](FGO-03-Factors-and-Equations#fgo-4-3-1)、[从最小二乘推导 FGO 目标函数](FGO-03-Factors-and-Equations#fgo-4-3-2) |
| [4.4 PPP 因子与设计矩阵](FGO-04-Uncombined-PPP) | [五秒稀疏矩阵](FGO-04-Uncombined-PPP#fgo-4-4-0)、[非差非组合 PPP 因子图](FGO-04-Uncombined-PPP#fgo-4-4-1)、[设计矩阵逐行组装](FGO-04-Uncombined-PPP#fgo-4-4-2)、[载波残差与法方程](FGO-04-Uncombined-PPP#fgo-4-4-3)、[信息矩阵与协方差](FGO-04-Uncombined-PPP#fgo-4-4-4)、[稀疏存储与消元填充](FGO-04-Uncombined-PPP#fgo-4-4-5)、[数值复算](FGO-04-Uncombined-PPP#fgo-4-4-6) |
| [4.5 PPP/IMU 手算与 KF 对照](FGO-05-PPP-IMU-Example) | [一维运动约束与 PPP/IMU 紧组合](FGO-05-PPP-IMU-Example#fgo-4-5-1) |
| [4.6 IMU 预积分与紧组合](FGO-06-IMU-Preintegration) | [从 IMU 机械编排到预积分](FGO-06-IMU-Preintegration#fgo-4-6-1)、[PPP/IMU-FGO 的状态、因子与目标函数](FGO-06-IMU-Preintegration#fgo-4-6-2) |
| [4.7 滑动窗口与边缘化](FGO-07-Sliding-Window) | [新历元到来时的滑动窗口更新](FGO-07-Sliding-Window#fgo-4-7-1)、[用舒尔补消元得到边缘化先验](FGO-07-Sliding-Window#fgo-4-7-2) |
| [4.8 EKF 对照、代码与学习路线](FGO-08-Implementation) | [EKF 与 FGO 的数学关系](FGO-08-Implementation#fgo-4-8-1)、[FGO 定位精度可能改善的条件](FGO-08-Implementation#fgo-4-8-2)、[在已有 PPP 代码中实现多历元平差](FGO-08-Implementation#fgo-4-8-3)、[FGO 学习与复算顺序](FGO-08-Implementation#fgo-4-8-4)、[LS、SLS、EKF 与 FGO 的估计过程](FGO-08-Implementation#fgo-4-8-5) |
| [4.9 多历元联合平差与卡尔曼滤波](FGO-09-Multi-Epoch-Estimation) | [把多个历元的 H 叠起来，就得到 FGO 了吗？](FGO-09-Multi-Epoch-Estimation#fgo-4-9-1)、[两历元联合平差怎样推回卡尔曼滤波？](FGO-09-Multi-Epoch-Estimation#fgo-4-9-2)、[状态增广怎样让第三秒的观测修改第一秒的位置？](FGO-09-Multi-Epoch-Estimation#fgo-4-9-3) |
| [4.10 重新线性化与对照实验](FGO-10-Relinearization-and-Experiments) | [EKF 与 FGO 的线性化](FGO-10-Relinearization-and-Experiments#fgo-4-10-1)、[三秒定位算例](FGO-10-Relinearization-and-Experiments#fgo-4-10-1-5)、[收敛与停止条件](FGO-10-Relinearization-and-Experiments#fgo-4-10-1-7)、[UKF 对照](FGO-10-Relinearization-and-Experiments#fgo-4-10-1-9)、[PPP 与 PPP/IMU 非线性](FGO-10-Relinearization-and-Experiments#fgo-4-10-2)、[对照实验与复算](FGO-10-Relinearization-and-Experiments#fgo-4-10-3) |
| [4.11 滑动窗口、iSAM 与 iSAM2](FGO-11-iSAM-and-iSAM2) | [KF 记号与逐秒更新](FGO-11-iSAM-and-iSAM2#kf-notation)、[WLS 与法方程](FGO-11-iSAM-and-iSAM2#ls-model)、[边缘化与边界先验](FGO-11-iSAM-and-iSAM2#sec411-3)、[增量 QR](FGO-11-iSAM-and-iSAM2#sec411-6)、[iSAM2 贝叶斯树](FGO-11-iSAM-and-iSAM2#sec411-7)、[共享模糊度的联合先验](FGO-11-iSAM-and-iSAM2#sec411-9)、[数值复算与附录](FGO-11-iSAM-and-iSAM2#sec411-extra) |
| [4.12 GTSAM 与 PPP/IMU 求解器](FGO-12-GTSAM-and-PPP-IMU) | 从 Eigen 批量平差、共享模糊度消元到 GTSAM、IMU、固定滞后和实现验证 |

[第 4.2 篇的交互示例](FGO-02-Two-Epoch-PPP#fgo-two-epoch-graph) · [数值复算脚本（Python）](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/PPP-and-Estimation/FGO/examples/fgo_check.py)
