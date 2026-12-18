# 4 因子图优化（FGO）

[PPP 与参数估计](PPP-and-Estimation) · [第 3 章 EKF、自适应估计与粒子滤波](EKF-01-KF-and-EKF-Derivation) · [第 5 章 GNSS 模糊度固定与 LAMBDA](AR)

<a name="fgo-chapters"></a>

| Wiki 页面 | 原讲解章节 |
|---|---|
| [4.1 从 LS、SLS 和 EKF 到 FGO](FGO-01-LS-SLS-EKF) | 1. 从 LS、SLS 和 EKF 到 FGO |
| [4.2 两个历元手算 PPP](FGO-02-Two-Epoch-PPP) | 2. 两个历元手算 PPP |
| [4.3 因子图与数学推导](FGO-03-Factors-and-Equations) | 3. 因子图中的变量、因子与连接<br>4. 从最小二乘推导 FGO 目标函数 |
| [4.4 PPP 因子与设计矩阵](FGO-04-Uncombined-PPP) | 5. 非差非组合 PPP 因子图<br>6. PPP-FGO 的设计矩阵 |
| [4.5 PPP/IMU 手算与 KF 对照](FGO-05-PPP-IMU-Example) | 7. 一维运动约束与 PPP/IMU 紧组合 |
| [4.6 IMU 预积分与紧组合](FGO-06-IMU-Preintegration) | 8. 从 IMU 机械编排到预积分<br>9. PPP/IMU-FGO 的状态、因子与目标函数 |
| [4.7 滑动窗口与边缘化](FGO-07-Sliding-Window) | 10. 新历元到来时的滑动窗口更新<br>11. 用舒尔补消元得到边缘化先验 |
| [4.8 EKF 对照、代码与学习路线](FGO-08-Implementation) | 12. EKF 与 FGO 的数学关系<br>13. FGO 定位精度可能改善的条件<br>14. 在已有 PPP 代码中实现多历元平差<br>15. 我的 FGO 学习与复算顺序<br>16. LS、SLS、EKF 与 FGO 的估计过程 |

[第 4.2 篇的交互示例](FGO-02-Two-Epoch-PPP#fgo-two-epoch-graph) · [数值复算脚本（Python）](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/PPP-and-Estimation/FGO/examples/fgo_check.py)
