# 4 因子图优化（FGO）

[PPP 与参数估计](PPP-and-Estimation) · [第 3 章 EKF、自适应估计与粒子滤波](EKF-01-KF-and-EKF-Derivation) · [第 5 章 GNSS 模糊度固定与 LAMBDA](AR)

<a name="fgo-chapters"></a>

| Wiki 页面 | 原讲解章节 |
|---|---|
| [4.1 从 LS、SLS 和 EKF 到 FGO](FGO-01-LS-SLS-EKF) | 1. 首先理解 LS、SLS、EKF 和 FGO 的关系 |
| [4.2 两个历元手算 PPP](FGO-02-Two-Epoch-PPP) | 2. 用一个可以手算的例子理解 FGO |
| [4.3 因子图与数学推导](FGO-03-Factors-and-Equations) | 3. Factor 和 Graph 到底是什么意思？<br>4. FGO 的数学公式到底是怎么推导出来的？ |
| [4.4 PPP 因子与设计矩阵](FGO-04-Uncombined-PPP) | 5. 第一个实际案例：如何使用 FGO 做 PPP？<br>6. PPP-FGO 最终的设计矩阵到底长什么样？ |
| [4.5 PPP/IMU 手算与 KF 对照](FGO-05-PPP-IMU-Example) | 7. 第二个实际案例：如何使用 FGO 做 PPP/IMU 紧组合？ |
| [4.6 IMU 预积分与紧组合](FGO-06-IMU-Preintegration) | 8. 真正的 IMU Preintegration（预积分）是什么？<br>9. 完整 PPP/IMU-FGO 如何实现？ |
| [4.7 滑动窗口与边缘化](FGO-07-Sliding-Window) | 10. 每来一个新的历元，FGO 具体怎么运行？<br>11. Marginalization 边缘化到底是什么？ |
| [4.8 EKF 对照、代码与学习路线](FGO-08-Implementation) | 12. FGO 和 EKF 的数学关系到底有多近？<br>13. 为什么有些论文中 FGO 的定位精度比 EKF 好？<br>14. 如果自己写代码，FGO 到底怎么写？<br>15. 我建议你按照什么顺序学习 FGO？<br>16. 最后，用四句话总结 |

[第 4.2 篇的交互示例](FGO-02-Two-Epoch-PPP#fgo-two-epoch-graph) · [数值复算脚本（Python）](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/PPP-and-Estimation/FGO/examples/fgo_check.py)
