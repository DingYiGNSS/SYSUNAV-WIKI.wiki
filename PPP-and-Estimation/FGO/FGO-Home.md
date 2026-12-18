# 4 因子图优化（FGO）

[PPP 与参数估计](PPP-and-Estimation) · [第 3 章 EKF、自适应估计与粒子滤波](EKF-01-KF-and-EKF-Derivation) · [第 5 章 GNSS 模糊度固定与 LAMBDA](AR)

我从同一颗卫星的两历元观测算起。两条伪距对应 0 m 和 12 m，连续载波相位对应约 10 m 的位移。我先用共同模糊度把两历元写进一组方程，再把模糊度拆成两条弧段，最后加入 IMU。每次改变观测模型，设计矩阵里被连接的列也随之改变。

<a name="fgo-chapters"></a>

## 推导与算例

| 章节 | 对照对象 | 推导或复算 |
| --- | --- | --- |
| [4.1 从 LS、SLS 和 EKF 到 FGO](FGO-01-LS-SLS-EKF) | 滤波与联合估计 | 由观测矩阵和过程模型推到滤波更新与联合解 |
| [4.2 两历元 PPP 联合平差](FGO-02-Two-Epoch-PPP) | 多历元状态耦合 | 从四条观测求两个位置和一项模糊度，复算连续与新开弧段 |
| [4.3 从因子图到法方程](FGO-03-Factors-and-Equations) | 残差与求解 | 由 MAP 推到加权最小二乘和一次高斯–牛顿更新 |
| [4.4 非差非组合 PPP 因子图](FGO-04-Uncombined-PPP) | 历元状态与弧段 | 组装三历元设计矩阵，处理新星和周跳 |
| [4.5 一维运动约束与 PPP/IMU](FGO-05-PPP-IMU-Example) | 惯性运动约束 | 在同一组数据上复算 KF、FGO 和 RTS，再引入速度与零偏 |
| [4.6 IMU 预积分与紧组合](FGO-06-IMU-Preintegration) | 预积分因子 | 由机械编排推导预积分残差，并接入 PPP 原始观测 |
| [4.7 滑动窗口与边缘化](FGO-07-Sliding-Window) | 窗口外的信息 | 用舒尔补消去旧位置并计算保留先验 |
| [4.8 代码复现与实验设计](FGO-08-Implementation) | 代码与实测对照 | 复算线性例和边缘化例，记录实验条件和评价量 |

## 程序与实验索引

- PPP 矩阵组装从三历元的设计矩阵开始，窗口更新和程序接口接在后面。[非差非组合 PPP](FGO-04-Uncombined-PPP) · [滑动窗口与边缘化](FGO-07-Sliding-Window) · [代码复现与实验设计](FGO-08-Implementation)
- PPP/IMU 从一维位移约束推到原始伪距、载波和 IMU 预积分因子的组装。[一维运动约束](FGO-05-PPP-IMU-Example) · [IMU 预积分](FGO-06-IMU-Preintegration)
- EKF 与 FGO 的线性算例沿用相同输入，实测对照再区分实时解与延迟输出。[KF、FGO 与 RTS 的复算](FGO-05-PPP-IMU-Example) · [实验对照](FGO-08-Implementation)

## 全文符号

| 符号 | 含义 |
|---|---|
| $`k,i,j`$ | 历元或关键帧编号。粗体用于向量或矩阵 |
| $`s,f,a`$ | 卫星、频率和连续跟踪弧段编号 |
| $`P,L`$ | 伪距与已换算成米的载波相位 |
| $`b,B`$ | 以米计的接收机钟差、浮点相位偏置参数 |
| $`\mathbf C,\mathbf Q,\boldsymbol\Sigma`$ | 状态协方差、过程噪声协方差、因子协方差 |
| $`\mathbf W`$ | 权阵，取相应协方差的逆 |
| $`\mathbf H,\boldsymbol\ell`$ | 观测函数的偏导矩阵、观测值减近似值处的计算值 |
| $`\mathbf R`$ | 第 4.6 篇专指从载体系到导航系的旋转矩阵 |

算例从人为构造的一维数据出发，数值取整后展示。第 4.4 篇和第 4.6 篇再恢复三维几何和传感器误差。全文讨论浮点 PPP，模糊度以米为单位，没有做整数固定。
