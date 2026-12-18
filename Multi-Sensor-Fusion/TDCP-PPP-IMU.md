# 2.8 TDCP 在 PPP 与 PPP/IMU 中的应用

*从载波差分、测速和周跳探测到实时融合*

[多传感器融合](Multi-Sensor-Fusion) · [第 2 章 GNSS 与 IMU 组合导航](GNSS-INS-Integration) · [上一节 2.7 手机车载实验](GNSS-INS-Integration#tests) · [下一章 3 相机](Camera-Projection-and-Visual-Constraints)

<a name="tdcp-ppp-imu"></a>

> SYSUNAV 技术笔记 · 2026-12-18 · 面向智能手机、低成本接收机和车载实时解算
>
> TDCP = Time-Differenced Carrier Phase，历元间载波相位差分。PPP/IMU 指以惯导机械编排传播、由 PPP 解或原始观测进行更新的系统，涉及惯导解时也写作 PPP/INS。
>
> 正文给出统一记号下的推导。资料证据和工程建议分列，文末提供可点击的文献索引。文中的示例可复算，不代表实车性能。

## 章节目录

| 要解决的问题 | 建议章节 |
|---|---|
| 为什么两个绝对相位都不知道整数，做差却能精密测速？ | [1. 原始观测](#s1) · [2. 位移与测速](#s2) |
| 什么误差会留下来？怎样得到可信的速度协方差？ | [3. 误差与随机模型](#s3) · [4. 多星解算](#s4) |
| 如何探测未触发 LLI 的小周跳，处理误报和修复？ | [5. 周跳检测](#s5) · [6. 模糊度管理](#s6) |
| PPP 已经用了相位，为什么还会获益？ | [7. PPP 用法](#s7) · [8. 相关性与等价性](#s8) |
| 如何进入紧组合？如何研究实时校时？ | [9. PPP/INS](#s9) · [10. 时间偏差](#s10) |
| 手机、HAS 和多星座有哪些故障特征？ | [11. 实际数据](#s11) |
| 如何改程序、验证数值、比较结果？ | [12. 接口与流程](#s12) · [13. 算例](#s13) · [14. 实验](#s14) |
| 目前论文做到哪一步？哪些需要优先读？ | [15. 文献综述](#s15) · [16. 研究路线](#s16) · [17. 文献索引](#s17) |

### 常用缩写

| 缩写 | 本文含义 |
|---|---|
| ADR / PRR | Android 累积距离变化量 / 伪距率 |
| LLI / CS | 失锁指示 / 周跳 |
| O−C / LOO | 观测减计算值 / 留一预测 |
| RAIM / FDE | 接收机自主完好性监测 / 故障检测与排除 |
| CEPPP / PPP-AR | 码增强 PPP / 模糊度固定 PPP |
| HAS / SSR / IOD | Galileo 高精度服务 / 状态空间改正 / 数据发布标识 |
| ESKF / FGO | 误差状态卡尔曼滤波 / 因子图优化 |
| NHC / ZUPT | 车辆非完整性约束 / 零速更新 |

### 先做哪一步

对于已有非差非组合 PPP、CEPPP、迭代周跳复核和手机 IMU 实时滤波的程序，**第一版应在模糊度重置之前运行逐星逐频 TDCP，作为独立计算的质量检查模块。先记录、再参与决策，暂不额外更新主滤波器的速度。** 这样可以先回答最重要的问题：哪些连续弧被错误切断，哪些错误相位在没有告警时进入了 PPP？独立计算不代表统计独立。

第二版由 INS 提供同一时间区间的天线位移预测，在卫星冗余不足时辅助隔离异常。第三版才比较保留原相位的 PPP 与用 TDCP 替换部分相位信息的融合架构。只有在测量来源和相关性明确以后，才考虑把速度或两历元约束反馈给主滤波器。

| 观测条件 | 首选动作 | 无法由 TDCP 单独解决的部分 |
|---|---|---|
| 两个历元有同星同信号连续相位 | 估计位移、检验连续性、监测运动模型 | 绝对位置基准、常量模糊度 |
| 首次出现或当前只有码 | 进入新弧初始化或 CEPPP 码质量控制 | 凭一条相位或一条码构造相位差 |
| LLI 报警但其他证据支持连续 | 暂缓破坏历史状态，做留一检验和历史复核 | 无条件推翻明确的接收机重置 |
| 无 LLI 但逐星差分异常 | 检查公共钟、产品边界、暂态毛刺和真实跳变 | 仅从一个大残差证明整数跳变 |
| 高楼下仅剩少量连续相位 | 使用 INS 预测和可观测子空间，允许不判决 | 无冗余时保证多故障隔离 |
| 隧道内全部卫星丢失 | 用惯导及适用的车辆约束传播 | 完全失锁期间持续生成卫星位移 |
| 刚出隧道 | 重新评估时间、钟和弧段，优先恢复可靠观测 | 默认跨隧道保留整周连续性 |

<a name="s1"></a>

## 1. 从一条原始载波观测开始

### 1.1 记号、单位与符号

| 记号 | 含义 | 单位 |
|---|---|---|
| $`s,g,f,k`$ | 卫星、系统、信号频点、接收历元 | 索引 |
| $`t_0,t_1,h`$ | 本节中代表 $`t_{k-1},t_k,t_k-t_{k-1}`$，使用实际时间间隔 | s |
| $`\varphi,L=\lambda\varphi,P`$ | 已统一正号的相位周数、相位距离、伪距 | cycle、m、m |
| $`\Delta q=q_1-q_0`$ | 同一跟踪信号的后历元减前历元 | 随原量 |
| $`\mathbf r,\mathbf s,\rho`$ | 接收天线相位中心、卫星发射位置、几何距离 | m，ECEF |
| $`\mathbf e=(\mathbf s-\mathbf r)/\rho`$ | 接收机指向卫星的单位视线向量，列向量 | 1 |
| $`b_r=c\,dt_r,b^s=c\,dt^s`$ | 接收机与卫星钟差乘以光速 | m |
| $`T,I_f`$ | 对流层延迟、频率 $`f`$ 上的一阶电离层群延迟 | m |
| $`N_f,\lambda_f=c/f`$ | 原始相位的弧段整周项、信号波长 | cycle、m |
| $`B^P,B^L,w`$ | 码偏差、相位偏差、相位缠绕等按指定正号表示的加性项 | m |
| $`m,\epsilon`$ | 多路径及未建模误差、随机噪声 | m |
| $`\mathbf P,\mathbf R,\mathbf Q`$ | 状态误差、量测噪声、过程噪声协方差 | 由状态和观测单位决定 |

$`\mathbf s`$ 已由信号发射时刻计算并统一到对应接收时刻的地固坐标系。若几何距离里已经做了地球自转修正，外部不得再加一次。忽略不必要的上下标后，码与相位写为

```math
\begin{aligned}
P_{f,k}^s &= \rho_k^s + b_{r,k}^{g}-b_k^s+T_k^s+I_{f,k}^s
+B^P_{f,k}+m^P_{f,k}+\epsilon^P_{f,k},\\
L_{f,k}^s &= \rho_k^s + b_{r,k}^{g}-b_k^s+T_k^s-I_{f,k}^s
+\lambda_f N_{f,k}^s+B^L_{f,k}+w_{f,k}+m^L_{f,k}+\epsilon^L_{f,k}.
\end{aligned}
```

这里 $`b_r^g`$ 可拆成公共钟和系统间偏差。码与载波共用它是一种基准约定，手机中不一致的时变部分必须保留在偏差项或额外钟参数中。相对论、天线改正、潮汐等按原 PPP 的模型统一处理。相位偏差可被吸收到浮点模糊度中，此时滤波器里的模糊度并不一定是整数。

### 1.2 两历元做差，消掉的究竟是什么

```math
\begin{aligned}
\Delta L_f^s={}&\Delta\rho^s+\Delta b_r^g-\Delta b^s
+\Delta T^s-\Delta I_f^s+\lambda_f\Delta N_f^s\\
&+\Delta B_f^L+\Delta w_f+\Delta m_f^L+\Delta\epsilon_f^L .
\end{aligned}
```

一条连续无周跳的弧段上有 $`N_1=N_0`$。即使绝对整周为一百万周，做差后仍为零。同样消掉的还有同弧段稳定的非整数偏差。由此可见，**TDCP 不要求先固定 PPP 模糊度，要求的是两端相位具有同一个可延续的参考。**

如果历元 1 发生 $`n`$ 周阶跃，差分里会留下 $`\lambda n`$。GPS L1 波长约 0.190294 m，L5 约 0.254828 m。GPS L1 在 1 s 和 0.2 s 的一周跳分别等效于 0.1903 和 0.9515 m/s 的单星视线距离率污染。多星三维速度误差取决于几何和权重，不等于上述单星数值。

### 1.3 统一改正量，避免代码中两次扣钟

将天线、缠绕、大气、卫星钟和信号偏差的**已建模部分**记为 $`C_k^s`$，它们以原观测右端的符号出现，例如

```math
C_k^s=-\widehat b_k^s+\widehat T_k^s-\widehat I_{f,k}^s+
\widehat B_{f,k}^L+\widehat w_{f,k}+\cdots,\quad
\ell_k^s=L_k^s-C_k^s.
```

于是

```math
\Delta\ell^s=\Delta\rho^s+\Delta b_r^g+\lambda_f n^s+\eta^s .
```

$`\eta`$ 包括剩余模型误差的变化及相位差分噪声。每颗卫星必须保存两个时刻各自的卫星位置、钟差和模型来源。若使用 PPP 的 O−C 残差做差，必须写出两个 O−C 已扣掉的接收机位置、钟差、模糊度及大气状态。直接对两个后验残差做差，会把已被滤波器吸收的跳变一起减掉。

> 实现核对：卫星钟出现在原式的负号侧。恢复纯几何和接收机钟时，应加回卫星钟变化。最小单元测试可只令卫星钟增加 1 m，其余不变，则原相位变化 −1 m，改正后的变化应为 0。

### 1.4 易混淆的四种差分

| 运算 | 哪些量消掉 | 保留的信息及代价 |
|---|---|---|
| 同星同频历元差 TDCP | 弧段常量 | 位移和钟变化，需连续跟踪 |
| 同历元星间差 SD | 同组公共接收机钟 | 参考星误差进入所有行，模糊度通常还在 |
| TDCP 再做星间差 | 弧段常量、同组公共钟变化 | 无需基站，参考星跳变会造成多行异常 |
| 基准站与流动站的站间差再做星间差 | 大量公共误差、两端钟差 | 需要基准数据，典型 RTK 双差与单机 TDCP 的物理含义不同 |

<a name="s2"></a>

## 2. 为什么能测速：从卫星距离变化到车辆三维位移

### 2.1 单颗卫星测到的是投影

先想象一个地面固定信号源。接收机沿视线靠近它 1 m，距离减少约 1 m。横向移动 1 m，距离的一阶变化接近 0。一颗卫星只能提供一个投影，接收机钟变化还会混入该投影。更实际的问题是卫星本身正在运动，静止接收机的相位也会快速变化。因此一般不能把 $`\Delta L/h`$ 直接称作车辆速度。

对 $`\rho=\lVert\mathbf s-\mathbf r\rVert`$ 求微分：

```math
d\rho=\frac{(\mathbf s-\mathbf r)^T}{\rho}(d\mathbf s-d\mathbf r)
=\mathbf e^T d\mathbf s-\mathbf e^T d\mathbf r .
```

连续时间近似为 $`\dot\rho=\mathbf e^T(\mathbf v_s-\mathbf v_r)`$。而历元差实际等于

```math
\rho_1-\rho_0=\int_{t_0}^{t_1}\mathbf e(t)^T(\mathbf v_s(t)-\mathbf v_r(t))\,dt .
```

因视线也在转动，把整个积分替换成端点投影会引入误差。工程上有一种更直接的做法，即在相同参考坐标上算两次卫星几何距离。

### 2.2 固定参考点法，适合写进已有 PPP 几何模块

定义 $`\rho_j(\mathbf r)=\lVert\mathbf s_j-\mathbf r\rVert`$。取同一个参考点 $`\mathbf r_*=\hat{\mathbf r}_0`$，先计算“假如接收机完全不动，卫星运动引起多大的距离变化”：

```math
d_\mathrm{sat}^s=\rho_1^s(\mathbf r_*)-\rho_0^s(\mathbf r_*).
```

设 $`\mathbf d=\mathbf r_1-\mathbf r_0`$，$`\mathbf u=\mathbf r_0-\mathbf r_*`$。真实距离变化可以严格拆成

```math
\begin{aligned}
\Delta\rho^s={}&d_\mathrm{sat}^s+
[\rho_1^s(\mathbf r_*+\mathbf u+\mathbf d)-\rho_1^s(\mathbf r_*)]\\
&-[\rho_0^s(\mathbf r_*+\mathbf u)-\rho_0^s(\mathbf r_*)].
\end{aligned}
```

由于 $`\partial\rho/\partial \mathbf r=-\mathbf e^T`$，两项分别展开得到

```math
\Delta\rho^s \simeq d_\mathrm{sat}^s
-\mathbf e_1^{sT}\mathbf d
+(\mathbf e_0^s-\mathbf e_1^s)^T\mathbf u.
```

故单星可解算方程是

```math
\boxed{y^s=\Delta\ell^s-d_\mathrm{sat}^s
\simeq-\mathbf e_1^{sT}\mathbf d+\Delta b_r^g+\lambda_fn^s
+(\mathbf e_0^s-\mathbf e_1^s)^T\mathbf u+\eta^s .}
```

这解释了三个常见现象。

1. 短间隔内两条视线接近，所以米级的初始位置误差可能只造成毫米级位移误差。但由 $`\mathbf r_*+\hat{\mathbf d}`$ 得到的绝对位置仍继承初始误差。
2. 不能用两次距离直接相减后再减一次卫星速度投影，这会重复移除卫星运动。
3. 无需先得到当前 PPP 位置。上一历元坐标足以建立第一轮几何线性化。在高速、长间隔、精密测试中，可用解得的 $`\hat{\mathbf d}`$ 重新计算 $`\rho_1(\mathbf r_*+\hat{\mathbf d})`$ 并迭代。

若 $`\lVert\mathbf e_0-\mathbf e_1\rVert=1.2\times10^{-4}`$，参考位置误差 10 m，最坏方向一阶泄漏为 1.2 mm。这个数值是几何量级示例。[Che25o](https://doi.org/10.3390/s25113480) 第 5 节的特定仿真也展示了类似量级，不能当作所有卫星和时间间隔的上界。

### 2.3 两端各有预测位置时，直接写差分 O−C

PPP/INS 在 $`t_0,t_1`$ 均有预测位置。设误差状态定义为真值减名义值，用相同模型计算预报，取

```math
z^s=(\ell_1^s-\ell_0^s)
-[\rho_1^s(\hat{\mathbf r}_1)-\rho_0^s(\hat{\mathbf r}_0)]
-(\hat b_{r,1}^g-\hat b_{r,0}^g).
```

则

```math
z^s\simeq -\mathbf e_1^{sT}\delta\mathbf r_1
+\mathbf e_0^{sT}\delta\mathbf r_0
+\delta b_{r,1}^g-\delta b_{r,0}^g+\lambda_fn^s+\eta^s .
```

若上一位置不确定，必须保留上一状态的影响和前后互协方差。若 PPP 本身采用“名义值减真值”的误差定义，应在接口处整体转换，不能只改位置的正负号。若对流层、斜电离层通过状态估计，应将两端对应的 Jacobian 也带入，不能既按确定值扣除又再把完整改正量估计一遍。

### 2.4 位移、平均速度、端点瞬时速度

在共同的 ECEF 或固定局部 ENU 坐标中，

```math
\overline{\mathbf v}_{01}=\frac{\mathbf d}{h}
=\frac{1}{h}\int_{t_0}^{t_1}\mathbf v(t)\,dt .
```

它是端点之间的平均速度矢量。其模是两端直线距离除以时间，转弯时通常小于沿轨迹的平均速率。对 $`\mathbf v(t)`$ 在 $`t_1`$ 处泰勒展开并积分，记 $`\mathbf j`$ 为加加速度，

```math
\overline{\mathbf v}_{01}
=\mathbf v_1-\frac{h}{2}\mathbf a_1+\frac{h^2}{6}\mathbf j_1+O(h^3).
```

以中点 $`t_m`$ 展开，奇次项积分为零，故

```math
\overline{\mathbf v}_{01}=\mathbf v(t_m)+\frac{h^2}{24}\mathbf j(t_m)+O(h^4).
```

匀加速下平均速度等于中点速度。假设车辆从 10 m/s 开始，以 2 m/s² 加速 1 s，位移为 11 m，TDCP 得到 11 m/s，末端真实速度是 12 m/s。即使 TDCP 无噪声，直接更新末端速度也会出现 1 m/s 的系统差。若把它解释成 GNSS/IMU 时偏，可能“估出”约半个采样间隔的假偏差。

**实时处理的优先顺序**

1. 直接比较天线两端位移，或比较同区间的 INS 平均速度，无须等待未来数据。
2. 有可靠 IMU 时，按下式构造端点速度。积分里的加速度为天线在统一坐标系中的运动加速度，不能直接使用机体系比力。

```math
\mathbf v_1=\overline{\mathbf v}_{01}
+\frac1h\int_{t_0}^{t_1}(t-t_0)\mathbf a(t)\,dt .
```

该式由 $`\mathbf v_1-\mathbf v(t)=\int_t^{t_1}\mathbf a(\tau)d\tau`$ 交换积分顺序得到。若同一 IMU 已传播状态，所构造端点速度与预测误差相关。

3. GNSS-only 可用历史位移与 Doppler 做因果多项式拟合。等间隔、恒加速度下，$`\hat{\mathbf v}_k=(3\mathbf d_k-\mathbf d_{k-1})/(2h)`$ 精确恢复端点速度。它增大高频噪声，且两个位移共享相位。中心差分用到未来样本，只适合有延迟输出或后处理。相关研究见 [Din11](https://doi.org/10.1017/S0373463310000482)、[Zha20m](https://doi.org/10.1049/iet-rsn.2020.0035)、[Qia26d](https://doi.org/10.1088/1361-6501/ae6ba9)。

### 2.5 与 Doppler 的关系

采用接近时 Doppler 频移为正的约定，令 $`q=-\lambda D`$，则 $`q`$ 是距离增长为正的相位距离率近似。对连续载波而言，

```math
\Delta L \simeq \int_{t_0}^{t_1}q(t)dt +\lambda n
+\Delta b_{L-D}+\epsilon_{L-D}.
```

$`\Delta b_{L-D}`$ 包含相位与 Doppler 间的时钟、通道、滤波和时间对齐差异。Doppler 由跟踪环和接收机处理给出，有有效积分时长。TDCP 来自两端累计相位。两者可能共享振荡器和信号跟踪误差，不能假定独立。Android 的 PseudorangeRateMetersPerSecond 已是 m/s，不能再乘一次波长。

| 项目 | Doppler / PRR | 相邻 TDCP | 两个 PPP 坐标直接差分 |
|---|---|---|---|
| 时间支持 | 接收机有效测量时间附近 | 明确的两历元区间 | 两个位置解及其滤波历史 |
| 载波连续性 | 通常不要求跨历元锁定 | 强依赖 | 取决于 PPP 自身 |
| 对钟的处理 | 钟漂及系统差 | 钟变化及其分组 | 多已在定位时估计 |
| 典型优点 | 新星、短弧、动态时可用 | 同弧短时相对运动精细 | 已有坐标即可生成 |
| 常见失效 | 偏差、异常值、时间错位 | 周跳、产品跳变、低冗余 | 重收敛、位置跳变、滤波滞后 |

两个 PPP 位置可能利用了不同卫星、权重和历史约束。坐标差分无法保证每条卫星弧的模糊度都被显式抵消。反过来，在观测、模型、先验、约束和完整协方差都等价时，线性变换本身不会创造新信息。

<a name="s3"></a>

## 3. 随机模型与误差预算

### 3.1 哪些会在差分后残留

| 误差源 | 差分后的表现 | 可执行处理 |
|---|---|---|
| 卫星运动、卫星钟漂 | 本身能很大，未改正将直接污染运动 | 分别计算两个发射时刻的轨道和钟，统一信号基准 |
| 同弧常量模糊度 | 理想消失 | 只在同一个跟踪弧和信号定义上做差 |
| 接收机公共相位钟变化 | 多星同符号，可能远大于车辆运动 | 联合估计钟变化或做同组星间差 |
| 系统间偏差、频间偏差 | 常量消失，重置、漂移或策略改变可残留 | 对跨系统、跨频分组残差做稳定性检验 |
| 轨道、钟产品、SSR 参考切换 | 小变动或离散跳变 | 记录产品版本、参考星历、钟基准、偏差不连续计数与龄期 |
| 电离层 | 相位中为负，活跃期、闪烁、长间隔不可忽略 | 用双频诊断、外部改正或先验方差随条件调整 |
| 对流层 | 与仰角、气象和间隔相关 | 两端分别改正，必要时估计湿延迟及其相关性 |
| 相位 wind-up、天线运动 | 转弯、姿态变化、相位缠绕分支切换引起异常 | 两端采用连续展开的相位缠绕、姿态和杆臂模型 |
| 多路径、NLOS | 缓慢共同部分会削弱，快速变化可能放大 | 以环境、C/N₀、残差、信号连续性和 INS 一致性共同判别 |
| 采样时标不一致 | 形成与动态相关的误差 | 区分测量时刻、系统时钟、到达延迟和积分区间 |

### 3.2 一阶差分会放大还是降低噪声

令两个端点随机相位误差的标准差为 $`\sigma_0,\sigma_1`$，相关系数为 $`\rho_\epsilon`$，则

```math
\sigma_{\Delta L}^2=\sigma_1^2+\sigma_0^2-2\rho_\epsilon\sigma_0\sigma_1,\qquad
\sigma_{\Delta L/h}=\sigma_{\Delta L}/h .
```

相位白噪声独立同分布时，标准差增大为 $`\sqrt2\sigma_L`$。相反，缓慢变化的正相关误差可被明显削弱。这解释了为什么原始载波存在大常偏差时，TDCP 仍可能很好，而高频测量的每一项速度反而更嘈杂。

| 单端相位标准差 | 时间间隔 | 单星相位差标准差 | 仅白噪声的单星平均距离率标准差 |
|---:|---:|---:|---:|
| 5 mm | 1 s | 7.07 mm | 0.0071 m/s |
| 5 mm | 0.2 s | 7.07 mm | 0.0354 m/s |
| 5 mm | 0.1 s | 7.07 mm | 0.0707 m/s |
| 20 mm | 1 s | 28.28 mm | 0.0283 m/s |

以上是解析算例，不是三维车速精度。实际还需乘上几何传播效应，并计入大气、产品、异常观测和参考位置误差。加长间隔可以降低白噪声对应的距离率，但连续跟踪概率降低，平均速度与端点速度差异增大。

### 3.3 频率组合与电离层

以 $`I_f=\gamma_f I_1,\ \gamma_f=f_1^2/f^2`$ 表示。对同星同弧的双频载波，

```math
L_\mathrm{IF}=\alpha L_1+\beta L_2,\qquad
\alpha=\frac{f_1^2}{f_1^2-f_2^2},\quad
\beta=-\frac{f_2^2}{f_1^2-f_2^2}.
```

有 $`\alpha+\beta=1`$，$`\alpha+\beta\gamma_2=0`$。两频都连续时，组合与时间差分可交换。其方差为

```math
R_{\Delta\mathrm{IF}}=\alpha^2R_{\Delta1}+\beta^2R_{\Delta2}
+2\alpha\beta R_{\Delta1,\Delta2}.
```

L1/L5 等精度独立时，组合噪声约为单个同类差分的 2.59 倍。双频 IF 有利于削弱高电离层变化，代价是噪声和对双频可用率的依赖。手机建议保留逐频 TDCP 作为原始质控，即使 PPP 主解采用 IF 组合，也应尽量在组合前定位故障频点。

非组合模型若给每颗单频卫星同时增设一个自由的 $`\Delta I^s`$，每条 TDCP 都可被自己的电离层参数吸收，位移失去可观测性。可采用短间隔改正加随机模型、由外部或历史预测给约束、稳定双频组合等方式。采用历史滤波电离层估计时，务必记录它与上一相位、上一位置共享的信息。

### 3.4 多行协方差如何组装

对所选共同观测集合，若端点误差向量为 $`\boldsymbol\epsilon_0,\boldsymbol\epsilon_1`$，则

```math
\mathbf R_\Delta=\mathbf R_{11}+\mathbf R_{00}-\mathbf R_{10}-\mathbf R_{01}.
```

不确定参考位置的影响可近似写成 $`\mathbf G_u\mathbf P_u\mathbf G_u^T`$，第 $`s`$ 行为 $`(\mathbf e_0^s-\mathbf e_1^s)^T`$。仅在与原噪声独立时可以简单相加。对共用钟、轨道产品误差、同一设备多频跟踪和共同参考星应保留交叉项。已作为显式状态估计的误差不要再次完整计入 $`\mathbf R`$。

可先按设备、信号和环境，用稳定弧拟合经验模型，例如

```math
\sigma_{L,sf}^2=a_{sf}^2+b_{sf}^2/\sin^2 E+
d_{sf}^2\,10^{(C_\mathrm{ref}-C/N_0)/10}.
```

这是可标定的初始模型，不是通用标准。用留出路线检验标准化残差在仰角、C/N₀、弧长、速度和场景各分箱是否接近目标分布。手机报告的 ADR uncertainty 不一定等于实际历元差方差，应做经验标定。保留非零噪声下限，避免过度自信。

<a name="s4"></a>

## 4. 多星三维测速、时钟参数和可靠性

### 4.1 单钟加权最小二乘

将第 2.2 节的 $`m`$ 条连续观测堆叠，取单系统或经验证可共用一个相位钟增量的情形：

```math
\mathbf y=\mathbf A\mathbf x+\boldsymbol\eta,\quad
\mathbf A=\begin{bmatrix}
-e_{1x}&-e_{1y}&-e_{1z}&1\\
\vdots&\vdots&\vdots&\vdots\\
-e_{mx}&-e_{my}&-e_{mz}&1
\end{bmatrix},\quad
\mathbf x=[d_x,d_y,d_z,\Delta b]^T.
```

矩阵中视线向量的第一个下标为观测行号。令 $`\mathbf W=\mathbf R_\Delta^{-1}`$，对代价函数
$`J=(\mathbf y-\mathbf A\mathbf x)^T\mathbf W(\mathbf y-\mathbf A\mathbf x)`$ 求导并令其为零：

```math
\begin{aligned}
\mathbf A^T\mathbf W\mathbf A\hat{\mathbf x}&=\mathbf A^T\mathbf W\mathbf y,\\
\hat{\mathbf x}&=(\mathbf A^T\mathbf W\mathbf A)^{-1}\mathbf A^T\mathbf W\mathbf y,\\
\mathbf Q_x&=(\mathbf A^T\mathbf W\mathbf A)^{-1}.
\end{aligned}
```

最后一式要求使用绝对协方差、模型正确且设计矩阵满列秩。如果只给相对权，方差因子可在冗余足够、没有显著粗差时由 $`\hat\sigma_0^2=J/(m-p)`$ 估计。经过鲁棒筛选后，该估计及卡方解释需要额外校准。

设 $`\mathbf S=[\mathbf I_3\;\mathbf0]`$，则

```math
\hat{\overline{\mathbf v}}=\mathbf S\hat{\mathbf x}/h,\qquad
\mathbf Q_{\bar v}=\mathbf S\mathbf Q_x\mathbf S^T/h^2 .
```

ECEF 转 ENU 同时变换均值和协方差：$`\mathbf Q_\mathrm{ENU}=\mathbf C_e^n\mathbf Q_\mathrm{ECEF}(\mathbf C_e^n)^T`$。时标有显著不确定性时还需对 $`h`$ 求导，$`\partial(\mathbf d/h)/\partial h=-\mathbf d/h^2`$，并考虑位移和时标误差相关。

实现中用 Cholesky 白化，列主元 QR 或 SVD 解最小二乘。不要在生产代码中显式求逆。检查秩、最小奇异值、条件数、水平误差椭圆及垂向方差。满秩并不保证可靠。

### 4.2 多星座、多频和公共钟

令 $`\mathbf E`$ 为每行 $`\mathbf e_i^T`$ 的矩阵，$`\mathbf G`$ 为分组指示矩阵，写成

```math
\mathbf y=-\mathbf E\mathbf d+\mathbf G\boldsymbol\beta+\boldsymbol\eta .
```

可选一个公共钟加 $`G-1`$ 个系统差，或每组各一个钟，不能同时再加全 1 列。硬件偏差如果随时间保持常量，其历元差为零，因此没有必要机械地对所有系统、所有频点各增加一个自由参数。反之若某星座存在独立跳变，强制共钟会污染位移。

举例：8 条单频相位跨 G/E/C/R，采用 4 个独立钟，未知数共 7 个，满秩也仅余 1 个残差自由度。若某系统只有 1 颗，且该系统钟完全自由，这一行只估自己的钟，对位移无净贡献。L1 和 L5 属于同一卫星时，两行的几何方向几乎相同，不能算成两颗独立几何卫星。

消去钟参数的加权投影为

```math
\mathbf M_G=\mathbf I-\mathbf G(\mathbf G^T\mathbf W\mathbf G)^{-1}\mathbf G^T\mathbf W,\quad
\hat{\mathbf d}=-(\mathbf E^T\mathbf W\mathbf M_G\mathbf E)^{-1}
\mathbf E^T\mathbf W\mathbf M_G\mathbf y .
```

这个式子可从第二组正规方程先解 $`\boldsymbol\beta`$ 再代入第一组得到。它直接显示了哪些观测信息与钟不可区分。若对某组钟引入先验，必须给出先验来源及其方差，并在钟重置时解除。

### 4.3 星间差、参考星与钟消除

同系统选参考星 $`r`$，有

```math
y_i-y_r=-(\mathbf e_i-\mathbf e_r)^T\mathbf d+
\lambda_i n_i-\lambda_r n_r+\eta_i-\eta_r .
```

设星间差矩阵为 $`\mathbf B`$，则 $`\mathbf R_\mathrm{SD}=\mathbf B\mathbf R_\Delta\mathbf B^T`$。原行独立时，对角为 $`\sigma_i^2+\sigma_r^2`$，不同差分行的互协方差为 $`\sigma_r^2`$。参考星故障会进入每一行，所以零空间投影、切换参考星复算或留一解更适合定位异常。跨系统相减必须处理不同钟和偏差。

### 4.4 多大冗余才值得相信

令 $`p=\mathrm{rank}(\mathbf A)`$，并要求全部待估参数可辨识。单钟模型通常至少需要 4 个有效方向。

| 单钟、单频的行数 | 理想满秩条件下的含义 |
|---:|---|
| 3 或更少 | 无法独立解三维位移和钟。可在已知高度、可靠钟或 INS 先验下更新可观测方向 |
| 4 | 可恰好解算，后验残差可为零，无法依靠它检测粗差 |
| 5 | 1 个冗余度，可能发现异常，通常不能唯一隔离单故障 |
| 6 及以上 | 具备常见单故障排除所需冗余的可能性，仍须检查每个子集的几何和故障可分性 |

迭代重加权最小二乘（IRLS）可用 Huber 权 $`w_i=\min(1,c/|z_i|)`$ 做迭代。遇到多个相互掩盖的粗差可比较 RANSAC 与子集检验。每个候选子集都应保持所需钟分组可解，且在原集合上评分。固定阈值和最大迭代数应在独立数据上标定，输出可用率、拒绝率和最坏运行时间。鲁棒权改变后，逆法矩阵只是一种局部形式精度，不能等同于覆盖率保证。

<a name="s5"></a>

## 5. 周跳检测：怎样把运动、公共钟和单星故障分开

### 5.1 周跳在不同观测域里的形状

设无故障相位已扣完几何、钟及已知改正，下面每个序列从左至右为连续历元，单位为周。表中的差分只展示故障贡献，尚未加噪声。

| 情形 | 原始相位误差 | 一阶差分 | 处理含义 |
|---|---|---|---|
| 一周阶跃 | 0, 0, 1, 1, 1 | 0, +1, 0, 0 | 只有跨阶跃的边坏，原 PPP 模糊度自阶跃后一直不兼容 |
| 单历元毛刺 | 0, 0, 1, 0, 0 | 0, +1, −1, 0 | 坏样本影响两条边，可检查跨过它的长边 |
| 缓慢斜坡 | 0, 0, 0.2, 0.4, 0.6 | 0, +0.2, +0.2, +0.2 | 每条都可能低于阈值，应联合检验多个历元 |
| 多星同组公共跳变 | 同组同时增加近似相同米数 | 多行同向 | 检查钟重置、产品源、改正和时标，避免全星重置 |
| 间断后重新跟踪 | 0, 0, 缺失, 8.3, 8.3 | 0, 无, 无, 0 | 新弧内部稳定不证明新旧弧可衔接 |

**关键区别**：丢掉一条污染的 TDCP 可以保护本次测速，但不能自动修复原始 PPP 相位偏移。另一方面，单次异常后的下一条 TDCP 正常也不能证明旧模糊度还正确。实时算法在首次异常时无法凭未来的反向脉冲判断毛刺，因此必须允许暂存或隔离。

### 5.2 从无故障最小二乘到 parity 检验

写出带周跳的模型

```math
\mathbf y=\mathbf A\mathbf x+\mathbf\Lambda\mathbf n+\boldsymbol\eta,\quad
\mathbf\Lambda=\mathrm{diag}(\lambda_1,\ldots,\lambda_m).
```

对每个观测均增加一个任意实数跳变量会使问题不定。检测的依据来自几何冗余、故障稀疏性、整数条件、跨频关系或外部运动先验。令 $`\mathbf R=\mathbf L_R\mathbf L_R^T`$，白化后 $`\mathbf b=\mathbf L_R^{-1}\mathbf y`$，$`\mathbf H=\mathbf L_R^{-1}\mathbf A`$。完整 QR 分解 $`\mathbf H=\mathbf Q_1\mathbf U`$，$`\mathbf Q=[\mathbf Q_1,\mathbf Q_2]`$ 正交，$`\mathbf Q_2^T\mathbf H=0`$。于是

```math
\mathbf p=\mathbf Q_2^T\mathbf b
=\mathbf Q_2^T\mathbf L_R^{-1}\mathbf\Lambda\mathbf n
+\mathbf Q_2^T\mathbf L_R^{-1}\boldsymbol\eta .
```

左零空间投影消除了接收机位移与钟。若假设正确、几何固定、噪声为已知高斯协方差且未进行数据驱动选星，零假设下

```math
T=\mathbf p^T\mathbf p=\mathbf r^T\mathbf R^{-1}\mathbf r\sim\chi^2_{m-p},
\quad \mathbf r=\mathbf y-\mathbf A\hat{\mathbf x}.
```

给定单次全局误警概率 $`\alpha`$，阈值为 $`\chi^2_{m-p,1-\alpha}`$。拒绝零假设表明模型与观测不一致，尚不能指定卫星，也不能直接认定是周跳。对方差因子未知、残差已筛选、非高斯或多窗口扫描的情形，应重新标定经验阈值。

### 5.3 为什么不能只看最大后验残差

无约束满秩 WLS 的残差协方差是

```math
\mathbf Q_r=\mathbf R-\mathbf A(\mathbf A^T\mathbf R^{-1}\mathbf A)^{-1}\mathbf A^T.
```

可计算 $`z_i=r_i/\sqrt{Q_{r,ii}}`$。高杠杆观测会把自身的故障吸收到估计里，使原始残差看似很小；$`Q_{r,ii}`$ 近零意味着自身几乎不能被检验。若白化后的投影矩阵为 $`\mathbf P_\perp=\mathbf I-\mathbf Q_1\mathbf Q_1^T`$，第 $`i`$ 行单星故障 $`a`$ 米所产生的非中心参数为

```math
\kappa_i=a^2\lVert\mathbf P_\perp\mathbf L_R^{-1}\mathbf u_i\rVert^2,
```

其中 $`\mathbf u_i`$ 是原观测空间的第 $`i`$ 个单位向量。给定目标检出率 $`1-\beta`$，可数值求解满足
$`\Pr[\chi^2_{m-p}(\kappa_*)>\tau]=1-\beta`$ 的 $`\kappa_*`$，继而得到

```math
\mathrm{MDB}_i=\frac{\sqrt{\kappa_*}}{\lVert\mathbf P_\perp\mathbf L_R^{-1}\mathbf u_i\rVert}.
```

将最小可探测偏差 MDB 除以波长，可判断当时几何对一周跳的检出能力。若分母接近零，应输出不可监测。若只考虑独立单行噪声，$`\kappa_i=(a/\sigma_i)^2(1-h_{ii})`$，$`h_{ii}`$ 为白化帽子矩阵对角元。它直接解释了为什么同一台手机的一周跳在不同历元难度不同。

### 5.4 留一预测与多卫星隔离

1. 暂时移除被检信号 $`i`$，用其他信号估计 $`\hat{\mathbf x}_{-i}`$。同一颗卫星多频可能共同故障时，另做整星留出。
2. 用解预测目标行，$`r_i^{(-i)}=y_i-\mathbf a_i\hat{\mathbf x}_{-i}`$。独立行条件下，$`S_i^{(-i)}=R_{ii}+\mathbf a_i\mathbf Q_{-i}\mathbf a_i^T`$，其中 $`\mathbf a_i`$ 是行向量。
3. 若 $`\hat{\mathbf x}_{-i}=\mathbf K_{-i}\mathbf y_{-i}`$，目标与其他行有相关性，则还要减去 $`2\mathbf a_i\mathbf K_{-i}\mathbf R_{-i,i}`$。星间差形成的公共参考噪声尤其容易漏掉。
4. 先确认留出后仍满秩、各钟可辨，子集整体检验通过，再看 $`r_i^{(-i)}/\sqrt{S_i^{(-i)}}`$。多次检验可以先按 Bonferroni 分配误警预算，然后在无故障路线标定实际每小时误警数。
5. 多星故障会相互掩盖。可按星组、星座、频率并行构造候选子集，或用 RANSAC 给出初始内点。候选解若代价近似且给出相反结论，保留“不确定”，禁止强行选择一颗卫星修复。

在有充分冗余时，留一检查的价值在于明确目标是否参与了自己的运动预测。它并不能制造额外自由度。仅有一个冗余度时，候选间往往难以区分。

### 5.5 与其他检测器交叉验证

**A. Doppler 积分。** 若 PRR 在两端可用且时间对齐，梯形近似给出

```math
r^D_i=\Delta L_i-\frac h2(q_{i,0}+q_{i,1}).
```

这里两项必须是同层级的原始量，或都扣除同一组改正。PRR 端点采样稀疏、接收机输出有效时刻偏离、急转弯、高 jerk 都会引入积分误差。高频 PRR 可逐段积分。粗略独立方差为 $`\sigma^2_{\Delta L}+(h/2)^2(\sigma^2_{q0}+\sigma^2_{q1})+\sigma^2_\mathrm{int}`$，相关时改用完整线性组合协方差。手机 TDCP 与 PRR 钟不一致时，按系统和信号组去除稳健公共偏移，或联合估计两个钟变化；目标行不宜用于自身基准。见 [Li23y](https://doi.org/10.1007/s10291-023-01440-6)、[Hu24e](https://doi.org/10.33012/2024.19883)。

**B. Code-minus-phase。** 由码和相位模型得

```math
\Delta(P-L)=2\Delta I-\lambda n+\Delta(B^P-B^L-w)+\Delta(m^P-m^L)+\Delta(\epsilon^P-\epsilon^L).
```

几何和同基准钟抵消，码噪声却没有消失。假设单历元码标准差为 2 m，独立时两历元约 2.83 m，一周 L1 只有 0.19 m。故手机 CMP 更适合作大异常辅助证据。若码、相位钟不同步，还会保留相对钟项。

**C. Geometry-free。** 对同一卫星同时、同钟的两频，

```math
\Delta(L_1-L_2)=-\Delta I_1+\Delta I_2+\lambda_1 n_1-\lambda_2 n_2+\cdots .
```

短时很灵敏，但当 $`\lambda_1n_1\approx\lambda_2n_2`$ 时不灵敏。例如 GPS L1/L5 上 $`(4,3)`$ 的相位组合变化约 −3.31 mm。双频数据中断、快速电离层变化都会削弱效果。见 [Xu20b](https://doi.org/10.3390/s20205756)、[Li24n](https://doi.org/10.1088/1361-6501/ad26c7)。

**D. Melbourne–Wübbena。** 以米为单位构造宽巷相位与窄巷码，

```math
L_W=\frac{f_1L_1-f_2L_2}{f_1-f_2},\quad
P_N=\frac{f_1P_1+f_2P_2}{f_1+f_2},\quad
MW=\frac{L_W-P_N}{c/(f_1-f_2)} .
```

稳定偏差下 $`MW`$ 的变化主要是 $`n_1-n_2`$ 和噪声。两个频率同周数跳变时该组合不敏感。注意这里 $`L`$ 用米，$`MW`$ 用周。不得把已经乘波长的量再当成 cycle。

**E. INS 预测几何。** 由两端天线位置得到 $`d_{\rho,\mathrm{INS}}^s`$，构造

```math
r_{\mathrm{INS}}^s=\Delta\ell^s-d_{\rho,\mathrm{INS}}^s-\widehat{\Delta b}_r^g.
```

用其他可靠卫星估钟，或在组内投影消钟。INS 在目标历元只能传播到 GNSS 更新之前；若先用待检相位更新 INS，再回头检验它，残差会偏小。方差计算见第 9 节。

| 检测方法 | 强项 | 哪些情况必须防范 |
|---|---|---|
| 接收机状态位 | 成本低，提供跟踪器内部事件 | LLI 漏报、状态语义不同、半周未解 |
| TDCP 几何残差 | 单频、不依赖噪声大的码 | 冗余不足、钟模型错误、多故障掩盖 |
| Doppler 积分 | 单星单频可计算 | 钟不一致、积分误差和延迟 |
| GF / MW | 双频组合提供互补方向 | 特殊整数对、缺频、手机码噪声 |
| INS 辅助 | 几何弱时提供预测 | 时间未对准、姿态和杆臂误差、惯导漂移 |
| 历史 PPP 相位创新 | 对已收敛长弧有价值 | 先验受污染、未收敛、参考基准变化 |

多种统计量共享相位、钟和 IMU，不能把多个 p 值当作相互独立的投票。可以联合建模，或用同一测试集标定决策树的误报和漏报。

### 5.6 多时间尺度与跨缺测

构造过去可靠历元 $`k-j`$ 到当前的长边 $`L_k-L_{k-j}`$，同时保留相邻短边。阶跃在跨越它的长边上持续显现，毛刺在绕开坏样本时消失，斜坡误差随跨度累积。长边方差由两个端点及中间模型确定。多个长边共享当前相位，联合检验时使用差分矩阵计算协方差，不能当作独立重复证据。

若使用单向 CUSUM，可在已去相关且已按场景标定的有符号残差上递推 $`C_k^+=\max(0,C_{k-1}^++z_k-\nu)`$，负侧用 $`-z_k`$。漂移率、门限和重置策略要在留出路线确定。直接对相关 TDCP 做独立噪声假设，给出的误警时间通常不可信。

缺测的中间历元不能伪造相位。保留上一可靠端点，若重现时硬件明确重启或信号类型改变，建立新弧。没有明确重置证据时，允许以实际跨度、INS 不确定度、可用时段的 Doppler、GF 和 PPP 历史创新评估衔接。跨缺测时不能用两个 PRR 端点假定中间运动已知。[Hu25g](https://doi.org/10.1007/s00190-025-02002-z) 已在手机 PPP 中研究了缺测衔接，[Nam26](https://doi.org/10.33012/2026.20588) 已研究多历元残差与参考历元选择。

<a name="s6"></a>

## 6. 从检测到模糊度管理

### 6.1 分清四个决策

检测回答是否有异常，隔离回答哪条观测异常，识别给出故障类型与可能的周数，修复把新弧与历史弧统一。前三步中的不确定性必须传到最后的状态决策。实际程序应将“测速能否使用这条边”和“PPP 能否继承旧模糊度”拆成两个返回值。

| 场景 | 对当前边 | 对 PPP 相位和状态 |
|---|---|---|
| 连续且各项通过 | 接受 | 正常使用原相位，保留历史 |
| LLI 可疑、独立预测良好 | 仅用于候选复核 | 调用 iterative PPP，按证据决定是否保留 |
| 确定的 ADR 重置、失去跟踪参考 | 旧边作废 | 建新弧，当前有效相位可成为下次参考 |
| 未标记的大异常，故障未分类 | 暂停 | 本历元跳过疑似相位，保留历史快照，码独立审核 |
| 已知广泛公共事件 | 先重新建钟或隔离产品边界 | 避免将公共事件均归为独立周跳 |
| 可信整数跳变但未启用修复 | 排除跨跳变边 | 解除受影响固定约束并重置相关模糊度 |
| 独立验证通过的整数修复 | 按统一后的参考重算 | 一处修正、一次更新，记录恢复前后状态 |

### 6.2 从米残差估计跳变周数

若留一预测残差 $`r`$ 由单个整周跳主导，可先计算 $`\hat n=r/\lambda`$，$`\sigma_{\hat n}=\sqrt{S}/\lambda`$。在理想零偏、高斯、单频、整周候选、标量取整下，

```math
P(\mathrm{round}(\hat n)=n)=2\Phi\big(0.5/\sigma_{\hat n}\big)-1 .
```

L1 上 $`r=0.197`$ m，$`\sqrt S=0.012`$ m 时，浮点约 1.035 周、标准差约 0.063 周，符合 +1 周的候选。若 $`\sqrt S=0.12`$ m，标准差约 0.631 周，简单取整成功概率仅约 57%。相同的米残差，决策可完全不同。上述概率不覆盖多路径偏差、未建模钟和半周问题。

对双频或多故障，用已隔离的候选列组成 $`\mathbf B_n`$，先将位移、钟投影出去，得到 $`\mathbf p=\mathbf J\mathbf n+\mathbf w`$，$`\mathbf J=\mathbf Q_2^T\mathbf L_R^{-1}\mathbf B_n`$。只有在 $`\mathbf J`$ 满列秩时才可形成无约束浮点解及完整协方差：

```math
\hat{\mathbf n}=(\mathbf J^T\mathbf J)^{-1}\mathbf J^T\mathbf p,\quad
\mathbf Q_n=(\mathbf J^T\mathbf J)^{-1},\quad
\check{\mathbf n}=\arg\min_{\mathbf n\in\mathbb Z^q}
(\mathbf n-\hat{\mathbf n})^T\mathbf Q_n^{-1}(\mathbf n-\hat{\mathbf n}).
```

可采用 LAMBDA 搜索并结合失败率控制、候选残差、未参与估计的频点或后续历元验证。单一 ratio 阈值不能保证所有几何下的误固定概率。浮点 PPP 也可研究整周增量修复，但条件是相位基准保持、跳变量具有整数性。半周状态改变、任意 ADR 重启或 OSB 切换不能强行整数化。

### 6.3 修复和重置在 EKF 里的实际含义

- **观测域修复**。以 $`L=\cdots+\lambda N`$ 为约定，若真实跳变为 $`+n`$，从本历元起的同一新弧累计扣除 $`\lambda n`$，保留原状态。只修改跳变发生的单个样本会在下一条边制造反向跳变。
- **状态域修复**。保持原相位不动。若状态以米计，$`B^+=B^-+\lambda n`$；若以周计，$`N^+=N^-+n`$。两种修复路径二选一。已确认为精确常量的平移本身不改变协方差，实际修复有错误概率，需保留验证和回退策略。状态若为 IF 或组合星间参数，先用对应变换映射跳变量。
- **重置**。删除旧状态或移除其固定约束，按新弧模型初始化。若新值由当前相位减预测距离构造，应正确处理与位置、钟、对流层和电离层的相关性。可以用扩散先验后仅处理一次当前观测。不可用当前相位精确初始化后又把同一条相位独立更新一次。
- **隔离**。短期不向 PPP 提供该相位，但保留最近可靠端点和旧状态协方差。若经后续观测证实为毛刺，可在当前时刻恢复连续弧；单路实时输出无需默默改写过去的轨迹。

在 PPP-AR 中，先解除涉及可疑弧的整数约束，检查基准星和固定子集，必要时重新选择独立模糊度。若固定已通过反馈写入浮点滤波器，删除一行固定标记不能撤销其历史影响，宜保留浮点备份或可回放检查点。

<a name="s7"></a>

## 7. TDCP 在 PPP 中的七种用法

### 7.1 原始相位更新前做质量控制

直接在观测预处理与模糊度管理之间插入 TDCP。主滤波器继续使用通过审核的 $`P,L`$ 和原有改正。TDCP 只决定观测是否参与、是否暂缓重置和是否需要再检验。这条路线不把相同相位作为两份高斯量测重复更新，仍需验证数据选择导致的统计偏差。适合从已有实时 PPP 开始。

对已有 iterative PPP，可分别检查原算法触发和没有触发的两组观测。前一组评估减少多少错误重置，后一组评估发现多少漏检。不宜只统计“保留模糊度的比例”，因为错误保留同样会增加这个比例。

### 7.2 速度或位移辅助 GNSS-only PPP 的时间更新

采用历元独立位置模型的动态 PPP 对当前历元的观测几何很敏感。用 TDCP 位移传播位置，

```math
\hat{\mathbf r}_k^-=\hat{\mathbf r}_{k-1}^++\hat{\mathbf d}_k,\qquad
\mathbf P_{rr,k}^-=\mathbf P_{rr,k-1}^++\mathbf Q_d+\mathbf C_{rd}+\mathbf C_{rd}^T .
```

其中 $`\mathbf C_{rd}`$ 是上一位置估计误差和位移估计误差的互协方差，误差方向必须一致。若有独立未建模运动误差，再加对应协方差。位置与钟、模糊度、对流层等的交叉块也要一起传播。若把位移用作控制输入，之后又用生成该位移的本历元相位做更新，会形成过程与观测相关性。

如滤波器原本含速度和加速度，匀加速状态下可量测 $`\bar{\mathbf v}_{01}=\mathbf v_k-\tfrac12h\mathbf a_k`$，对应速度和加速度块分别为 $`\mathbf I,-h\mathbf I/2`$。若直接用 $`[\mathbf0,\mathbf I,\mathbf0]`$，等价于忽略区间内加速度，必须说明适用条件。[Zan22](https://doi.org/10.33012/2022.18378) 和 [Wan26u](https://doi.org/10.1109/JIOT.2026.3730911) 分别提供手机约束滤波、车载 PPP 传播的直接对照。

### 7.3 诊断运动模型失配，调整预测协方差

对有预测速度的 PPP，计算

```math
\boldsymbol\nu_d=\hat{\mathbf d}_\mathrm{TDCP}-\hat{\mathbf d}_\mathrm{model},\quad
T_d=\boldsymbol\nu_d^T
(\mathbf Q_T+\mathbf Q_M-\mathbf C_{TM}-\mathbf C_{TM}^T)^{-1}\boldsymbol\nu_d .
```

当 TDCP 内部几何、产品和逐星检验均通过，而多条独立运动证据指向加减速或转弯时，可以增大运动子块过程噪声。若只有单星偏离，应优先检查观测；若所有卫星沿公共钟列变化，优先检查钟。避免把单星多路径解释成整车机动。[Wan26t](https://doi.org/10.1109/TIM.2026.3654701) 已将这类思想用于手机动态 PPP。

若需要放大某状态的协方差，使用 $`\mathbf P'\!=\mathbf D\mathbf P\mathbf D^T`$ 或加半正定噪声项，保留可解释的交叉块。不要随意按元素改写协方差。量测数据驱动的自适应策略会改变创新分布，需要独立验证。

### 7.4 码平滑、时间相关码误差与 CEPPP

单频 Hatch 平滑可写成

```math
\widetilde P_k=\frac{1}{n_k}P_k+
\left(1-\frac1{n_k}\right)(\widetilde P_{k-1}+\Delta L_k).
```

因为 $`\Delta P-\Delta L`$ 含 $`2\Delta I`$，长时间的单频平滑可能发生码相发散。还应处理周跳、码相钟不一致、窗口启动和重置。平滑码和相位、TDCP 相关。已经用原始码和相位的 PPP 不能直接再加入平滑码作为独立观测。[Li20r](https://doi.org/10.1109/ACCESS.2020.2990132) 为 SPP 应用，[Gao25c](https://doi.org/10.1007/s10291-025-01872-2) 讨论利用时间差分信息建模有色码噪声，二者的适用范围不同。

当目标卫星只有码而缺相位时，无法得到该星本身的 TDCP。可用其他可靠相位估整车位移，并用同一时段的**码钟**变化预测目标码。若使用相位钟，先验证码相钟差变化可忽略或显式估计。双历元码都存在时：

```math
r_i^{P}=\Delta P_i-\widehat{\Delta\rho_i}-
\widehat{\Delta b^P_r}+\Delta\widehat b^s
-\Delta\widehat T_i-\Delta\widehat I_i-\Delta\widehat B_i^P .
```

它适于筛查突变，恒定的 15 m NLOS 偏差可能在差分中几乎消失，仍要使用绝对码创新。若这是该星第一次出现，连 $`\Delta P_i`$ 也不存在，此时用全局运动预测形成当前码 O−C。

**可研究的 CEPPP 决策量**。在给定其他观测后的先验下，一条独立候选码的线性化行 $`\mathbf h`$、方差 $`R`$，有 $`S=\mathbf h\mathbf P^-\mathbf h^T+R`$，$`\mathbf K=\mathbf P^-\mathbf h^T/S`$。令 $`\mathbf E_H`$ 提取局部水平分量，则无偏条件下水平协方差迹下降量为

```math
G_H=\mathrm{tr}[\mathbf E_H\mathbf K S\mathbf K^T\mathbf E_H^T].
```

若候选还可能有未计入 $`R`$ 的偏差 $`b`$，且在该条件下与先验误差独立，预期损失近似为
$`L_H=\lVert\mathbf E_H\mathbf K\rVert^2\,\mathbb E[b^2]`$。可以比较 $`G_H-L_H`$ 在不同权重下的变化，用 TDCP 一致性、码绝对创新和环境特征预测偏差风险。这是待检验的设计。若风险已经纳入 $`R`$，不得再次扣除。多星有相关性时应分组条件化；若偏差与先验相关，还需交叉项。该方法适合检验“新增卫星究竟帮了哪些历元”。

### 7.5 用 TDCP 替代短弧的原始相位

可按弧段明确分流：稳定长弧走原 PPP 载波和模糊度；某些跟踪时间短但连续性可靠的弧只给 TDCP；码和外部绝对信息继续锚定位置。首个相位只作为 TDCP 参考。短弧转长弧时从未用过的新参考起点重新初始化，或显式携带已有相关性。不能把已经进入 TDCP 的端点立刻当独立 PPP 初始相位。

在全部相位都被差分的方案里，模糊度维数可降低，绝对位置、接收机绝对钟和慢变参数的信息结构也会改变。需要明确估计器究竟是精密改正支持的码加相对相位系统，还是仍有完整的原相位 PPP/PPP-AR。参见 [Yu18](https://doi.org/10.1007/s00190-018-1201-8)、[Gui22](https://doi.org/10.33012/2022.18331)。

### 7.6 收敛、重收敛和短时中断

TDCP 可以减少历元之间的运动不确定性，在伪距噪声较大时传递已有位置精度，或在误报被纠正后保留已收敛模糊度。它无法独立消除初始位置偏差，也无法在无任何连续相位时生成新的卫星观测。应分开统计首次收敛、遮挡后重收敛、连续弧利用率、错误固定和失锁期间的纯惯导性能。平滑的相对轨迹可能整体偏移。

### 7.7 滑窗与因子图

一个相位差因子连接两个历元。若同星有 $`n`$ 条连续相位，可用 $`n-1`$ 条相邻差分或满秩的窗口左零空间消常量模糊度。若同时加入相邻边和一条跨越这些边的长边，必须记住长边等于短边之和。图的边数增加不代表独立信息增加。[Bai21b](https://doi.org/10.1109/TAES.2022.3149730)、[Lyu21](https://doi.org/10.1109/tim.2021.3125990)、[Bai24](https://doi.org/10.1109/TITS.2023.3317275)、[Wan26w](https://doi.org/10.1016/j.asr.2026.10.063) 可用于学习窗口内的约束构造。实时 EKF 可以只保留一个历史快照或固定长度窗口，输出仍是单路当前状态。

<a name="s8"></a>

## 8. 最容易出错的理论问题：重复使用载波相位

### 8.1 同一对相位与其差分的秩

设两端原相位白噪声独立且方差 $`\sigma^2`$，把 $`L_0,L_1,\Delta L`$ 一起送入滤波器，有

```math
\mathbf z=\begin{bmatrix}1&0\\0&1\\-1&1\end{bmatrix}
\begin{bmatrix}L_0\\L_1\end{bmatrix},\quad
\mathbf R_z=\sigma^2\begin{bmatrix}
1&0&-1\\0&1&1\\-1&1&2
\end{bmatrix}.
```

该矩阵秩为 2。第三行量测是前两行的确定线性组合。用对角阵代替会人为提高相对位移方向的权重。即便没有把两条原相位同时放进本历元更新，若上一相位已经进入先验，依赖依然存在。仅把 TDCP 方差扩大两倍不能使这些信息独立。

**数值例子**。一维两端真位置未知，各有一条方差 $`\sigma^2`$ 的直接观测。两观测做差的正确方差是 $`2\sigma^2`$。若将同一差值当第二条独立位移观测再融合，形式方差降成 $`\sigma^2`$，实际估计值丝毫没有改变，实际方差仍是 $`2\sigma^2`$。这种不一致往往会在故障检验、整数固定和下一个 GNSS 中断中显现。

### 8.2 连续差分之间的负相关

把 $`n`$ 个原相位堆叠，令 $`\mathbf D`$ 的每行在相邻列写 $`-1,+1`$。对任意原协方差 $`\boldsymbol\Sigma`$，

```math
\boldsymbol\Sigma_\Delta=\mathbf D\boldsymbol\Sigma\mathbf D^T.
```

白噪声等方差下，三个相邻增量的协方差为

```math
\sigma^2\begin{bmatrix}2&-1&0\\-1&2&-1\\0&-1&2\end{bmatrix}.
```

相邻相关系数为 −0.5。若两个不同跨度的差分都用相同的首端参考，例如 $`L_1-L_0,L_2-L_0`$，相关系数反而是 +0.5。缺测、重采样、共用参考星、组合观测和有色噪声会改变这些数值。

考虑一颗连续跟踪的理想卫星，$`\sum_{i=1}^{n}\Delta\epsilon_i=\epsilon_n-\epsilon_0`$，方差仅 $`2\sigma^2`$，误当独立则为 $`2n\sigma^2`$。因此忽略相关性可能把某些方向估得过好，也可能过差。实际三维位移积分还涉及几何变化、卫星切换、模型误差等，不会普遍满足单星望远镜求和。

### 8.3 为什么完整差分与消去浮点模糊度可以等价

设同一连续弧的线性化观测为

```math
\mathbf l=\mathbf H\mathbf x+\mathbf1 B+\boldsymbol\epsilon,\quad
\mathrm{Cov}(\boldsymbol\epsilon)=\boldsymbol\Sigma,\quad
\mathbf W=\boldsymbol\Sigma^{-1}.
```

$`B`$ 是无先验约束的常量实数模糊度。给定 $`\mathbf x`$，令 $`\mathbf v=\mathbf l-\mathbf H\mathbf x`$，则
$`\hat B=(\mathbf1^T\mathbf W\mathbf1)^{-1}\mathbf1^T\mathbf W\mathbf v`$。代回最小二乘目标函数：

```math
J_\mathrm{elim}=\mathbf v^T
\big[\mathbf W-\mathbf W\mathbf1(\mathbf1^T\mathbf W\mathbf1)^{-1}
\mathbf1^T\mathbf W\big]\mathbf v .
```

若 $`\mathbf D`$ 满行秩、行数 $`n-1`$ 且 $`\mathbf D\mathbf1=0`$，则

```math
\boxed{\mathbf D^T(\mathbf D\boldsymbol\Sigma\mathbf D^T)^{-1}\mathbf D
=\mathbf W-\mathbf W\mathbf1(\mathbf1^T\mathbf W\mathbf1)^{-1}\mathbf1^T\mathbf W .}
```

证明思路：令 $`\boldsymbol\Sigma=\mathbf L\mathbf L^T`$。$`\mathbf D\mathbf L`$ 的零空间恰由 $`\mathbf L^{-1}\mathbf1`$ 张成。白化后，两边对应的都是到该方向正交补的投影，左右再乘 $`\mathbf L^{-T}`$ 与 $`\mathbf L^{-1}`$ 即得上式。

因此，在同一线性化点、相同观测和其他先验、自由常量模糊度、保留全部独立差分及正确权阵时，TDCP 与浮点消元对其他参数给出相同信息。**已有窄先验、跨窗口的模糊度信息、整数固定、时变模糊度、删边和不同鲁棒权都会改变比较条件。** 这条等价性可直接写成回归测试。

旧弧已有外部约束时，另一种无损表示是保留第一条相位和后续差分，用满秩可逆矩阵 $`\mathbf T=[\mathbf u_1,\mathbf D^T]^T`$ 同时变换观测、设计矩阵和协方差。首项与第一条差分的互协方差不是零。若改用滑窗，应把窗口外历史信息作为边缘化先验保留。

### 8.4 为什么实际论文仍然能改善定位

- 基线中部分短弧相位被丢弃，TDCP 利用了原先没有进入解算的弧段。
- TDCP 辅助辨别不必要的重置和漏检，改变了实际使用的相位、先验和故障集合。
- 滤波器的运动模型或权重不准确，TDCP 为模型检验和自适应调节提供了数据。
- 采用原始相位之外的 IMU、Doppler、地图或车辆约束，增加了其他来源的信息。
- 某种方案仅改变了权重，在当前数据集上偶然改善 RMSE。应通过协方差覆盖率、交叉设备测试和故障场景验证。

对任何声称“再加一条 TDCP 使 PPP 更好”的实验，首先列出它增用了哪些原始观测、改变了哪些约束、怎样处理同源相关性，再解释精度差异。

### 8.5 核对相关噪声的 Kalman 更新

定义先验误差 $`\mathbf e^-=\mathbf x-\hat{\mathbf x}^-`$，创新 $`\boldsymbol\nu=\mathbf H\mathbf e^-+\mathbf v`$，$`\mathbf C=\mathrm{Cov}(\mathbf e^-,\mathbf v)`$，$`\mathbf R=\mathrm{Cov}(\mathbf v)`$。由联合条件均值与协方差得

```math
\begin{aligned}
\mathbf S&=\mathbf H\mathbf P^-\mathbf H^T+\mathbf R+
\mathbf H\mathbf C+\mathbf C^T\mathbf H^T,\\
\mathbf K&=(\mathbf P^-\mathbf H^T+\mathbf C)\mathbf S^{-1},\\
\mathbf P^+&=\mathbf P^--\mathbf K\mathbf S\mathbf K^T .
\end{aligned}
```

若新观测噪声为 $`\epsilon_k-\epsilon_{k-1}`$，而上一原相位通过 $`\mathbf K_{k-1}`$ 进入估计，忽略其他相关且相邻噪声独立时，上一误差项 $`-\mathbf K_{k-1}\epsilon_{k-1}`$ 传播后对 $`\mathbf C`$ 贡献 $`+\boldsymbol\Phi\mathbf K_{k-1}\mathbf R_{k-1}`$。该例仅说明相关性的来源，实际选择矩阵、卫星增删、复用 TDCP 和鲁棒筛选都会改变它。

不能仅靠写出 $`\mathbf C`$ 的通式就宣称正确处理了重复信息。若创新协方差因确定性重复而奇异，应删掉冗余行或先做秩揭示分解；给对角线随意加小量会改变问题。对工程第一版，优先使用第 7.1 节的只质控路径。

<a name="s9"></a>

## 9. PPP/IMU 融合：从松组合到两历元紧组合

### 9.1 先决定 TDCP 在系统里的职责

| 结构 | 传入主滤波器的量 | 优点 | 需要付出的代价 |
|---|---|---|---|
| 单独测速与监测 | 仅状态标志，输出位移和速度供分析 | 最小改动，容易隔离观测问题 | 不直接提供运动更新 |
| INS 辅助相位审核 | 逐星 INS 预测残差、是否可保留旧弧 | 几何退化时仍可检查部分方向 | 需要准确的时间、杆臂、预测位移协方差 |
| 松组合 | 三维 TDCP 位移和完整协方差 | 接口简单，容易与已有 PVT 更新对接 | 依赖足够卫星，必须处理与 PPP 位置及 INS 的相关性 |
| 两历元紧组合 | 逐星改正相位差、两端状态 | 可利用不足四颗卫星时的部分约束 | 历史状态、钟、噪声相关性和退化方向均需显式处理 |
| 窗口相位约束 | 多历元相位投影及边缘化先验 | 适合复杂弧段和历史相关性 | 时间和内存开销更高，可作为离线参照 |

IMU 的主要作用是提供高频姿态、速度和位置传播。TDCP 为 GNSS 天线的短时运动提供外部观测；对加计、陀螺零偏和姿态的修正主要经状态相关性以及杆臂项传递。单天线 TDCP 并不直接测出完整姿态。

### 9.2 误差状态与杆臂

以 ECEF 为例，核心状态可写成

```math
\delta\mathbf x=[\delta\mathbf r_I^T,\delta\mathbf v_I^T,
\delta\boldsymbol\theta^T,\delta\mathbf b_a^T,\delta\mathbf b_g^T,
\delta\mathbf b_r^T,\delta\dot{\mathbf b}_r^T,\delta Z_w,
\delta\mathbf I^T,\delta\mathbf B^T,\delta\tau]^T .
```

后几项按主解所需取舍。$`\delta\tau`$ 是 GNSS 与 IMU 的相对采样时间误差，单位 s，区别于接收机钟差 $`\delta b_r`$ 的 m。设 $`\mathbf l^b`$ 从 IMU 指向天线，$`\mathbf C_b^e`$ 把机体系转到地固系，

```math
\mathbf r_A^e=\mathbf r_I^e+\mathbf C_b^e\mathbf l^b,\qquad
\mathbf v_A^e=\mathbf v_I^e+\mathbf C_b^e(\boldsymbol\omega_{eb}^b\times\mathbf l^b).
```

$`\boldsymbol\omega_{eb}^b`$ 为机体相对地球的角速度，使用陀螺时应按机械编排处理偏差和地球自转。角速度 30°/s、垂直于旋转轴的杆臂 0.4 m 时，速度差约 0.209 m/s，足以压过厘米每秒级 TDCP。手机内部 GNSS 天线与 IMU 的杆臂，和手机相对车顶 SPAN 天线的真值转换杆臂，是两套参数。

采用右扰动 $`\mathbf C_\mathrm{true}=\hat{\mathbf C}(\mathbf I+[\delta\boldsymbol\theta]_\times)`$，$`\delta\boldsymbol\theta`$ 在机体系表示，得到

```math
\delta\mathbf r_A=\delta\mathbf r_I-
\hat{\mathbf C}[\mathbf l^b]_\times\delta\boldsymbol\theta+
\hat{\mathbf C}\delta\mathbf l^b
=\mathbf J_A\delta\mathbf x .
```

固定杆臂时删除最后一项。若惯导采用左扰动、姿态误差定义相反或位置为大地经纬高，必须重新映射 Jacobian。建议对每一列做中心有限差分检查。

### 9.3 松组合的两历元位移观测

以“测量减预测”定义

```math
\boldsymbol\nu_d=\hat{\mathbf d}_T-(\hat{\mathbf r}_{A,1}-\hat{\mathbf r}_{A,0}),\qquad
\mathbf H_d=[-\mathbf J_{A,0},\ \mathbf J_{A,1}].
```

这里扩展状态按旧、新排列。两端天线位置协方差为 $`\mathbf P^A_{ij}=\mathbf J_{A,i}\mathbf P_{ij}\mathbf J_{A,j}^T`$，则

```math
\mathbf P_{\Delta A}=\mathbf P^A_{11}+\mathbf P^A_{00}-\mathbf P^A_{10}-\mathbf P^A_{01}.
```

若 TDCP 和状态误差独立，创新协方差为 $`\mathbf P_{\Delta A}+\mathbf Q_d`$。相关时使用第 8.5 节。两端惯导位置往往高度相关。仅将两个绝对位置方差相加通常过度放宽门限；只使用当前位置方差同样没有严格依据。若对位移除以 $`h`$ 转成速度，创新和 H 均除以 $`h`$，协方差则除以 $`h^2`$，应得到相同的更新结果。

### 9.4 紧组合的逐星观测

以已经改正卫星钟、几何以外确定项的相位为例，令 $`\mathbf J_b^g`$ 取出相位钟，$`\mathbf J_T`$ 和 $`\mathbf J_I`$ 分别表示剩余对流层和斜电离层项对应 Jacobian。定义单端一行

```math
\mathbf H_j^s=-\mathbf e_j^{sT}\mathbf J_{A,j}
+\mathbf J_{b,j}^g+\mathbf J_{T,j}^s-\gamma_f\mathbf J_{I,j}^s.
```

同弧常量模糊度已消去。两端的残差和矩阵为

```math
\nu^s=(L_1^s-L_0^s)-[\hat h_1^s-\hat h_0^s],\qquad
\mathbf H_\Delta^s=[-\mathbf H_0^s,\ \mathbf H_1^s].
```

$`\hat h`$ 是与原相位同量纲的非模糊度预测。旧位置块正、新位置块负，旧钟负、新钟正。若采用星间差，则对 $`\boldsymbol\nu,\mathbf H,\mathbf R`$ 同时做变换。若另设每组 $`\Delta b`$，不能又把同一个钟变化当成独立端点自由参数。可以只对残差投影消钟，但投影后的残差行需重新白化。

例如仅有两颗同组卫星时，消去公共钟后可形成一个沿 $`\mathbf e_1-\mathbf e_2`$ 的标量约束。它可能改善 INS 某个方向的方差，却没有能力给出完整三维速度，也没有独立故障冗余。

### 9.5 如何在实时 EKF 中保留上一历元

设 $`t_0`$ 更新后状态误差协方差为 $`\mathbf P_0`$，克隆矩阵 $`\mathbf J_c`$ 选择上一天线位置、所需相位钟、大气状态等。克隆是同一随机变量的副本。若 IMU 从 $`t_0`$ 到 $`t_1`$ 的累计转移矩阵为 $`\boldsymbol\Phi`$，过程噪声为 $`\mathbf Q`$，且区间内无其他更新，则

```math
\mathbf P_\mathrm{aug}^-=
\begin{bmatrix}
\mathbf J_c\mathbf P_0\mathbf J_c^T&
\mathbf J_c\mathbf P_0\boldsymbol\Phi^T\\
\boldsymbol\Phi\mathbf P_0\mathbf J_c^T&
\boldsymbol\Phi\mathbf P_0\boldsymbol\Phi^T+\mathbf Q
\end{bmatrix}.
```

区间内如果还有 NHC、ZUPT、气压计等更新，必须更新整个增广协方差，不能事后仅由 $`\Phi`$ 复原交叉块。完成当次两端更新后，在协方差形式中保留当前状态的边缘均值及对应子块，再创建下一个克隆。信息矩阵形式需要 Schur 补。误差状态反馈重置时相应变换交叉块。

**状态克隆只能解决跨历元的状态不确定性。** 上一条相位噪声同时进入两条相邻 TDCP 的问题依然存在。可按下列顺序验证：

1. 先实现不重叠的相位对，如 $`(0,1),(2,3)`$，只在测试分支中使用，相关端点不得又给普通相位更新。独立白噪声假设下可隔离共享相位问题，但牺牲可用率。
2. 建立小窗口原始相位与自由模糊度的批处理基准，或按 $`\mathbf D\boldsymbol\Sigma\mathbf D^T`$ 白化差分，并保留窗口外必要先验。
3. 要逐历元用全部相邻边时，可增广上一端点相位噪声，或实现严格的相关噪声滤波。每个新端点噪声 $`\boldsymbol\epsilon_k`$ 以其协方差独立引入，差分量测噪声部分显式为 $`-\boldsymbol\epsilon_{k-1}+\boldsymbol\epsilon_k`$。更新后保留 $`\boldsymbol\epsilon_k`$ 的后验及与导航状态的交叉块，边缘化旧噪声，避免在 R 里再加同一份相位噪声。若原相位噪声有色，应改用对应的转移模型。此处仅描述 TDCP 分支，仍不得叠加同源冗余相位。
4. 与批处理对比当前边缘估计、协方差和白化创新。只对齐轨迹均值无法验证相关性是否正确。

### 9.6 一种常见近似的代价

若 $`\delta\mathbf x_1=\boldsymbol\Phi\delta\mathbf x_0+\mathbf w`$，且同维 $`\Phi`$ 可逆，消去旧状态时

```math
\boldsymbol\nu=
(\mathbf H_1-\mathbf H_0\boldsymbol\Phi^{-1})\delta\mathbf x_1
+\mathbf H_0\boldsymbol\Phi^{-1}\mathbf w+\mathbf v_\Delta .
```

此处 $`\mathbf H_0,\mathbf H_1`$ 使用第 9.4 节的**单端**符号。新增噪声项含驱动当前状态的同一过程噪声。即使原量测噪声与过程噪声独立，变换后也往往相关。状态增删、钟重置和误差反馈后，简单求逆更不可靠。[Kim19c](https://doi.org/10.3390/s19143084) 的延迟状态滤波与 [Don20](https://doi.org/10.3390/s20020561) 的状态转移思路可对照阅读。

<a name="s10"></a>

## 10. 用 TDCP 研究实时 GNSS/IMU 时间校准

### 10.1 四个时间问题要分别记录

| 问题 | 物理定义 | 处理路径 |
|---|---|---|
| GNSS 接收机钟 | 传播时间观测中的公共距离偏差及其变化 | 估计钟、钟漂、系统间偏差或同组作差 |
| 跨传感器时偏 $`\tau`$ | 同一物理事件在 GNSS 与 IMU 轴上的时间标签不同 | 建立时钟映射，估计剩余偏差 |
| 到达延迟 | 采样完成到程序收到观测之间的时间 | 缓存、按测量时刻更新、重传播或延迟量测算法 |
| 异步采样 | 陀螺、加计和 GNSS 不必同频同相位 | 按真实事件分段积分，保留不同采样时标和间隔 |

还需区分 GNSS 原始观测的采样延迟和 SSR 改正龄期。若只有到达时刻没有采样时刻，固定传输延迟与时标偏差可能不可分辨。

### 10.2 时间偏差观测方程

定义 $`\tau>0`$ 表示 GNSS 时间 $`t`$ 对应 IMU 轴上的 $`t+\tau`$。先在固定 GNSS 测量区间求 $`\mathbf d_T`$，再在移动的 IMU 区间计算天线位移

```math
\mathbf d_I(\tau)=\mathbf r_A(t_1+\tau)-\mathbf r_A(t_0+\tau),\qquad
\boldsymbol\nu(\tau)=\mathbf d_T-\mathbf d_I(\tau).
```

对两个积分边界同时求导：

```math
\frac{\partial\mathbf d_I}{\partial\tau}
=\mathbf v_A(t_1+\tau)-\mathbf v_A(t_0+\tau),\qquad
\frac{\partial\boldsymbol\nu}{\partial\tau}=-\Delta\mathbf v_A .
```

因此非线性优化中残差导数为负；EKF 的观测函数为 $`\mathbf d_I`$，以真值减名义值定义误差时，创新对待估误差的 H 列是 **正** $`\Delta\mathbf v_A`$。两种符号在代码中不能混淆。若在逐星模型里仅移动接收机状态的取样时刻，固定 GNSS 卫星时刻和钟，几何预测的时偏列为 $`-\mathbf e_1^T\mathbf v_{A,1}+\mathbf e_0^T\mathbf v_{A,0}`$。若同时改动 GNSS 时间本身，卫星位置、卫星钟及其他时间函数也需重算。

若要估计时钟漂移，写 $`\tau(t)=\tau_0+\dot\tau(t-t_*)`$，则对 $`\dot\tau`$ 的位移导数为 $`(t_1-t_*)\mathbf v_{A,1}-(t_0-t_*)\mathbf v_{A,0}`$。需评估增加的自由度能否与速度尺度误差、IMU 偏差分离。第一版可先只估常量或慢变时偏。

### 10.3 可观测性与校准边界

在忽略其他未知参数的理想条件下，设窗口各段位移残差独立，则时间偏差信息量为

```math
\mathcal I_\tau=\sum_k\Delta\mathbf v_{A,k}^T
\mathbf S_k^{-1}\Delta\mathbf v_{A,k},\qquad
\sigma_\tau\gtrsim 1/\sqrt{\mathcal I_\tau}.
```

共用相位时应堆叠完整协方差。若同时估计姿态、加计偏差、初速和杆臂，实际可用信息应从联合信息矩阵消去其他参数 $`\mathbf x`$：
$`\mathcal I_{\tau|\mathbf x}=\mathcal I_{\tau\tau}-\mathcal I_{\tau x}\mathcal I_{xx}^{-1}\mathcal I_{x\tau}`$。不可逆时先分析可辨识子空间。单看加速度大小并不能保证可观测。

- 静止或匀速直线时 $`\Delta\mathbf v_A\approx0`$，位移时偏近乎不可辨。维持传播，不应让噪声驱动校准。
- 速度大小恒定但持续转弯时，方向变化提供信息。方向变化也会放大杆臂建模错误。
- 单方向恒加速能产生灵敏度，却容易与初速度、尺度和加计偏差耦合。应覆盖转弯、不同方向加减速、不同速度和静止片段。
- 示例：一个方向的速度增量为 2 m/s，时偏 50 ms 会导致约 0.10 m 的位移差。若该方向位移标准差为 0.02 m，忽略其他误差时单段形式时偏标准差约 10 ms；若速度增量只有 0.05 m/s，形式标准差增至 400 ms。

### 10.4 严格因果、单路输出方案

1. 优先建立 Android 单调时钟到 GNSS 时间的映射。校准器只估计映射后残差。时间戳跳变时分段，禁止把时基重启解释为车辆运动。
2. 保存按采样时刻排序的 IMU、产品到达记录和滤波检查点。只使用处理时刻已经到达的观测。正时偏需要的端点尚未到达时，设置可声明的固定输出延迟，或等待该区间完整后更新并重传播到当前时刻。
3. 在完全位于过去的滑窗内，对少量时偏候选计算稳健的位移残差代价，保留相同有效区间以免某个候选仅因删掉难例而胜出。粗初始化完成后可转入小量线性化更新。
4. 仅在有效激励、可靠连续弧、产品稳定和可辨识性满足要求时更新时偏。无信息段保持估计并传播不确定度。若存在多个代价谷，输出未收敛。
5. 保持一个对外实时结果。若迟到 GNSS 被用于旧时刻更新，重放其后全部 IMU 和其他已接受更新，避免重复融合。记录处理延迟、缓存越界和重传播代价。GNSS 与 IMU 已由同一主滤波器互相校正时，独立校时支路需评估共用信息，优先离线诊断后再纳入联合状态。

相关工作边界：[Mot26](https://doi.org/10.33012/navi.776) 使用整条路线估常数时偏，[Liu26x](https://doi.org/10.1109/TIM.2026.3746783) 研究因果异步手机松组合与双时偏估计，[Sko11](https://doi.org/10.1109/TITS.2011.2126569) 已将时间同步误差作为状态。这里提出的 TDCP 区间位移校时与可观测性门控是待验证方案，不能据此声称首次提出。

<a name="s11"></a>

## 11. Android、RINEX、多星座与精密改正的实际问题

### 11.1 输入标准化

| 数据字段或事件 | 建议在适配层完成的操作 |
|---|---|
| Android `AccumulatedDeltaRangeMeters` | 已为米，以距离增加为正。不要把 ADR 再乘波长。检查导出软件是否另行翻转过符号 |
| Android `PseudorangeRateMetersPerSecond` | 已为 m/s，距离增加为正。在与 RINEX Doppler 比较之前先统一符号、钟和时间 |
| `AccumulatedDeltaRangeState` | 检查 VALID、RESET、CYCLE_SLIP 及半周状态。有效且本历元 RESET 的相位可作下一条边的起点，不能用来跨越这次重置 |
| `HardwareClockDiscontinuityCount` | 计数变化切分时钟段并检查全部弧的连续性。它本身不能证明每颗卫星都发生了整周跳 |
| `GnssClock` 和 `SensorEvent.timestamp` | 优先检查是否可用共同的 elapsed realtime 时基以及不确定度。GNSS 接收机时钟另按 FullBias、Bias 与信号时间信息映射。不可用回调到达时刻直接当采样时刻 |
| RINEX L、D 及 LLI | L 通常为周，D 为 Hz，按实际信号频率转换。核查接收机与转换程序的钟改正、相位偏移和 LLI 解释。转换后不要重复扣钟 |
| GLONASS FDMA | 从卫星实际频率通道获得波长。通道未知时不得使用固定 GPS 波长 |
| 同星同频不同追踪码 | 以系统、PRN、信号代码、频率/通道、接收机和弧号联合索引。跳码、天线或前端切换时先检查是否共享相位基准 |

Android 官方说明见 [GnssMeasurement](https://developer.android.com/reference/android/location/GnssMeasurement)、[GnssClock](https://developer.android.com/reference/android/location/GnssClock) 和 [SensorEvent](https://developer.android.com/reference/android/hardware/SensorEvent)。某些数据集中未记录完整的单调时钟字段，应据实标记时基质量。不同机型的硬件实现不能仅凭 API 字段名称判定一致。

**上机前的符号测试**：找一段开阔静态数据，画出每颗卫星的 $`\Delta ADR/h`$、平均 PRR 和 $`-\lambda D`$。未扣钟时先比较趋势，再看减掉同组中位数后的差值。若两条曲线镜像，先检查符号。若所有星在同一时刻出现共同偏移，检查钟。若只有一颗星出现阶跃，检查跟踪状态、产品和相位异常。

### 11.2 HAS、广播星历和其他 SSR 改正源

TDCP 对离散的模型切换很敏感。例如旧星历算出的卫星钟与新星历相差 0.08 m，在 1 s TDCP 中可表现为 0.08 m/s 的单星异常，即使真实信号连续。Freda 等提出在相邻两历元采用同一套广播星历重算卫星位置与钟，以减少切换跳变。

对 HAS、GDGPS 或 HAS+BRDC 混合实现，建议每个端点保存

- 广播星历 IOD、精密产品来源、轨道和钟改正参考时刻、版本、龄期、可用时刻；
- 参考信号和偏差基准、OSB 应用方式、相位偏差不连续标志（若产品提供）；
- 所用频点、波长、天线参考点和实用改正值，并分开保存观测值与模型值。

在产品切换处，若有效期和实时可用性允许，应在同一基准上双算两端，比较几何与钟模型的变化。若发生 IOD 不匹配、产品有效期越界、偏差参考不可转换或改正中断，隔离该边并保留原始观测供复查。不得外推失效改正，也不能用回放时才得到的未来产品冒充实时数据。若原 PPP 相位基准也发生变化，需同步转换相应状态或建立新弧。只丢一条 TDCP 对主解的基准变化无效。

HAS 只覆盖部分星座时，其他星座可按实际可用产品建模。不同来源质量差异通过分组残差标定。稳定的观测特定偏差（OSB） 在同弧差分中可以消掉，不意味着没有相位产品的系统因此可以无条件 PPP-AR。

### 11.3 低成本手机常见误判

- **表面时偏实际是半历元平均速度问题。** 先以同区间参考位移比较。
- **TDCP 与 Doppler 共钟假定错误。** 分组画出两套钟漂差，比较单钟、双钟和星间差。
- **手机频繁缺 L5。** L1 的良好弧不应随 L5 中断而被无条件重置；IF 主解则必须检查组合所依赖的两条弧。
- **码异常引起相位误判。** 用独立的相位几何检验复核 CMP/MW 报警，避免将码噪声误当载波断弧。
- **只保存上一条通过审核的端点。** 一次异常可能使其后的所有候选都跨越未知事件。应同时保存上次原始、上次可信和新弧候选端点。
- **把修复后的相位写回原始缓存。** 会破坏重放和审计。原始观测只读，修复表单独版本化。

<a name="s12"></a>

## 12. 接入已有 C++ PPP/IMU 程序的方案

以下为模块边界和伪代码，不假设已有仓库包含同名类或函数。主线使用单路前向实时 EKF。若现有代码每颗卫星一进来就依据 LLI 立即清空模糊度，应把该操作分为“记录事件”和“提交动作”两步。明确硬件重置仍应禁止跨段相位复用。

### 12.1 数据流

```mermaid
flowchart TD
    A["原始 GNSS、IMU、实时改正"] --> B["统一时标、单位、信号标识"]
    B --> C["传播 INS 或 PPP，保存更新前快照"]
    C --> D["配对两端观测，检查产品与跟踪基准"]
    D --> E["TDCP 位移、钟增量与几何冗余"]
    C --> F["同区间天线位移及协方差"]
    E --> G["留一残差、Doppler、GF 与公共模式检查"]
    F --> G
    G --> H["为每条信号选择保留、隔离、重置或修复"]
    H --> I["CEPPP 码筛选与相位审核"]
    I --> J["从同一先验执行一次主滤波更新"]
    J --> K["提交弧段、历史状态和诊断日志"]
    K --> L["单路位置、速度、姿态和质量标志"]
```

第一版只记录 TDCP 和惯导位移的对比结果。若没有 IMU，可以改用已有运动模型作为可选比较。真正启用 TDCP 量测更新时，先按信号分配相位使用权，再形成最终观测集合。

### 12.2 最小接口

```cpp
// 示意接口。向量默认 ECEF，长度 m，时间 s，协方差为相应单位的平方。
struct SignalKey {
    int receiver, system, prn, signalCode, frequencyChannel;
};
struct PhaseEndpoint {
    SignalKey key;
    int64_t timeNs;                  // 统一时标，相减后再转 double 秒
    double rawPhaseM, lambdaM, prrMps, cn0, elevationRad;
    double correctionM, phaseVarM2;  // C 的符号见 1.3
    uint32_t adrFlags, lli, clockSegment;
    ProductTag product;              // 保存来源/IOD/龄期/偏差基准
    Vec3 satTxInRxFrameM;
    bool phaseValid, prrValid;
};
struct ArcHistory {
    OptionalEndpoint lastRaw, lastTrusted, tentative;
    int arcId;
    double accumulatedRepairM;
    AmbiguitySnapshot backup;        // 含索引、状态基准和所需互协方差
};
struct TdcpSolution {
    int rank, dof, clockGroups;
    double dt, condition, globalStatistic;
    Vec3 displacementM, meanVelocityMps;
    Mat3 covDisplacement, covMeanVelocity;
    ClockVector deltaClockM;
    SignalDiagnostics rows;          // 含每行的两个 endpoint ID
    bool solvable, monitorable, accepted;
};
enum class ArcAction { Keep, Hold, StartNew, Reset, Repair };
enum class PhaseUse { Excluded, RawPPP, DeltaOnly };
```

还应为每个候选边单独保存 `dt`、端点 ID、星历版本、改正前后差值、观测行号、是否共享参考和故障原因。主解使用共同区间，不能将 1 s 和 3 s 的位移直接丢在同一个三维位移未知量中。跨缺测长边另建时间组，或利用逐区间 INS 预测分别计算残差。

### 12.3 单历元调度

```text
process_epoch(epoch, arrived_imu, corrections_available_now):
    raw = normalize_and_preserve_input(epoch)
    pred = propagate_to_measurement_time(arrived_imu)
    prior = immutable_snapshot(pred, arc_history, product_history)
    events = read_tracking_flags_without_reset(raw, prior)
    rows = build_same_signal_edges(raw, prior, corrections_available_now)
    groups = group_by_actual_interval_and_clock_model(rows)

    for group in groups:
        precheck_product_consistency(group)
        diagnose_common_events_before_individual_slips(group)
        td = solve_whitened_wls_or_robust_subsets(group)
        run_global_test_and_leave_one_out_if_observable(td)
        compare_with_doppler_and_preupdate_ins(group, td, prior)
        record_unmonitorable_cases_explicitly()

    if mode == SHADOW:
        result = baseline_epoch_update(prior, raw)  # 原程序独立执行一次
    else:
        plans = build_keep_hold_reset_candidates(prior, raw, events)
        score_on_private_copies_of_the_same_prior(plans)
        selected = choose_or_hold(plans)
        ownership = assign_phase_source_once(selected, mode)
        check_no_duplicate_endpoint_or_unmodelled_reuse(ownership)
        result = apply_selected_plan_once(prior, selected, ownership)

    log_raw_edges_decisions_and_filter_diagnostics(result)
    commit_once_or_rollback(result)
    return current_navigation_solution(result)
```

候选解必须在深拷贝或事务化快照上运行，避免用候选 A 更新过的 P 再评估候选 B。若主滤波器采用迭代 EKF，重线性化也不能将同一量测的后验作为下一轮独立先验反复吸收。异常返回、秩不足或数值失败时执行明确的退化路径，并保留失败记录。

### 12.4 每行 TDCP 如何实际构造

```text
build_edge(previous, current, r_ref):
    require same receiver, satellite, signal and compatible phase reference
    dt = (current.timeNs - previous.timeNs) * 1e-9
    require dt > 0 and documented time interval policy
    check current reset/slip/half-cycle and time/product segment changes
    s0, C0 = evaluate_model_at_endpoint(previous, consistent_product)
    s1, C1 = evaluate_model_at_endpoint(current,  consistent_product)
    rho0 = norm(s0 - r_ref)
    rho1 = norm(s1 - r_ref)
    e1 = (s1 - r_ref) / rho1
    dl = (current.phaseM - C1) - (previous.phaseM - C0)
    y = dl - (rho1 - rho0)
    design = [-e1.x, -e1.y, -e1.z, clock_group_columns]
    return y, design, endpoint_variance_and_correlation_metadata
```

上述 `phaseM` 指已按同一策略应用历史修复量的工作副本，绝不修改 `rawPhaseM`。若光行时和天线改正也依赖坐标，每次重新线性化须保持几何模块内部一致。原 PPP 相位的弧号与 TDCP 可用性分别记录。

### 12.5 退化策略与配置

| 条件 | 主路径 | 禁止行为 |
|---|---|---|
| 所有相位均不可用 | 保持 CEPPP、Doppler 或惯导现有退化策略 | 用零位移伪装有效 TDCP |
| 满秩但无冗余 | 可记录形式速度并标记不可自主监测，外部证据充分才采用 | 从零后验残差推定无故障 |
| 未知钟分组且卫星少 | 使用验证过的更简单模型或停用该组 | 只为增卫星而强行合并所有钟 |
| 多星同跳 | 锁定公共时间、钟和产品边界，复算后再分类 | 批量重置全部模糊度 |
| 单星可疑且不能确定 | Hold，单独复核码，保留有限期旧历史 | 把疑似相位置零或直接整数修复 |
| IMU 时间映射失效 | 关闭 INS 辅助判决，回退 GNSS-only | 用错误时标的强先验排除正常相位 |
| 迟到观测超过缓存 | 记录丢弃或进入已验证的延迟更新分支 | 直接作为当前时刻观测更新 |

建议将运行配置拆成以下开关：`monitor_only`、`allow_arc_decision`、`use_ins_prediction`、`clock_group_model`、`phase_update_policy`、`repair_enabled`、`time_offset_mode`、`product_boundary_policy`。初始值采用只监测、原始 PPP 相位、禁止自动修复、固定时间映射。异常门限应由采样间隔、误警预算和标定数据确定。

### 12.6 代码阅读与迁移

| 公开代码 | 具体看什么 | 迁移注意事项 |
|---|---|---|
| [RTKLIB src/ppp.c](https://github.com/tomojitakasu/RTKLIB/blob/master/src/ppp.c) | 搜索 `detslp_ll`、`detslp_gf`、`udbias_ppp`、`udstate_ppp`，顺着模糊度更新和残差构造看调用顺序 | 可借鉴把事件采集与重置分开的插入点，不能假设已有完整 TDCP 模块 |
| [KF-GINS gi_engine.cpp](https://github.com/i2Nav-WHU/KF-GINS/blob/main/src/kf-gins/gi_engine.cpp) | INS 机械编排、量测时刻插值、GNSS 更新和反馈 | 作为位置松组合实现参考，逐星相位、钟、历史交叉块需另建 |
| [Suzuki GSDC 2023](https://github.com/taroz/gsdc2023/blob/main/fgo_gnss_imu.m) | 搜索 `TDCPFactor_XXDD` 和 `TDCPFactor_XXCC`，检查相邻相位残差、钟漂和钟差的处理 | 图优化示例，具体机型偏移和未来数据使用不能原样迁到实时程序 |
| [GNSS Odometry](https://github.com/mgoar/gnss-odometry) | 相对运动约束与图优化的数据结构 | 适合作独立结果对照，不能替代绝对 PPP 验证 |

这些链接是阅读入口，移植时固定仓库提交号并核对许可证。本文没有访问实际 SYSUNAV PPP 源码，未假设该程序采用 RTKLIB 的具体状态顺序或单位。

<a name="s13"></a>

## 13. 可复现算例与自动测试

### 13.1 手算一行

假设一颗卫星的 ENU 单位向量为 $`[0.6,0,0.8]^T`$，车辆 1 s 内向东 10 m，垂向不变，钟增量 2 m。扣除卫星运动和已建模项后，期望 $`y=-0.6\times10+2=-4`$ m。若出现 +1 周 L1 跳变，得到 $`-3.809706`$ m。若同时出现 1 m 公共钟变化，各星都会额外增加 1 m，此时独立钟参数会吸收它。这一行只检验符号，无法独立反解东向运动。

### 13.2 八颗卫星、一个钟和一次未标记周跳

脚本从第 2.2 节已经改正的 $`\mathbf y`$ 开始，使用固定 ENU 坐标和 1 s 区间。方位角从北顺时针，真位移为东 12 m、北 2 m、上 0.1 m，钟变化为 1.8 m。输入噪声是人为指定的毫米级数组，单端随机模型为 5 mm。脚本只依赖 NumPy 与 SciPy。复制本节代码保存后运行即可。

```python
import numpy as np
from scipy.stats import chi2
az, el = np.deg2rad([[12, 65, 120, 174, 225, 274, 311, 346],
                     [22, 56, 32, 70, 18, 48, 28, 78]])
E = np.column_stack((np.sin(az)*np.cos(el), np.cos(az)*np.cos(el),
                     np.sin(el)))
A = np.column_stack((-E, np.ones(len(E))))
truth = np.array([12.0, 2.0, 0.1, 1.8])  # m, E N U clock
noise = 1e-3*np.array([3., -8., 5., 7., 1., -5., 4., -3.])
lam = 299792458 / 1575.42e6
sigma = np.sqrt(2)*0.005
def fit(H, y):
    x = np.linalg.lstsq(H, y, rcond=None)[0]
    Q = sigma**2*np.linalg.solve(H.T@H, np.eye(H.shape[1]))
    r = y-H@x
    return x, Q, r, r@r/sigma**2
for slip in (0, 1):
    y = A@truth + noise
    y[2] += slip*lam
    x, Q, r, T = fit(A, y)
    z = []
    for i in range(len(y)):
        keep = np.arange(len(y)) != i
        u, V, _, _ = fit(A[keep], y[keep])
        z.append((y[i]-A[i]@u)/np.sqrt(sigma**2+A[i]@V@A[i]))
    j = np.argmax(np.abs(z))
    print(slip, x.round(5), round(T, 3), j+1, round(z[j], 3))
    if T > chi2.ppf(0.999, len(y)-4):
        keep = np.arange(len(y)) != j
        x2, _, _, t2 = fit(A[keep], y[keep])
        print('refit', x2.round(5), round(t2, 3))
```

实际运行输出（不同 NumPy 版本空格可能不同）：

```text
0 [11.9987   2.00185  0.10792  1.80584] 3.253 4 1.421
1 [11.91585  2.05352  0.20161  1.89974] 256.454 3 15.917
refit [12.00083  2.00052  0.10552  1.80343] 3.095
```

| 情形 | 东 / 北 / 上位移误差，m | 全局统计量 | 应如何读 |
|---|---|---:|---|
| 无注入 | −0.00130 / +0.00185 / +0.00792 | 3.253 | 小于四自由度 0.999 分位数 18.467。虽能找到绝对值最大的第 4 行，不能据此剔除它 |
| 第 3 行加一周 | −0.08415 / +0.05352 / +0.10161 | 256.454 | 全局异常，第 3 行留一标准化残差 15.917 |
| 排除第 3 行重算 | +0.00083 / +0.00052 / +0.00552 | 3.095 | 小于三自由度 0.999 分位数 16.266 |

这里排除的是第 3 条**边**，没有修复 PPP 模糊度。脚本只演示单故障、等权、满秩情形。真实数据还需进行子集秩检测、排除后再检验、多故障或不可隔离处理、候选选择后的阈值标定。示例中的 0.001 为一次检验的名义误警率，不能直接当作每小时误警率。若每秒做一次且零假设均成立，期望每小时约 3.6 次全局报警。

### 13.3 差分与浮点消元等价性测试

```python
import numpy as np
rng = np.random.default_rng(42)
n = 8
M = rng.normal(size=(n,n))
R = M@M.T + 0.5*np.eye(n)
D = np.diff(np.eye(n), axis=0)
W = np.linalg.solve(R,np.eye(n))
one = np.ones((n,1))
diff = D.T@np.linalg.solve(D@R@D.T,D)
elim = W-W@one@np.linalg.solve(one.T@W@one,one.T@W)
assert np.allclose(diff,elim,rtol=1e-10,atol=1e-10)
assert np.linalg.matrix_rank(np.vstack((np.eye(n),D))) == n
print("max_abs_error",np.max(np.abs(diff-elim)))
```

本次双精度运行的最大绝对矩阵差为 $`1.11\times10^{-15}`$。该测试覆盖一般正定有色观测协方差。可把 `D@R@D.T` 换成只保留对角的矩阵，观察等价性为何失效。也可以给 $`B`$ 加一个强先验，检查纯差分为何会丢掉这部分信息。

### 13.4 从原始相位到单星改正量的符号回归

前两个数值测试分别从改正后的线性方程和矩阵恒等式开始。实际接入时还要单独检验相位适配器。下面的两个端点都以米为单位，使用便于手算的合成数据。

| 输入 | 前历元 | 后历元 | 后减前 |
|---|---:|---:|---:|
| 参考点到卫星几何距离 | 20 200 000 | 20 200 400 | +400 |
| 真实接收机到卫星几何距离 | 20 200 000 | 20 200 394 | +394 |
| 接收机相位钟 | 100 | 102 | +2 |
| 卫星钟 | 10 | 11 | +1 |
| 其他已建模项合计 | 2.00 | 2.02 | +0.02 |
| 常量相位偏差和模糊度合计 | 50 | 50 | 0 |
| 合成原始相位距离 | 20 200 142.00 | 20 200 537.02 | +395.02 |

从原相位差加回 1 m 卫星钟变化，再扣除 0.02 m 其他项，得 396 m。扣掉静止参考点的 400 m 卫星运动，得到 −4 m，与第 13.1 节完全一致。若结果为 −6 m，可能是把卫星钟改正号写反，或误扣了接收机钟；若结果约为 −404 m，首先检查是否重复扣除了卫星运动。该测试不能替代真实发射时刻和 Sagnac 几何验证。

### 13.5 建议直接加入持续集成的测试

| 输入或扰动 | 应满足的判据 |
|---|---|
| 静止接收机，卫星运动、钟变化均已模拟 | 改正后 3D 位移接近零，钟变化可恢复 |
| 任意同弧常量相位偏差 | TDCP 与位移解不变 |
| 所有相位同时增加 3 m | 同组钟增量改变 3 m，位移不变 |
| 单星持续 +1 周，LLI 人为关闭 | 只有跨阶跃的相邻边异常，旧 PPP 模糊度不应无条件延续 |
| 单历元脉冲 | 两条相邻反号异常，跨过脉冲的正常边通过 |
| GF 近盲组合 (4,3)，MW 盲组合 (1,1) | 独立逐频几何检验和传统检测器的差异可解释 |
| 一星双频共同异常、多星同跳 | 留信号、留整星和组钟测试得到可审计的不同结果 |
| 4 颗单钟、5 颗单钟、单系统只有一星 | 明确区分可解、可检和可隔离 |
| 1 Hz 变 5 Hz，间隔抖动、重复时间戳 | 按真实间隔换算协方差，拒绝非正间隔 |
| 恒加速、恒速转弯及静止 | 区间残差无半历元假偏差，时偏弱可观测时不强更新 |
| 参考时偏 0、±50、±200 ms | 用独立时间轴注入验证正负号和收敛，不把接收延迟当时偏 |
| 星历切换、源切换、钟重启 | 被标记为模型或公共事件，不能批量误修复 |
| 保存旧状态后再传播 | 对比蒙特卡洛位移协方差与两端交叉块计算值 |
| 不启用主解决策 | 与原程序逐历元一致，允许事先规定的浮点误差 |
| 延迟观测按时间戳回放 | 同一量测 ID 至多提交一次，无未来时间戳泄漏 |
| 相关性验证 | 原相位批处理、正确白化 TDCP、克隆滤波在等价假设下对齐 |

<a name="s14"></a>

## 14. 实验设计：怎样知道 TDCP 真正解决了什么

### 14.1 先建三层真值

1. **运动真值**。将 SPAN 的位置和姿态按时间转换到手机天线位置，在同一固定局部坐标系做两端差。参考速度为 $`[\mathbf r_A^\mathrm{ref}(t_1)-\mathbf r_A^\mathrm{ref}(t_0)]/h`$。若评估端点速度算法，才使用同一时刻的 SPAN 天线瞬时速度。报告参考系统质量、杆臂误差和时间不确定性。车体安装不稳定的片段单独标记。
2. **周跳真值**。先从多证据确认的连续弧注入已知故障，保持 LLI 关闭或单独设置 LLI。真实手机异常另做多人复核、独立设备和多频交叉验证。参考接收机不会与手机发生相同周跳，SPAN 的正确位置也不能直接标注手机整周数。无法判定的样本单列为 unknown。
3. **时间真值**。用共时硬件或已验证时间基准做绝对评估。若仅向未知原始偏差上增加人工延迟，只能证明增量恢复能力。以整条路线最小位置误差求出的最优偏移不能作为硬件真值。

建议先用 Mi 8 和 S21+ 对齐已有车载基线，再加另一类 Android 机型，以 mosaic-X5 等接收机作观测质量对照，SPAN 作参考。按整条路线、日期、设备留出测试，避免同一路上相邻历元同时进入调参和盲测。公开 GSDC 数据适合跨机型复核，先确认可用字段、基站依赖、真值频率和时间质量。

### 14.2 基线和消融

| 编号 | 方案 | 检验问题 |
|---|---|---|
| M0 | 固定版本的现有 PPP，记录 CEPPP 和 iterative 的实际开关 | 原结果能否复现 |
| M1 | M0 + 仅记录的 TDCP | 观察器是否意外改变主解 |
| M2 | M0 + 全弧 TDCP 预警，禁用修复 | 捕获多少原先漏检，新增多少误警 |
| M3 | M2 + 历史复核和 Hold | 是否减少误重置和暂态污染 |
| M4 | M3 + CEPPP 码风险决策，配套关闭 TDCP 特征的对照 | 码增益能否和相位复核增益分开 |
| M5 | 现有原始相位 PPP/IMU 基线，固定时间映射 | 单独量化 IMU 的贡献 |
| M6 | M5 + 与 M3 相同的 GNSS 审核 | 区分 IMU 与相位监测价值 |
| M7 | M6 + INS 辅助留一检查和时间对齐 | 弱几何下是否改善检测 |
| M8 | M7 + 严格分流或完整相关性的 TDCP 约束 | 控制相同数据来源后，直接融合还有多少贡献 |
| M9 | M7 或 M8 + 在线时偏估计，分别打开可观测性门控 | 校准的独立收益和失败模式 |

同时运行纯 Doppler、纯 TDCP、Doppler+TDCP 双钟三组速度基线。单独做“固定权重、独立钟、稳健子集、自适应定权”的因子实验。需要判断相关性影响时，可将错误独立叠加作为仅供诊断的负对照，明确禁止作为默认配置。

### 14.3 注入故障的正确方式

在原始相位层对同一弧从 $`k`$ 起持续加上 $`n\lambda`$，直至真实断弧。只改一个样本构成脉冲。分层测试 ±1、±2、±5、大周跳、半周状态、斜坡、同时多星跳、同星双频特殊组合、1–数秒缺测、相位恢复及多星公共钟跳。分别测试无标志、正确标志、虚警标志。模拟产品故障时改变模型侧记录，不能只向观测加跳变然后声称测试了 IOD 处理。

### 14.4 比 RMS 更有解释力的输出

| 层面 | 主要指标 | 需要同时报告的条件 |
|---|---|---|
| 逐星观测 | 差分 O−C、LOO、MDB、分组钟偏、标准化残差分布 | 系统、信号、仰角、C/N₀、弧长、场景、采样间隔 |
| 周跳事件 | Recall、Precision、漏检率、每千条干净边误警数、检测延迟 | 以信号边或事件计数，单次故障只匹配一次，分人工与自然 |
| 隔离及修复 | 正确定位卫星率、正确周数率、错误修复率、拒绝修复率 | 成功数分别除以全部故障与实际尝试数，禁止只看接受子集 |
| 模糊度 | 误重置数、错误继承数、有效连续弧长、重置后的误差积分 | 长短弧分开，列出固定子集、错误固定和回退 |
| 速度 | 东北天分量偏差、水平 RMSE、P95/P99、最大值、可用率 | 同时间支持、同天线，单列高动态和低速段 |
| PPP | 初始及重收敛时间、水平/垂直误差、超阈值持续时间 | 规定门限与持续时间，未收敛路线保留为删失样本 |
| 滤波一致性 | NIS、可获得真值子空间的 NEES、创新自相关、置信椭圆覆盖率 | 记录筛选前后两套统计；协方差与参考坐标相同 |
| 实时性 | 单历元 P50/P95/P99、峰值内存、最大缓存深度、迟到率 | 包含重放、子集搜索与质量控制的全部耗时 |

水平 RMSE 取 $`\sqrt{\sum(e_E^2+e_N^2)/N}`$，P95 取水平误差模的分位数。先给出共同有效历元结果，再给各方案全部输出与可用率，列明分母。置信区间建议按路线或足够长的时间块做配对 bootstrap，避免把强时间相关的逐历元结果当独立样本。NIS 为 $`\boldsymbol\nu^T\mathbf S^{-1}\boldsymbol\nu`$，NEES 需按可观测、具有可信参考的状态子集计算。单个残差通过卡方阈值不等同于系统已满足完整性要求。

### 14.5 最有价值的图和失败案例

1. 同一时间轴叠加 TDCP 平均速度、SPAN 区间速度、SPAN 末端速度和 IMU 区间速度，放大制动和转弯，识别半历元错位。
2. 画逐星残差热图，标出 LLI/ADR、钟重启、SSR/IOD 切换和保留/隔离/重置动作。纵向整列异常通常提示公共原因。
3. 按 MDB/波长、几何冗余和设备分箱展示一周跳检出率，解释“看得见却检不出”的条件。
4. 画事件前后固定窗口的定位误差、模糊度方差及水平协方差覆盖，比较误重置与漏检的代价。
5. 给出误差—可用率曲线，并列一条改善、一条无显著改善、一条退化路线。展示因码偏差近似常量而差分无异常、或因重置后错误继承造成的失败。
6. 画时偏真值或注入量、估计量、置信区间和激励强度。若长直路上仍快速收敛到高置信度，检查先验与重复信息。

<a name="s15"></a>

## 15. 文献调查与证据比较

### 15.1 检索范围和使用方法

检索日期为 2026 年 12 月 18 日。以 Undermind 的主题检索和[深度检索记录](https://app.undermind.ai/projects/e17ff865-560d-4acf-b8a5-df317df01c66?path=/TDCP%20in%20real-time%20PPP%20and%20PPP%20INS)为起点，补充 DOI、出版社摘要、公开论文和官方代码。深度检索返回 94 条候选，另做了针对手机异常钟、PPP 原相位与历元差混用、位置初值、时间校准、INS 辅助周跳修复的定向检索。文末按主题列出 54 篇，不是对 94 篇逐篇阅读全文，也不是系统综述或按统一条件重跑的算法排名。

主要检索词包括 time-differenced carrier phase、epoch-differenced carrier phase、carrier phase derived velocity、time-relative positioning、GNSS odometry、cycle slip detection and repair、parity、PPP/INS、measurement noise correlation、Android clock variations、asynchronous IMU 和 time-offset estimation。纳入直接研究及可迁移的方法，明确区分 SPP、DGNSS、RTK、PPP、PPP/INS 和离线图优化。只研究硬件同步或单纯依靠位置结果的工作不作为直接 TDCP 证据。

文中短键对应第 17 节带 DOI 的题目，键中年份可能是上线年或预印本年。**全文核对**表示通过可读 PDF 核对了相关方法、实验或表格，不表示复现实验。**摘要**表示方法细节仅限作者公开摘要或出版页。未获取完整方法时，不能从摘要没写交叉协方差推断作者没有处理。

### 15.2 最优先阅读的论文

| 顺序 | 论文简称与入口 | 阅读时必须回答的问题 |
|---:|---|---|
| 1 | [Freda 等，GPS Solutions](https://doi.org/10.1007/s10291-014-0425-1) · Fre14 | 两端是否用同一星历？原始距离差中卫星运动如何消去？ |
| 2 | [Angrisano 等，Sensors](https://doi.org/10.3390/s22218514) · Ang22 | 从相位到位移、钟变化和 RAIM 的链条是什么？表 2 的单位和场景是什么？ |
| 3 | [Li 等，GPS Solutions](https://doi.org/10.1007/s10291-023-01440-6) · Li23y | 手机 Doppler 与 TDCP 为什么可能需要两个钟漂？ |
| 4 | [Hu 等，Journal of Geodesy](https://doi.org/10.1007/s00190-025-02002-z) · Hu25g | 缺相位后重新出现，哪些指标已经用来判断是否继承模糊度？ |
| 5 | [Namgung 等，ION Pacific PNT](https://doi.org/10.33012/2026.20588) · Nam26 | 手机渐变异常和多历元隔离如何做？ |
| 6 | [Zangenehnejad 等，ION GNSS+](https://doi.org/10.33012/2022.18378) · Zan22 | 原相位仍在时，三维 TDCP 速度怎样作为约束进入手机 PPP？ |
| 7 | [R. Wang 等，IEEE TIM](https://doi.org/10.1109/TIM.2026.3654701) · Wan26t | 如何区分运动模型失配与量测异常？ |
| 8 | [X.-L. Wang 等，IEEE IoTJ](https://doi.org/10.1109/JIOT.2026.3730911) · Wan26u | 哪些功能已经集成进同一套车载 PPP？ |
| 9 | [Guillard 等，ION GNSS+](https://doi.org/10.33012/2022.18331) · Gui22 | TDCP 替代载波相位时，精度和计算量分别以谁为基准？ |
| 10 | [Du 与 Gao，Sensors](https://doi.org/10.3390/s121114344) · Du12 | 如何利用惯导几何和宽巷组合识别周跳？ |
| 11 | [Kim 等，Sensors](https://doi.org/10.3390/s19143084) · Kim19c | 如何处理历史状态、过程和量测噪声相关？ |
| 12 | [Bai、Wen 与 Hsu，IEEE TAES](https://doi.org/10.1109/TAES.2022.3149730) · Bai21b | 窗口消模糊度和相邻差分之间的代数关系是什么？ |

测速开发先读 1–3；修改 iterative PPP 先读 4–8；准备进入紧组合时优先读 9–12，另加 [Yan19e](https://doi.org/10.3390/s19030502)、[Kim20b](https://doi.org/10.3390/s20113254) 和 [Tao26](https://doi.org/10.1088/1361-6501/ae6c41)。若以时间同步为论文主题，应再读 [Sko11](https://doi.org/10.1109/TITS.2011.2126569)、[Mot26](https://doi.org/10.33012/navi.776)、[Liu26x](https://doi.org/10.1109/TIM.2026.3746783)。

### 15.3 测速的研究进展和精度边界

**从可计算到可实时。** [Din11](https://doi.org/10.1017/S0373463310000482) 讨论部分算法需要未来位置的问题。[Fre14](https://doi.org/10.1007/s10291-014-0425-1)（2014 年在线、2015 年卷期）指出星历切换会制造不连续。[Zha20m](https://doi.org/10.1049/iet-rsn.2020.0035) 从因果多项式拟合研究瞬时速度，[Qia26d](https://doi.org/10.1088/1361-6501/ae6ba9) 进一步融合 Doppler 和 TDCP，分别在解域与观测域进行有限记忆估计。后两类工作适合研究动态端点速度。用相邻差分除时间只能直接给出区间平均值。

**手机的毫米每秒结果来自哪些条件？** 下面数字来自论文表格，均为静态开阔测试，不可外推为城市车载精度。

| 文献与条件 | Doppler 水平 / 垂直 RMS | TDCP 水平 / 垂直 RMS | 补充信息 |
|---|---:|---:|---|
| [Ang22](https://doi.org/10.3390/s22218514)，Mi 8，约 22 min、GPS L1，RAIM 后，表 2 | 此处不作比较 | 7.1 / 16.1 mm/s | 水平最大 5.89 cm/s，垂直最大 18.60 cm/s，文中可靠性 89.5% |
| [Ang23b](https://doi.org/10.3390/a17010002)，Mi 8，约 1 h、GPS，表 4–5 | 13 / 45 mm/s | 7 / 17 mm/s | TDCP 最大水平与垂直误差为 0.100 和 0.356 m/s |
| [Ang23b](https://doi.org/10.3390/a17010002)，NovAtel，同一实验的 GPS | 20 / 36 mm/s | 2 / 4 mm/s | 设备、天线和观测噪声不同，不应用来替换手机权重 |

[Ang22](https://doi.org/10.3390/s22218514) 的公式 10–12、19–22 可作为从距离到测速的参考。其 RAIM 处理一般异常，不等价于给出精确周数。该研究的摘要对最大误差的概括容易引起误读，应以表 2 的水平、垂直分列为准。

**手机钟是关键差异。** [Li23y](https://doi.org/10.1007/s10291-023-01440-6) 的静态和振动台实验表明，某些手机把两种观测的钟漂强制设为同一参数会产生大误差。作者测试了星间差和双钟漂估计。代表性 Huawei P40 的两种方案静态水平速度 RMS 为 0.27 和 0.26 cm/s，六次振动测试的平均速度误差 RMS 为 0.52 和 0.40 cm/s。结果受设备、采集方式与环境限制。

**复杂城市环境。** [Zhu21d](https://doi.org/10.1007/s10291-021-01186-z) 使用多星座 RANSAC-TDCP 处理多个异常。[Zha26ab](https://doi.org/10.1109/TIM.2026.3704215) 针对 Mi 8、Huawei Mate 40 的城市数据，用自适应钟变化约束改善最小子集稳定性。其摘要报告 RANSAC 相对传统 TDCP 的速度精度改善超过 50%，加钟约束后进一步改善超过 15%，最大速度误差仍为约 0.5–1.5 m/s。该结果与静态毫米级 RMS 的指标和环境都不同。速度产品应携带不确定度、冗余和不可用标志。

**初值影响。** [Che25o](https://doi.org/10.3390/s25113480) 做的是基于真实星座几何的仿真。10 m 首次定位误差、1 s 间隔下，表 2 和 4 的特定情形给出约 1.2 mm 的最大单星模型失配和 1.3 mm 的最大位移估计误差。不能将位移误差很小误读为 10 m 初值误差已经消失。

### 15.4 手机周跳检测与模糊度修复

| 文献 | 主要证据 | 对实车 PPP 的限制或启示 |
|---|---|---|
| [Kir09](https://doi.org/10.1109/SIPS.2009.5336264)、[Fuj13](https://doi.org/10.5687/ISCIE.26.8) | 单频历元差与 RAIM、残差统计检验。[Fuj13](https://doi.org/10.5687/ISCIE.26.8) 在静态和航空数据注入 +1 周，20 s 采样测试分别修复 36/36，30 s 静态降到 22/24 | 机载和测地级数据，人工故障；不保证手机多星故障表现 |
| [Xu20b](https://doi.org/10.3390/s20205756) | Mi 8 的 GPS L1/L5 与 Galileo E1/E5a，历元差宽巷、归一化残差和整数搜索。表 1–2 含 (4,3)、(12,9) 等组合 | 实际为静态观测按动态处理并注入故障，适合构造单元测试 |
| [Hu24e](https://doi.org/10.33012/2024.19883) | 对手机 MW、GF、CMP、Doppler 做对比，指出 Mi 8 和 Samsung S20 的 TDCP/Doppler 时钟差异，采用分组中位数处理偏移 | 传统 Doppler 积分门限必须在机型上复核 |
| [Li24n](https://doi.org/10.1088/1361-6501/ad26c7)、[Tao26](https://doi.org/10.1088/1361-6501/ae6c41) | 前者将改进 GF 与 TDCP 结合，后者联合 TDCP/Doppler、钟变化、电离层变化率和惯导位移约束 | [Tao26](https://doi.org/10.1088/1361-6501/ae6c41) 的摘要报告城市 F9P 数据检测与修复成功率超过 75%，并非手机保证值 |
| [Nam25](https://doi.org/10.33012/2025.20477) | 单频 TDCP-parity 子空间恢复多星周跳，10 万历元蒙特卡洛中一至两星恢复率 100%，三至四星超过 99.7%，另有静态手机实验 | 高百分比来自模拟，不能写成手机动态实测恢复率 |
| [Nam26](https://doi.org/10.33012/2026.20588) | Samsung S22+ 动态数据，单频多历元残差、子集隔离、参考历元自适应，处理阶跃、斜坡和波动 | 该研究直接覆盖手机实时检测与隔离，需区分隔离和整数修复 |
| [Aga25](https://doi.org/10.33012/2025.20340) | IGS 注入与四组手机静态数据，比较多种修复策略并评估非差非组合 PPP | 垂向和收敛可能获益，真实动态错误修复仍需验证 |
| [Hu25g](https://doi.org/10.1007/s00190-025-02002-z) | 针对手机 PPP 相位缺口，利用 GF、CMP、Doppler–TDCP 和验前相位残差等决定是否重置，10 组车载数据 | 与历史模糊度管理直接重合。摘要报告一部 S21+ 的 1.5 m 内比例从 65.1% 到 99.1%，这是单设备个例 |

特别需要区分 [Hu25g](https://doi.org/10.1007/s00190-025-02002-z) 和 [Yi25](https://doi.org/10.1109/JIOT.2025.3545816)。前者研究缺测衔接并使用多类检测指标，后者以迭代及移动窗口减少误警造成的连续性损失。下一步有价值的对照是“没有报警但历史状态已经被污染”的情况，并比较错误保留与错误重置的定位代价。

### 15.5 TDCP 与 PPP 的直接结合

| 论文 | 融合位置和数据 | 文献能支持的结论 | 尚需复核的细节 |
|---|---|---|---|
| [Yu18](https://doi.org/10.1007/s00190-018-1201-8)，2018 在线、2019 卷期 | 多 GNSS 动态 PPP 混用差分与非差相位，跑步与车载测试 | 可减少常量参数；在准确初值下报告最高 71% 定位改善 | 初值精度和保留哪些非差相位决定公平比较条件 |
| [Zan22](https://doi.org/10.33012/2022.18378) | GSDC 2021/2022 训练数据，手机 PPP/RTK 中对 TDCP 速度加权约束，仍用码和相位 | 水平 RMS、初始段等有改善；提供直接可比基线 | 速度与原相位的交叉协方差、区间时间戳和具体权阵需全文确认 |
| [Gui22](https://doi.org/10.33012/2022.18331) | 低成本三频实时紧组合 EKF，比较码+Doppler、另加原相位或 TDCP | 摘要报告 TDCP 相对码+Doppler 在深城市和开阔环境改善 52% 和 5%；MATLAB 计算时间相对原相位方案降低 66% | 两个基线不同，不能写成“比完整 PPP/IMU 精度提升 52%”；手机硬件未确认 |
| [Wan26t](https://doi.org/10.1109/TIM.2026.3654701) | 手机高速及城市动态 PPP，以稳健 TDCP 识别模型扰动，调预测状态协方差，投影缓解钟重置再做创新 t 检验调整量测权 | 作者报告水平 RMSE **最高**下降 27%，P95 **最高**改善 21% | 完整组合效果不能全归于速度或单个 TDCP 模块 |
| [Wan26u](https://doi.org/10.1109/JIOT.2026.3730911) | 城市车载 PPP，稳健 TDCP 测速、后验残差分类、周跳重置、多路径时放大模糊度过程噪声、速度与协方差传播 | 两组数据水平误差小于 0.1 m 的历元比例为 94.6% 和 55.8%，大部分情况下速度 RMS 低于 2 cm/s | 未由摘要确认该设备为手机。两个数据集差异本身值得分析，需全文核对真值、权阵与判决细节 |
| [Wan26w](https://doi.org/10.1016/j.asr.2026.10.063) | 在非差 PPP 的因子图中加入 TDCP 相对约束，2026 年在线 | 已有直接的 PPP-FGO 联合研究 | 未据公开节选判定其相关性处理，也不能将其当作严格因果 EKF 成果 |

与这些工作并行，[Gao25c](https://doi.org/10.1007/s10291-025-01872-2) 研究通过时间差分估计一阶高斯马尔可夫码噪声并应用于 PPP。[Li20r](https://doi.org/10.1109/ACCESS.2020.2990132) 在 SPP 中将 TDCP 构建的运动模型与 Hatch 码平滑并用，并说明忽略了平滑码与 TDCP 之间的相关性。两者都可用于思考 CEPPP 的码权重，但不能据此宣称已经验证手机 PPP/IMU 的同源相位融合。

### 15.6 INS 辅助检测和 TDCP/INS 融合

**直接面向 PPP/INS 的检测修复。** [Du12](https://doi.org/10.3390/s121114344) 通过星间和历元间差分，将宽巷及超宽巷载波变化与 INS 计算的几何变化比较，论文公式 4–12 以及表 12 值得精读。作者报告车载实验修复后水平与垂向精度分别改善 21.4% 和 31%。[Li16b](https://doi.org/10.1017/S0373463316000023) 进一步分析惯导位置精度对宽巷判决量的影响。[Yan19e](https://doi.org/10.3390/s19030502) 以惯导和精密星历计算几何，利用 WL/IF 联合判断原始频率上的跳变。其战术级 IMU 试验采用模拟中断与周跳，表 2 所示较长中断修复能力不能外推到手机。

**历史状态和噪声相关处理。** [Kim19c](https://doi.org/10.3390/s19143084) 用 1 Hz 单频 GPS 与 100 Hz IMU 做松组合相对位置更新，公式 19–23、29–32 给出了延迟状态与相关噪声处理。表 6 中，IMU 噪声放大 5 倍这一组的水平 3σ 指标由 1.486 m 变为 0.642 m，文中另列的 accuracy 指标为 0.486 到 0.439 m。不能把前者的改善比例写成定位 RMSE 改善。[Kim20b](https://doi.org/10.3390/s20113254) 在低成本车载紧组合中结合星间差和 INS 辅助检测，首位置精确已知时，15 min 与另一条 1 h 试验的水平 RMS 分别约 0.17 m 和 1.22 m。初值和试验时长会影响绝对定位表现。

**检测、降权与修复的差异。** [Kim15](https://doi.org/10.3390/s151025336) 通过选择星间差配对减小惯导预测误差的投影，车载滑移为注入事件。[Che21g](https://doi.org/10.1088/1361-6501/abd96c) 利用单次阶跃只污染一条相邻 TDCP 的性质，通过鲁棒 EKF 处理小周跳；该思路适用于增量解，完整 PPP 仍需修正弧段。[Che24i](https://doi.org/10.1088/1361-6501/ad6f34) 将伪距抑制和小周跳修复结合。[Bar23](https://doi.org/10.1109/PLANS53410.2023.10139972) 讨论稳健回归和 INS 短时位移辅助异常检测。[Don20](https://doi.org/10.3390/s20020561) 的公式 13–14 提供把历史状态变换到当前历元的思路，阅读时应同时检查第 9.6 节的噪声项。

**不同运动约束。** [Zha17e](https://doi.org/10.1109/TVT.2016.2558206) 同时利用相邻和相对参考历元的 TDCP；[Mao22](https://doi.org/10.1007/s10291-022-01314-3) 把相对位置、速度、航向和俯仰等派生量用于松组合。低速下运动方向不一定等于载体航向，派生量共享同一组相位，不宜作为彼此独立的观测。[Guo25e](https://doi.org/10.5194/ica-proc-7-23-2025) 的郊区数据展示了周期性绝对校正的意义，30 min 未校正 TDCP 的垂向 RMS 为 1.688 m，5 min 校正方案为 0.287 m；其系统是 RTK/INS 辅助，不能作为 PPP 对标。

### 15.7 轨迹优化、PPP 基线与时间同步的边界

- **[Suz23](https://doi.org/10.3390/s23031205)** 的两阶段手机轨迹优化先用 Doppler 解速度与钟漂，再将 TDCP 作为相对位置约束、差分改正码作为绝对约束。表 3 的整体评分从单阶段 1.122 m 改善到两阶段 1.023 m。该流程含轨迹插值，不等于手机实时 PPP/IMU。[Yun24](https://doi.org/10.33012/2024.19922) 研究 Doppler 预测、TDCP 速度更新与异常筛选，是实时 GNSS 速度组合的邻近工作。
- **[Bai21b](https://doi.org/10.1109/TAES.2022.3149730)** 的公式 14–18 在窗口中用左零空间消去共享模糊度，并保留变换后协方差。其手机实验表 5 表明均值改善与标准差改善不必同时出现。[Lyu21](https://doi.org/10.1109/tim.2021.3125990)、[Bai24](https://doi.org/10.1109/TITS.2023.3317275)、[Suz22b](https://doi.org/10.1109/LRA.2022.3182795) 可用于比较长边、短边、周跳估计和鲁棒约束。图优化可以在线运行，是否实时要看未来数据、窗口延迟和计算时限。
- **[Yi22](https://doi.org/10.3390/rs14143286)、[Yi24](https://doi.org/10.1007/s10291-024-01689-5)、[Yi24b](https://doi.org/10.1007/s10291-023-01596-1)、[Yi25](https://doi.org/10.1109/JIOT.2025.3545816)** 分别给出原生手机 PPP/IMU、HAS+广播星历、缺失相位下的增强码处理、迭代 PPP 历史管理等基线。[Yi22](https://doi.org/10.3390/rs14143286) 中有 Mi 8 和 S21+ 的原生 IMU 紧组合及静止更新。复现实验需锁定各版本的星座、产品、阈值和初始化。不能拿不同年份数据之间的误差差值作为 TDCP 消融结果。
- **[Sko11](https://doi.org/10.1109/TITS.2011.2126569)、[Mot26](https://doi.org/10.33012/navi.776)、[Liu26x](https://doi.org/10.1109/TIM.2026.3746783)** 分别代表滤波内时偏状态、整条路线常数偏差后处理和手机因果异步双偏差估计。[Mot26](https://doi.org/10.33012/navi.776) 第 2.3 节搜索 −1 到 +1 s，间隔 20 ms，选择整段位置改正最小的候选。136 组训练数据时间改正前后综合评分约 1.17 和 1.06 m。该工作是 DGNSS/INS。[Liu26x](https://doi.org/10.1109/TIM.2026.3746783) 已在线估计 GNSS–IMU 与加计–陀螺相对时偏。二者均不应直接归类为 TDCP 辅助 PPP 校时论文。

<a name="s16"></a>

## 16. 推荐实施路线与可证伪的研究问题

### 16.1 先后次序与验收

| 阶段 | 本阶段的交付 | 进入下一阶段前应看到什么 |
|---|---|---|
| A. 只读监测 | 同弧配对、星历重算、钟分组、独立 WLS、逐行日志 | 开关前后主解一致，静止段无符号反转和明显公共跳变，失败原因可追溯 |
| B. 周跳与缺测复核 | 逐星留一、自动识别不可监测、短长边、Hold/Keep/Reset | 在独立测试上漏检和误重置分别可量化，未标记一周跳可检出范围明确 |
| C. INS 预测 | 天线端点、跨历元协方差、统一时标 | 加速和转弯的残差无半历元或杆臂系统项，弱几何子集有收益 |
| D. 直接融合 | 独立相位分流、克隆和噪声相关处理 | 与批处理等价测试通过，精度、可用率和一致性共同过关 |
| E. 进阶研究 | 在线时偏、选择性整数修复和 CEPPP 风险决策 | 独立路线、设备和产品下仍有增益，错误修复率和实时开销可接受 |

**三条可独立检验的假设**

1. 对没有 LLI 的相位做全弧检测，同时对已有报警引入历史复核，能否在相同错误继承率下减少误重置？直接对照 [Yi25](https://doi.org/10.1109/JIOT.2025.3545816)、[Hu25g](https://doi.org/10.1007/s00190-025-02002-z) 和 [Nam26](https://doi.org/10.33012/2026.20588)。若只在注入故障中改善，应限制结论。
2. 在保持同一套原始相位和先验时，TDCP 的主要收益是否来自错误观测筛选与运动模型适配？对照 [Wan26t](https://doi.org/10.1109/TIM.2026.3654701)、[Wan26u](https://doi.org/10.1109/JIOT.2026.3730911) 与第 8 节的等价实验。若只在忽略相关性时 RMSE 改善且覆盖率下降，应视为权重问题。
3. TDCP 区间位移能否在手机 PPP/IMU 中减少绝对位置异常对时偏估计的污染？对照固定时偏、GNSS 位置或速度时偏状态、双时偏异步方案。若换成同区间参考后优势消失，原差异可能来自端点时间误配。

对当前已有代码，优先完成 A–C。即使最终 D 的独立提升很小，前面三个阶段依然能交付可审计的相位异常监测、错误重置统计和弱几何判决结果。若只做一个最小改动，应先让 TDCP 对所有可构造的相位边打分，同时让旧算法保留最终决定权，收集双方分歧最大的真实样本。

### 16.2 记录文件与建议图表字段

```text
edge_log:
  route, device, time0, time1, arrival_time, sat, signal, arc_id, dt,
  adr_flags, lli, cn0, elevation, product0, product1, iod0, iod1,
  delta_L, delta_C, delta_rho_sat, group_clock, prr_integral,
  residual_postfit, residual_loo, sigma_loo, mdb_cycles, ins_residual,
  original_alarm, monitorable, selected_action, reason, phase_use
epoch_log:
  common_sats, rows, clock_groups, rank, dof, condition, global_test,
  tdcp_dxyz, tdcp_cov6, ins_dxyz, time_offset, time_offset_sigma,
  accepted_code, accepted_phase, hold_count, reset_count, repair_count,
  nis_before_gate, nis_after_gate, solution_status, latency_ms, runtime_ms
evaluation_only:
  truth_quality, reference_antenna_position, reference_interval_velocity,
  injected_event_id, verified_event_type, horizontal_error, vertical_error
```

在线日志与真值评估分开保存。若已有自动化 PPP benchmark，使用同版本数据、产品、配置哈希和编译版本，产出每条路线与总表的配对差异。失败路线不能被平均值覆盖。

<a name="s17"></a>

## 17. 文献索引与代码资料

按研究用途分组，点击英文题目进入 DOI 页面。每条列第一作者，完整作者以出版页为准。F 表示核对了全文中的相应章节、表格或方程，A 表示以作者摘要、出版社公开预览和元数据为依据。短键沿用检索库，故与最终卷期年份可能相差一年。相邻领域的工作用于对照，并不表示其中全部方法都直接用于 PPP。

### 测速与时钟

- **Din11** · A · W. Ding（2011）. [Precise Velocity Estimation with a Stand-Alone GPS Receiver](https://doi.org/10.1017/S0373463310000482). *Journal of Navigation*.
- **Fre14** · A · P. Freda（2015，2014 在线）. [Time-differenced carrier phases technique for precise GNSS velocity estimation](https://doi.org/10.1007/s10291-014-0425-1). *GPS Solutions*.
- **Ang22** · F · A. Angrisano（2022）. [Time-Differenced Carrier Phase Technique for Precise Velocity Estimation on an Android Smartphone](https://doi.org/10.3390/s22218514). *Sensors*.
- **Ang23b** · F · A. Angrisano（2024，2023 在线）. [Velocity Estimation Using Time-Differenced Carrier Phase and Doppler Shift with Different Grades of Devices: From Smartphones to Professional Receivers](https://doi.org/10.3390/a17010002). *Algorithms*.
- **Li23y** · A · Guang-Cai Li（2023）. [High-precision velocity determination using mass-market Android GNSS measurements in the case of anomalous clock variations](https://doi.org/10.1007/s10291-023-01440-6). *GPS Solutions*.
- **Zhu21d** · A · Zhen Zhu（2022，2021 在线）. [A robust multi-constellation time-differenced carrier phase solution](https://doi.org/10.1007/s10291-021-01186-z). *GPS Solutions*.
- **Zha26ab** · A · Xiao-Hong Zhang（2026）. [Enhancing GNSS Velocity Estimation for Smartphones Using RANSAC-Based TDCP Algorithm With Adaptive Clock Variation Constraint in Complex Urban Environments](https://doi.org/10.1109/TIM.2026.3704215). *IEEE Transactions on Instrumentation and Measurement*.
- **Qia26d** · A · Ni-Jia Qian（2026）. [Stand-alone GNSS instantaneous velocimetry via finite-memory integration of Doppler and time-differenced carrier phase](https://doi.org/10.1088/1361-6501/ae6ba9). *Measurement Science and Technology*.
- **Zha20m** · A · Laihong Zhang（2020）. [GNSS real‐time instantaneous velocimetry based on moving‐window polynomial modelling](https://doi.org/10.1049/iet-rsn.2020.0035). *IET Radar, Sonar & Navigation*.
- **Che25o** · F · Hakim Cherfi（2025）. [Uncertainty Quantification of First Fix in a Time-Differenced Carrier Phase Observation Model](https://doi.org/10.3390/s25113480). *Sensors*.

### 周跳、完好性与缺测

- **Kir09** · A · M. Kirkko-Jaakkola（2009）. [A RAIM approach to GNSS outlier and cycle slip detection using L1 carrier phase time-differences](https://doi.org/10.1109/SIPS.2009.5336264). *2009 IEEE Workshop on Signal Processing Systems*.
- **Fuj13** · F · S. Fujita（2013）. [Cycle Slip Detection and Correction Methods with Time-Differenced Model for Single Frequency GNSS Applications](https://doi.org/10.5687/ISCIE.26.8). *Transactions of ISCIE*.
- **Xu20b** · F · Xiaofei Xu（2020）. [A Modified TurboEdit Cycle-Slip Detection and Correction Method for Dual-Frequency Smartphone GNSS Observation](https://doi.org/10.3390/s20205756). *Sensors*.
- **Hu24e** · A · Jiahuan Hu（2024）. [Why Some Cycle Slip Detection Methods do not Work for Smartphones: Investigation, Explanation and Solutions](https://doi.org/10.33012/2024.19883). *ION GNSS+*.
- **Li24n** · A · Shuaishuai Li（2024）. [An integration scheme of simultaneous cycle slips determination combining improved geometry-free combination and TDCP model for undifferenced GNSS data](https://doi.org/10.1088/1361-6501/ad26c7). *Measurement Science and Technology*.
- **Nam25** · A · Ho Namgung（2025）. [Multiple Satellite Cycle Slip Recovery for Smartphones Based on Parity Method Using Time-Differenced Carrier Phase (TDCP)](https://doi.org/10.33012/2025.20477). *ION GNSS+*.
- **Nam26** · A · Ho Namgung（2026）. [Real-Time Cycle Slip Detection and Isolation for Actual Smartphone Data Using the TDCP-Parity Method](https://doi.org/10.33012/2026.20588). *ION Pacific PNT*.
- **Hu25g** · A · Jiahuan Hu（2025）. [Bridging missing GNSS phase measurements through cycle slip detection for improved smartphone positioning](https://doi.org/10.1007/s00190-025-02002-z). *Journal of Geodesy*.
- **Aga25** · A · Naman Agarwal（2025）. [Investigating Cycle Slip Repair for Single and Multi-Frequency Smartphone GNSS](https://doi.org/10.33012/2025.20340). *ION GNSS+*.
- **Tao26** · A · Xian-Lu Tao（2026）. [A novel cycle slip processing method for reliable urban GNSS positioning: enhanced by TDCP/Doppler combinations and multi-constraints](https://doi.org/10.1088/1361-6501/ae6c41). *Measurement Science and Technology*.

### PPP、手机与相关基线

- **Yu18** · A · Wenkun Yu（2019，2018 在线）. [Precise point positioning with mixed use of time-differenced and undifferenced carrier phase from multiple GNSS](https://doi.org/10.1007/s00190-018-1201-8). *Journal of Geodesy*.
- **Zan22** · A · Farzaneh Zangenehnejad（2022）. [Improving Smartphone PPP and RTK Performance Using Time-Differenced Carrier Phase Observations](https://doi.org/10.33012/2022.18378). *ION GNSS+*.
- **Gui22** · A · Anthony Guillard（2022）. [Using TDCP Measurements in a Low-Cost PPP-IMU Hybridized Filter for Real-Time Applications](https://doi.org/10.33012/2022.18331). *ION GNSS+*.
- **Wan26t** · A · Ruiguang Wang（2026）. [Improving Smartphone Dynamic PPP by Adapting State and Measurement Covariance With TDCP-Aided Detection and Innovations t-Test](https://doi.org/10.1109/TIM.2026.3654701). *IEEE Transactions on Instrumentation and Measurement*.
- **Wan26u** · A · Xi-Long Wang（2026）. [A TDCP-Aided PPP Framework With Cycle Slip Detection, Multipath Mitigation, and Velocity Constraint in Urban Environments](https://doi.org/10.1109/JIOT.2026.3730911). *IEEE Internet of Things Journal*.
- **Wan26w** · A · Jing-Shi Wang（2026 在线）. [Time-Differenced Carrier-Phase Enhanced Factor Graph Optimization for GNSS PPP](https://doi.org/10.1016/j.asr.2026.10.063). *Advances in Space Research*.
- **Yi22** · F · Ding Yi（2022）. [Native Smartphone Single- and Dual-Frequency GNSS-PPP/IMU Solution in Real-World Driving Scenarios](https://doi.org/10.3390/rs14143286). *Remote Sensing*.
- **Yi24b** · A · Ding Yi（2024）. [Improving PPP smartphone processing with adaptive quality control method in obstructed environments when carrier-phase measurements are missing](https://doi.org/10.1007/s10291-023-01596-1). *GPS Solutions*.
- **Yi24** · A · Ding Yi（2024）. [Precise positioning utilizing smartphone GNSS/IMU integration with the combination of Galileo high accuracy service (HAS) corrections and broadcast ephemerides](https://doi.org/10.1007/s10291-024-01689-5). *GPS Solutions*.
- **Yi25** · A · Ding Yi（2025）. [Smartphone GNSS Lane-Level Navigation With Galileo HAS Corrections and an Iterative PPP Algorithm](https://doi.org/10.1109/JIOT.2025.3545816). *IEEE Internet of Things Journal*.
- **Gao25c** · A · Yu-Ting Gao（2025）. [Mitigating pseudorange noise using time-correlated noise estimation from time-differenced observations with an application to PPP](https://doi.org/10.1007/s10291-025-01872-2). *GPS Solutions*.
- **Li20r** · F · Fangchao Li（2020）. [A Novel Dual-Domain Filtering Method to Improve GNSS Performance Based on a Dynamic Model Constructed by TDCP](https://doi.org/10.1109/ACCESS.2020.2990132). *IEEE Access*.

### INS 辅助与相关噪声

- **Du12** · F · Shuang Du（2012）. [Inertial Aided Cycle Slip Detection and Identification for Integrated PPP GPS and INS](https://doi.org/10.3390/s121114344). *Sensors*.
- **Li16b** · A · Zengke Li（2016）. [Inertial Aided Cycle Slip Detection and Repair for PPP/INS Tightly Coupled Navigation](https://doi.org/10.1017/S0373463316000023). *Journal of Navigation*.
- **Yan19e** · F · Sheng Yang（2019）. [Effective Cycle Slip Detection and Repair for PPP/INS Integrated Systems](https://doi.org/10.3390/s19030502). *Sensors*.
- **Kim15** · F · Younsil Kim（2015）. [GPS Cycle Slip Detection Considering Satellite Geometry Based on TDCP/INS Integrated Navigation](https://doi.org/10.3390/s151025336). *Sensors*.
- **Kim19c** · F · Jungbeom Kim（2019）. [Performance Improvement of Time-Differenced Carrier Phase Measurement-Based Integrated GPS/INS Considering Noise Correlation](https://doi.org/10.3390/s19143084). *Sensors*.
- **Kim20b** · F · Jungbeom Kim（2020）. [A Low-Cost, High-Precision Vehicle Navigation System for Deep Urban Multipath Environment Using TDCP Measurements](https://doi.org/10.3390/s20113254). *Sensors*.
- **Zha17e** · A · Ying-Wei Zhao（2017）. [Applying Time-Differenced Carrier Phase in Nondifferential GPS/IMU Tightly Coupled Navigation Systems to Improve the Positioning Performance](https://doi.org/10.1109/TVT.2016.2558206). *IEEE Transactions on Vehicular Technology*.
- **Che21g** · A · Kai Chen（2021）. [An improved TDCP-GNSS/INS integration scheme considering small cycle slip for low-cost land vehicular applications](https://doi.org/10.1088/1361-6501/abd96c). *Measurement Science and Technology*.
- **Mao22** · A · Yi Mao（2022）. [New time-differenced carrier phase approach to GNSS/INS integration](https://doi.org/10.1007/s10291-022-01314-3). *GPS Solutions*.
- **Don20** · F · Yi Dong（2020）. [Tightly Coupled GNSS/INS Integration with Robust Sequential Kalman Filter for Accurate Vehicular Navigation](https://doi.org/10.3390/s20020561). *Sensors*.
- **Che24i** · A · Chao Chen（2024）. [Enhancing TDCP-specified GNSS/INS tightly coupled filter robustness in cascaded for low-cost urban applications](https://doi.org/10.1088/1361-6501/ad6f34). *Measurement Science and Technology*.
- **Bar23** · A · Tim Barford（2023）. [Optimizing GNSS Time-Differenced Carrier Phase Measurements for High-Integrity Inertial Navigation + GNSS Sensor Fusion without Ambiguity Resolution](https://doi.org/10.1109/PLANS53410.2023.10139972). *2023 IEEE/ION Position, Location and Navigation Symposium (PLANS)*.
- **Guo25e** · F · Shuai Guo（2025）. [Development of an adaptive TDCP and RTK/INS tightly coupled navigation system for autonomous vehicles](https://doi.org/10.5194/ica-proc-7-23-2025). *Proceedings of the ICA*.

### 窗口、轨迹与时间校准

- **Bai21b** · F · Xi-Wei Bai（2022，2021 预印本）. [Time-Correlated Window-Carrier-Phase-Aided GNSS Positioning Using Factor Graph Optimization for Urban Positioning](https://doi.org/10.1109/TAES.2022.3149730). *IEEE Transactions on Aerospace and Electronic Systems*.
- **Lyu21** · A · P. Lyu（2021）. [Optimal Time Difference-Based TDCP-GPS/IMU Navigation Using Graph Optimization](https://doi.org/10.1109/tim.2021.3125990). *IEEE Transactions on Instrumentation and Measurement*.
- **Bai24** · A · Shi-Yu Bai（2024）. [Performance Enhancement of Tightly Coupled GNSS/IMU Integration Based on Factor Graph With Robust TDCP Loop Closure](https://doi.org/10.1109/TITS.2023.3317275). *IEEE Transactions on Intelligent Transportation Systems*.
- **Suz22b** · A · Taro Suzuki（2022）. [GNSS Odometry: Precise Trajectory Estimation Based on Carrier Phase Cycle Slip Estimation](https://doi.org/10.1109/LRA.2022.3182795). *IEEE Robotics and Automation Letters*.
- **Suz23** · F · Taro Suzuki（2023）. [Precise Position Estimation Using Smartphone Raw GNSS Data Based on Two-Step Optimization](https://doi.org/10.3390/s23031205). *Sensors*.
- **Yun24** · A · Jeonghyeon Yun（2024）. [Third Place Winner of the Smartphone Decimeter Challenge: Improving Smartphone Accuracy with a Two-Step Accurate Velocity Estimation](https://doi.org/10.33012/2024.19922). *ION GNSS+*.
- **Sko11** · A · Isaac Skog（2011）. [Time Synchronization Errors in Loosely Coupled GPS-Aided Inertial Navigation Systems](https://doi.org/10.1109/TITS.2011.2126569). *IEEE Transactions on Intelligent Transportation Systems*.
- **Mot26** · F · Norizumi Motooka（2026）. [Optimized GNSS/INS Integration with Time Synchronization for High-Accuracy Smartphone Positioning](https://doi.org/10.33012/navi.776). *NAVIGATION*.
- **Liu26x** · A · Liwenle Liu（2026）. [Online Smartphone GNSS/INS Integration With Asynchronous IMU Propagation and Dual Time-Offset Estimation](https://doi.org/10.1109/TIM.2026.3746783). *IEEE Transactions on Instrumentation and Measurement*.

### 资料边界与复查建议

- 上列 54 篇中，17 篇核对了与本问题直接相关的全文内容。对会议摘要及受限出版页，未推断未披露的具体滤波矩阵、交叉协方差处理、机型或基线。文中的统一公式为技术推导，不能当作某篇论文实现的逐式复述。
- 首次复现建议优先取得 Zan22、Gui22、Wan26t、Wan26u、Wan26w、Zha26ab、Nam26 和 Liu26x 的完整方法。重点查输入观测是否复用、速度对应哪个时刻、权阵怎样得到、基线如何定义、是否用到未来数据。
- 第 11 节链接 Android 测量接口，第 12 节链接四处开源实现。代码参考只提供阅读和验证入口，示例与现有工程之间仍需要数据接口适配。
- 两段 Python 小算例已按文中输入执行。实车、GNSS/IMU 对时、逐星质控、PPP 和 PPP-AR 改善需要用独立数据实测，不能以算例或他人论文中的数字代替。

---

[多传感器融合](Multi-Sensor-Fusion) · [第 2 章 GNSS 与 IMU 组合导航](GNSS-INS-Integration) · [上一节 2.7 手机车载实验](GNSS-INS-Integration#tests) · [下一章 3 相机](Camera-Projection-and-Visual-Constraints)
