# PPP 与参数估计

[Wiki 首页](Home)

PPP 观测模型、最小二乘、EKF、整数模糊度固定与 PPP-AR 实现。

## 主题目录

- [PPP 观测模型与 SLS](#topic-ppp-observation-models-and-sls)
- [EKF 与自适应随机模型](#topic-ekf-and-adaptive-stochastic-models)
- [GNSS 模糊度固定与 LAMBDA](AR#user-content-ar-chapters)
- [PPP-AR 解耦钟模型与 YorkU 实现](#topic-ppp-ar-decoupled-clock-model)

<a name="topic-ppp-observation-models-and-sls"></a>

## PPP 观测模型与 SLS

对照无电离层组合与非组合模型的观测方程、未知数、设计矩阵和残差，说明 SF、DF、SF-DF 和电离层约束如何进入估计。

<a name="topic-ekf-and-adaptive-stochastic-models"></a>

## EKF 与自适应随机模型

从状态与协方差的预测和更新入手，对照静态与动态配置、创新序列及过程噪声和量测噪声的自适应调整。

## GNSS 模糊度固定与 LAMBDA

从浮点解、整数最小二乘和 LAMBDA 约化学到候选检验与位置更新。包含二维手算例题和 RTKLIB 源码阅读路线。

[进入 AR 导读](AR#user-content-ar-chapters)

<a name="topic-ppp-ar-decoupled-clock-model"></a>

## PPP-AR 解耦钟模型与 YorkU 实现

对照解耦钟模型中的参考星、信号码、码钟与相位钟，并梳理 YorkU 从产品输入到固定解的实现流程。
