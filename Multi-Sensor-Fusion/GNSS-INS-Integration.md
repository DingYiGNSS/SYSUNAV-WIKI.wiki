# 2 GNSS 与 IMU 组合导航

[多传感器融合](Multi-Sensor-Fusion) · [上一章 1 坐标系与 IMU 航位推算](IMU-Frames-Mechanization-and-Lever-Arm) · [下一章 3 相机](Camera-Projection-and-Visual-Constraints)

<a name="ms2"></a>

## 章节目录

- [2.1 时间同步与杆臂](#sync)
- [2.2 误差状态与协方差传播](#error)
- [2.3 GNSS/INS 松组合](#lc)
- [2.4 PPP/IMU 紧组合](#ppptc)
- [2.5 RTK/IMU 紧组合与 PPP/RTK 混合解](#rtktc)
- [2.6 EKF 更新与反馈](#feedback)
- [2.7 手机车载实验](#tests)

我从论文式（2.38）里的 $`P_{\rm IMU}`$ 和 $`L_{\rm IMU}`$ 算起。IMU 给出角速度和比力，据此传播接收机状态，再由 GNSS 观测模型构造伪距与载波相位的预测值。

回到 PPP 里原来的 $`W`$ 就容易理解了。之前我用一个近似接收机位置算卫地距离。现在，先用 IMU 把上个历元的位置推到当前时刻，再把这个位置移到天线上。卫星位置、钟差和大气改正仍然来自 GNSS 模型。**下标 IMU 表示计算值用了惯导预测的位置。** 算完以后，仍是用实际观测减计算值。

![惯导预测以及两条量测更新路径](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Multi-Sensor-Fusion/assets/fusion/loop.png)

*图 6　按论文第 2.3.3 节和 OneNote 中的松组合流程整理。两种结构共用惯导传播，进入更新的量不同。*

<a name="sync"></a>

## 2.1 时间同步与杆臂

### 2.1.1 两路手机 IMU 的时间戳

我在 Mi 8 的数据里先遇到的是时间对不齐。把一小段加速度计和陀螺仪的时间戳画到同一条线上，两个传感器的记录并不成对出现。

![手机 IMU 原始采样时刻](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Multi-Sensor-Fusion/assets/fusion/yi-timestamps.png)

*图 7　论文图 5.2，第 102 页。蓝色和橙色分别是加速度计与陀螺仪样本。相邻两行记录未必属于同一时刻。*

论文图 5.3 给出的平均间隔约为 5.8 ms，但实际间隔会变。第 5.2.1 节的做法是将两路数据各自线性插值到 100 Hz，便于和 Xsens 使用同一套处理程序。这个频率是统一后的处理频率。论文第 5.2.3 节也写明，当时没有用 GPS PPS 做硬件同步。

取一个小例子。目标时刻是 10 ms，加速度计在 6 和 12 ms 的读数为 0.2、0.5 m/s²，陀螺仪在 8 和 13 ms 的读数为 0.10、0.15 rad/s。对每一路分别算

```math
y(t)=y_0+\frac{t-t_0}{t_1-t_0}(y_1-y_0).
```

由此得到 $`f(10)=0.40`$ m/s²、$`\omega(10)=0.12`$ rad/s。两路数据在 10 ms 对齐了。但若整个 IMU 时钟相对 GNSS 慢了 50 ms，此时仍有 50 ms 的共同偏差。车辆速度为 15 m/s 时，对应约 0.75 m 的沿程差。

| 我在日志里区分的时间 | 用处 |
|---|---|
| 传感器采样时刻 | 决定相邻 IMU 之间积多少时间 |
| 手机单调时钟与 GNSS 时间的对应记录 | 拟合历元偏移，必要时估计时钟漂移，遇到重启分段 |
| GNSS 观测时刻 | 决定机械编排停止在哪里、哪一时刻做更新 |
| 程序收到数据的时刻 | 分析缓存和传输延迟，不能直接替代采样时刻 |

单调钟和 GNSS 时标可先在连续区段内写成 $`t_G=t_{G0}+\alpha(t_s-t_{s0})+\beta`$。只有一个对应点时，我只能在假设比例已知的情况下定偏移。插值需要下一条样本，实时处理须保留相应缓存。若中间确实丢了长段数据，我把缺口单列出来，不跨缺口补一条虚假的平滑运动。

### 2.1.2 GNSS 历元间的实际积分时间

OneNote 写过两个 GPS 周内秒，253860.01350541 和 253860.204。两者相差 0.19049459 s。这个差本身不能说明程序错了，关键在于第一个时刻究竟表示积分起点、末样本还是读取缓存的位置。

我另取一段 100 Hz 数据，设上次更新正好在 100.000 s，下次 GNSS 观测在 100.024 s。

| 步骤 | 覆盖区间 / s | $`\Delta t`$ | 结果 |
|---|---|---:|---|
| 1 | 100.000 至 100.010 | 10 ms | 推到第一条采样边界 |
| 2 | 100.010 至 100.020 | 10 ms | 推到第二条采样边界 |
| 3 | 100.020 至 100.024 | 4 ms | 取边界值，做 GNSS 更新 |
| 下一次传播 | 100.024 至 100.030 | 6 ms | 用更新后的状态接着积分 |

所以 `tor_s` 若直接乘在角速率和比力上，其量纲就是秒。100 Hz 对应 0.01 s。前三步总和应等于 0.024 s，误差协方差也要传播相同的时长。若只把最后的 0.004 s 用来传播整段协方差，估计值走完了 24 ms，而它的不确定度只走了 4 ms。原记录中的 0.2 s 是特定分支的读入判断，不能据此设定积分步长。

### 2.1.3 从 IMU 测量中心到天线参考点

我统一把杆臂 $`\ell^b`$ 定义为从 IMU 中心 I 指向 GNSS 观测模型采用的天线参考点 A，在 b 系量取。若量到的是 ARP，卫星频率相关的相位中心偏移另在天线模型中处理。用于比较的 SPAN 参考轨迹、手机和车体原点也要分别标记。

```math
r_A^e=r_I^e+C_b^e\ell^b.
```

从 GNSS 初始化 IMU 就做减法，从 IMU 预测 GNSS 就做加法。一次转换只做一遍。早期代码片段里 `leverarm=(0.076,0.245,-0.188)`，如果确认单位为米、按 FRD 量取且方向为 I 到 A，那么车水平向北时，换到 ENU 是 $`(0.245,0.076,0.188)`$ m。历史片段本身没有把端点交代完整，所以这里只做符号验算。

天线速度是上式对地固时间的导数。刚性安装时 $`\ell^b`$ 不变，变化的是 $`C_b^e`$。代入第一章的姿态微分式，

```math
\begin{aligned}
v_A^e&=v_I^e+\dot C_b^e\ell^b\\
&=v_I^e+C_b^e(\omega_{ib}^b\times\ell^b)
              -\omega_{ie}^e\times(C_b^e\ell^b)\\
&=v_I^e+C_b^e(\omega_{eb}^b\times\ell^b).
\end{aligned}
```

![杆臂位置和转动速度](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Multi-Sensor-Fusion/assets/fusion/lever.png)

*图 8　延续第一章的右转算例。橙色只画天线相对 IMU 的附加速度。*

若天线在正前方 1 m，右转时 $`\omega_{eb}^b=[0,0,0.5]^{\mathsf T}`$ rad/s，叉乘得到 $`[0,0.5,0]^{\mathsf T}`$ m/s。车头朝北的一瞬，天线比 IMU 多了 0.5 m/s 的东向速度。以相同速度直行时这个差消失。若速度创新一转弯就变大，我会先查这一项。

还有一组旧测量可用于检查单位。按右、前、上记录的 $`(21,33.5,-33)`$ 英寸转成 FRD 后为 $`(0.8509,0.5334,0.8382)`$ m，模长约 1.308 m。它与另记的 54 英寸（1.3716 m）不一致。没有复核安装图、轴向和量取端点前，我把这组数保留为旧记录，不写成设备默认值。

<a name="error"></a>

## 2.2 误差状态与协方差传播

### 2.2.1 名义状态预测与误差状态转移

在 `PredictIMUStates` 里，我已经用陀螺和比力算出了位置，后面又有一个 `updatePhi`。当时的疑问是，位置到底预测了几次？

假设刚刚算出车在某处向北行驶。第一章的机械编排给出了下一刻的**名义轨迹**。现在假定初始俯仰多了 0.1°，我还想知道这一点倾斜会带来多少速度、位置误差。对名义轨迹附近的扰动做线性化，得到的就是 $`\Phi`$。它负责传播误差及误差之间的相关性。

我按论文式（2.40）的排列保留 15 维惯导误差。向量分量统一用真值减名义值。姿态用 ECEF 下左乘的小旋转定义，所有线性化和反馈都跟着这个定义走。

```math
\delta x_I=
[\delta r^{e\mathsf T},\delta v^{e\mathsf T},
 \delta\theta^{e\mathsf T},\delta b_a^{b\mathsf T},
 \delta b_g^{b\mathsf T}]^{\mathsf T},
\qquad
C_{\rm true}\simeq(I+[\delta\theta^e]_\times)\hat C.
```

| 分块 | 维数 | 单位 | 对后续结果的影响 |
|---|---:|---|---|
| 位置误差 | 3 | m | 直接改变卫地距离 |
| 速度误差 | 3 | m/s | 随积分进入位置，也影响多普勒 |
| 小姿态误差 | 3 | rad | 改变比力投影和天线杆臂方向 |
| 加速度计零偏误差 | 3 | m/s² | 改变下一步参与积分的比力 |
| 陀螺零偏误差 | 3 | rad/s | 先影响姿态，再影响比力投影 |

### 2.2.2 由速度方程推导误差矩阵行

令 $`\hat f^b=\tilde f^b-\hat b_a`$。真实比力为 $`\hat f^b-\delta b_a-n_a`$。代入真实姿态并略去小量之间的乘积，

```math
\begin{aligned}
C_{\rm true}f_{\rm true}^b-\hat C\hat f^b
&\simeq[\delta\theta^e]_\times\hat C\hat f^b-\hat C\delta b_a-\hat C n_a\\
&=-[\hat f^e]_\times\delta\theta^e-\hat C\delta b_a-\hat C n_a .
\end{aligned}
```

第一项的负号来自叉乘交换次序。再把重力变化写成 $`G_r\delta r`$，其中 $`G_r=\partial g^e/\partial r^e`$，把科里奥利项作差，得到

```math
\delta\dot v^e=G_r\delta r^e-2\Omega\delta v^e
-[\hat f^e]_\times\delta\theta^e-\hat C\delta b_a-\hat C n_a.
```

同理，对 $`C_{\rm true}\hat C^{\mathsf T}`$ 求导，机体共同的角运动相消，留下地球坐标轴的转动与陀螺误差，

```math
\delta\dot\theta^e=-\Omega\delta\theta^e-\hat C\delta b_g-\hat C n_g .
```

加上 $`\delta\dot r=\delta v`$，两组零偏暂用随机游走表示，便有 $`\delta\dot x_I=F_I\delta x_I+G w`$。这里把连续矩阵记为 $`F_I`$，离散矩阵记为 $`\Phi_I`$。

```math
F_I=\begin{bmatrix}
0&I&0&0&0\\
G_r&-2\Omega&-[\hat f^e]_\times&-\hat C&0\\
0&0&-\Omega&0&-\hat C\\
0&0&0&0&0\\
0&0&0&0&0
\end{bmatrix},\qquad
G=\begin{bmatrix}
0&0&0&0\\
-\hat C&0&0&0\\
0&-\hat C&0&0\\
0&0&I&0\\
0&0&0&I
\end{bmatrix}.
```

每个小块均为 $`3\times3`$，$`w`$ 按加速度白噪声、陀螺白噪声、两组零偏驱动噪声排序。若选择一阶高斯–马尔可夫零偏模型，相应对角块变成 $`-I/\tau_b`$。这里从统一误差定义重推，因此与论文式（2.41）及历史程序对照时，须先换算状态的符号和排列，不能只拷贝其中一块。

### 2.2.3 由多步 IMU 传播合成 GNSS 间隔

在每个短步内冻结 $`F_I,G`$，连续噪声强度定义为 $`E[w(t)w(\tau)^{\mathsf T}]=Q_c\delta(t-\tau)`$。于是

```math
\begin{aligned}
\Phi_j&=\exp(F_{I,j}\Delta t_j)\simeq I+F_{I,j}\Delta t_j,\\
Q_j&=\int_0^{\Delta t_j}\exp(F_{I,j}u)GQ_cG^{\mathsf T}
                     \exp(F_{I,j}^{\mathsf T}u)\,du,\\
P_{j+1}^-&=\Phi_jP_j^+\Phi_j^{\mathsf T}+Q_j .
\end{aligned}
```

例如只保留一维位置和速度，白加速度噪声强度为 $`q_a`$。某个时刻的速度扰动在接下来的 $`u`$ 秒里还会变成位置扰动，噪声映射向量为 $`[u,1]^{\mathsf T}`$。直接积分得到

```math
Q=q_a\int_0^{\Delta t}
\begin{bmatrix}u^2&u\\u&1\end{bmatrix}du
=q_a\begin{bmatrix}
\Delta t^3/3&\Delta t^2/2\\
\Delta t^2/2&\Delta t
\end{bmatrix}.
```

位置和速度的噪声来自同一个加速度扰动，非对角项自然不为零。对照论文式（2.44）的简化噪声分块时，我用这个二维例子检查采样间隔、单位和离散化假设。

若到 GNSS 时刻才统一更新协方差，我从 $`\Phi_*=I,Q_*=0`$ 开始，每个 IMU 小步都累加

```math
\Phi_*\leftarrow\Phi_j\Phi_*,\qquad
Q_*\leftarrow\Phi_jQ_*\Phi_j^{\mathsf T}+Q_j .
```

两步合并后，第一步引入的噪声已被第二步传播，所以 $`Q_*=\Phi_2Q_1\Phi_2^{\mathsf T}+Q_2`$。这也解释了为什么直接把每一步 $`Q_j`$ 相加通常不够。逐步更新 $`P`$ 与合并后一次传播是两种实现，不能先做完一种再把另一种也执行一遍。

<a name="lc"></a>

## 2.3 GNSS/INS 松组合

位置解和速度解都落在天线点时，我用同一时刻的天线预测值形成创新。令 $`r_\ell=\hat C\ell^b`$，$`u_\ell=\hat C(\hat\omega_{eb}^b\times\ell^b)`$，

```math
\nu_{\rm LC}=
\begin{bmatrix}
r_{A,\rm GNSS}^e-(\hat r_I^e+r_\ell)\\
v_{A,\rm GNSS}^e-(\hat v_I^e+u_\ell)
\end{bmatrix}.
```

只看位置三行。姿态有小误差时，天线也转了一点，

```math
\delta r_A^e=\delta r_I^e+\delta\theta^e\times r_\ell
             =\delta r_I^e-[r_\ell]_\times\delta\theta^e .
```

于是位置对应的三个观测行是

```math
H_r=[I,\ 0,\ -[r_\ell]_\times,\ 0,\ 0].
```

再看速度。把 $`u_\ell`$ 展开成 $`a_\ell-\Omega r_\ell`$，其中 $`a_\ell=\hat C(\hat\omega_{ib}^b\times\ell^b)`$。第一项随姿态变化，角速度还会因陀螺偏差而改变。所以在本文误差约定下，

```math
H_v=[0,\ I,\ -[a_\ell]_\times+\Omega[r_\ell]_\times,\ 0,\ \hat C[\ell^b]_\times].
```

将杆臂置零，两个式子就只剩位置和速度的单位阵块。真实数据里，速度预测还使用了陀螺读数，测量噪声及其与传播的相关性要按实际处理方式考虑。若 GNSS 接口只给有效位置，我只保留位置三行。没有速度观测时填三个零，相当于额外告诉滤波器“车停着”。

<a name="ppptc"></a>

## 2.4 PPP/IMU 紧组合

### 2.4.1 从上一历元状态到单星观测预测

设星历、钟差、信号传播和天线改正已按 PPP 模型处理，卫星坐标与接收机坐标统一到相应计算框架。由惯导预测天线位置后，计算几何距离和由接收机指向卫星的单位向量，

```math
\hat\rho^s=\|r_s^e-\hat r_A^e\|,\qquad
u^s=\frac{r_s^e-\hat r_A^e}{\hat\rho^s}.
```

接收机沿着视线向卫星移动一米，距离就短一米，因此 $`\partial\rho/\partial r_A=-u^{s\mathsf T}`$。把刚才的天线位置误差代入，

```math
\delta\rho^s=-u^{s\mathsf T}\delta r_I^e
 +u^{s\mathsf T}[r_\ell]_\times\delta\theta^e.
```

这个式子是 PPP 和 IMU 在设计矩阵里碰到一起的地方。原来的位置列仍是 $`-u^{s\mathsf T}`$，多出来的姿态列来自天线与 IMU 之间的距离。

### 2.4.2 码和相位的紧组合观测方程

沿用[非差非组合 PPP 模型](PPP-UCUD-IF-and-DCB-OSB)。这里把相位换成米，接收机钟差 $`b_c`$ 也用米，湿延迟用天顶量 $`Z_w`$，参考频率斜向电离层为 $`I^s`$。频率系数 $`\gamma_i=f_1^2/f_i^2`$。用 $`d_{P,i}^s,d_{L,i}^s`$ 汇总已知项，$`B_i^s`$ 表示当前弧段按所用偏差基准定义的米制模糊度。

```math
\begin{aligned}
\hat P_i^s&=\hat\rho^s+\hat b_c+m_w^s\hat Z_w+
   \gamma_i\hat I^s+d_{P,i}^s,\\
\hat L_i^s&=\hat\rho^s+\hat b_c+m_w^s\hat Z_w-
   \gamma_i\hat I^s+\hat B_i^s+d_{L,i}^s,\\
\nu_{P,i}^s&=P_{i,\rm obs}^s-\hat P_i^s,\qquad
\nu_{L,i}^s=L_{i,\rm obs}^s-\hat L_i^s .
\end{aligned}
```

我将论文式（2.39）的公共部分挪到前面，形成 $`[\delta x_I,\delta b_c,\delta Z_w,\delta I^1,\ldots,\delta B_1^1,\ldots]`$ 的分块顺序。同一颗星的四行可以共用下面两个记号。

```math
h_r=-u^{s\mathsf T},\qquad h_\theta=u^{s\mathsf T}[r_\ell]_\times.
```

| 观测行 | 位置 | 速度 | 姿态 | 两组零偏 | 钟差 | 湿延迟 | 本星电离层 | $`B_1^s`$ | $`B_2^s`$ |
|---|---|---:|---|---:|---:|---|---:|---:|---:|
| $`P_1`$ | $`h_r`$ | 0 | $`h_\theta`$ | 0 | 1 | $`m_w`$ | 1 | 0 | 0 |
| $`P_2`$ | $`h_r`$ | 0 | $`h_\theta`$ | 0 | 1 | $`m_w`$ | $`\gamma_2`$ | 0 | 0 |
| $`L_1`$ | $`h_r`$ | 0 | $`h_\theta`$ | 0 | 1 | $`m_w`$ | −1 | 1 | 0 |
| $`L_2`$ | $`h_r`$ | 0 | $`h_\theta`$ | 0 | 1 | $`m_w`$ | $`-\gamma_2`$ | 0 | 1 |

若模糊度用周，上表对应的 1 换成波长 $`\lambda_i`$。若一个系统有 8 颗星，每颗都有双频码和相位，暂不估钟漂、接收机 DCB 等附加项，未知数为 $`15+1+1+8+16=41`$，观测数为 32。此时 $`H`$ 是 $`32\times41`$，$`P^-`$ 是 $`41\times41`$，创新协方差是 $`32\times32`$，增益是 $`41\times32`$。只有码可用的卫星保留有效码行，不造空相位。

同一历元 32 行少于 41 列，之前传播下来的状态和协方差仍然提供信息。初次启动时若没有可靠先验，直接套用这个维数并不能使所有参数可观。更换弧段后也要区分旧参数与新参数。

### 2.4.3 单星残差的状态改正

先假设 $`u=[0.6,0.8,0]^{\mathsf T}`$，位置发生 $`\delta r=[1,0,0]^{\mathsf T}`$ m 的改正，其他量保持不变。预测距离会缩短 0.6 m。若只有该星的码创新 −0.6 m，沿视线的其他位移、钟差或电离层误差也能解释它。滤波器会根据各项不确定度和相关性分配改正。

因此，紧组合在一两颗星时仍可能更新部分方向，但能输出一个位置与该历元独立解出三维位置和钟差是两件事。没有任何卫星参与时，若没有其他有效约束，输出只能来自惯导传播。

<a name="rtktc"></a>

## 2.5 RTK/IMU 紧组合与 PPP/RTK 混合解

论文第 5.2.2 节中，RTK/IMU 和 PPP/IMU 共用惯导方程。区别从 GNSS 的观测量开始。设 $`r`$ 是流动站、$`b_0`$ 是基准站、$`q`$ 为参考星、$`s`$ 是另一颗卫星。同系统同频信号的双差定义为

```math
\nabla\Delta P^{sq}=(P_r^s-P_{b_0}^s)-(P_r^q-P_{b_0}^q).
```

先在站间作差，消去公共卫星钟项，再在星间作差，消去同一系统的接收机钟项。相位也按同一顺序处理。若基准站位置已知，几何项对流动站天线位置的导数只剩

```math
h_{\rm DD}=-(u^s-u^q)^{\mathsf T},\qquad
\delta\rho_{\rm DD}=h_{\rm DD}
  (\delta r_I-[r_\ell]_\times\delta\theta).
```

大气残差按基线长度和实际模型处理，相位还要带双差模糊度。将原始协方差按差分矩阵 $`D`$ 传播为 $`R_{\rm DD}=DRD^{\mathsf T}`$。两颗非参考星共用参考星。若每个原始码都独立、方差均为 $`\sigma^2`$，两个双差各自方差是 $`4\sigma^2`$，互协方差是 $`2\sigma^2`$。忽略这个非对角项，会把公共参考星带来的误差看成两份独立信息。

| 层次 | 进入估计的量 | 本文如何处理 |
|---|---|---|
| RTK 位置松组合 | 已解算的 RTK 位置和协方差 | 直接使用 2.3 节的天线位置模型 |
| RTK/IMU 紧组合 | 基准站和流动站的码、相位及其差分 | 联合估计惯导误差和 GNSS 参数，检查弧段及参考星 |
| PPP/IMU 紧组合 | 逐星非差观测及精密改正 | 保留接收机钟差与相应偏差基准 |
| PPP/RTK 混合解 | 上述不同引擎得到的位置与质量信息 | 在解层面组合，单独考虑两路的公共误差 |

![York 手机 PPP 和 RTK 的处理结构](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Multi-Sensor-Fusion/assets/fusion/yi-hybrid.png)

*图 9　论文图 5.4，第 104 页。这里同时存在 GNSS/IMU 的紧组合与 PPP、RTK 的解层面组合。第 5 章使用 GFZ 快速轨钟等产品模拟实时处理条件，保留前向处理流程。*

论文式（5.3）写的是两路解的加权平均。对一个坐标分量，若 RTK 估得 10.0 m、PPP 估得 11.0 m，给两者权重 4 和 1，得到 10.2 m。现在若要给混合解报精度，我还需查两路之间的相关性。设 $`x_h=\alpha x_R+(1-\alpha)x_P`$，则

```math
\sigma_h^2=\alpha^2\sigma_R^2+(1-\alpha)^2\sigma_P^2+
2\alpha(1-\alpha)\mathrm{Cov}(x_R,x_P).
```

同一部手机、同一组卫星，甚至同一段 IMU 传播都可能产生公共误差。若两路误差完全相同，平均后也不会抵消。我在复现实验时会保留两路独立输出和混合结果，不把相关的两个位置再作为独立观测送回同一个滤波器。

<a name="feedback"></a>

## 2.6 EKF 更新与反馈

### 2.6.1 观测矩阵与增益矩阵中的零偏项

前面的 PPP 表里，零偏对应的直接观测列全是零。但经过传播，位置误差与零偏已经相关。为单独看清这一点，取一维状态 $`[\delta p,\delta b_a]^{\mathsf T}`$，速度初值已知，假设 2 秒内只有加速度计零偏影响位置。

```math
\delta p_2=\delta p_0-\tfrac12(2)^2\delta b_a
=\delta p_0-2\delta b_a.
```

设初始位置方差 1 m²，零偏方差 0.04 (m/s²)²，二者起初独立，两秒后

```math
\Phi=\begin{bmatrix}1&-2\\0&1\end{bmatrix},\qquad
P^-=\Phi\begin{bmatrix}1&0\\0&0.04\end{bmatrix}\Phi^{\mathsf T}
=\begin{bmatrix}1.16&-0.08\\-0.08&0.04\end{bmatrix}.
```

GNSS 只观测位置，$`H=[1,0]`$，观测方差为 0.84 m²。若位置创新为 +1 m，

```math
S=1.16+0.84=2,\qquad
K=P^-H^{\mathsf T}S^{-1}=\begin{bmatrix}0.58\\-0.04\end{bmatrix}.
```

位置向前改 0.58 m，同时零偏估值减小 0.04 m/s²。下一帧从加速度中减去的偏差变小了，参与积分的前向比力随之增大。**GNSS 对零偏的改正来自 $`P^-`$ 里的 −0.08。** 如果每次重建矩阵都把交叉协方差清掉，这条改正就断了。

### 2.6.2 观测更新、检验与反馈

把一维例子扩展到全部卫星。误差状态在前一历元已反馈并置零，本步在名义预测值处线性化，$`\nu=z-h(\hat x^-)`$ 已是创新。

```math
\begin{aligned}
S&=HP^-H^{\mathsf T}+R,\qquad K=P^-H^{\mathsf T}S^{-1},\\
\widehat{\delta x}&=K\nu,\qquad e_{\rm post}\simeq\nu-H\widehat{\delta x},\\
P^+&=(I-KH)P^-(I-KH)^{\mathsf T}+KRK^{\mathsf T}.
\end{aligned}
```

我先检验时间、弧段、创新和验后残差。若剔除某一行后重算，回到同一份更新前的状态和 $`P^-`$，同步删除或重建对应的 $`H,R,\nu`$。否则同一批观测会被吸收两次。通过检验后再反馈，

```math
\begin{aligned}
\hat r^+&=\hat r^-+\widehat{\delta r},&
\hat v^+&=\hat v^-+\widehat{\delta v},\\
\hat C^+&=\exp([\widehat{\delta\theta}]_\times)\hat C^-,&
\hat b_{a,g}^+&=\hat b_{a,g}^-+\widehat{\delta b}_{a,g}.
\end{aligned}
```

将注入后的误差均值重置为零，保留更新后的不确定度。若显式做姿态误差坐标重置，在本文左乘定义下，一阶重置块为 $`J_\theta\simeq I+\tfrac12[\widehat{\delta\theta}]_\times`$。把它嵌入完整重置矩阵 $`J`$，令 $`P_{\rm reset}=JP^+J^{\mathsf T}`$，姿态与其他状态间的交叉块也随之变换。

**旧笔记里为什么有的减、有的加。** 我当时抄下来的代码是位置和速度减 `dx`、姿态左乘 `I-skew(rot_temp)`、零偏加 `Ximu`。若程序把导航误差定义为“名义减真值”，把偏差改正仍定义为“真值减估值”，这些符号可以同时成立。用一个分块对角阵 $`T`$ 把本文的导航误差三块取负、偏差块保持不变，则

```math
\delta x'=T\delta x,\qquad H'=HT^{-1},\qquad
\Phi'=T\Phi T^{-1},\qquad P'=TPT^{\mathsf T}.
```

在保持创新方向不变时 $`K'=TK`$，所以改正符号跟着变，最终物理位置不变。这个变换给出一套可验证的解释。历史代码的实际约定还要连同 `W_mat`、`A_mat` 的构造和反馈一起核对。

### 2.6.3 YorkU 与 SYSUNav 的单历元循环

| 历史记录中的入口或变量 | 计算内容 | 我会同时打印的量 |
|---|---|---|
| `readImuData`、`imutimeSync` | 读入本 GNSS 时段的样本并处理边界 | 首末采样时刻、有效步长之和、缺口 |
| `InitializeImuProcessing`、`Cne`、`Cbn` | 确定初值，形成 `Cbe` | 车头方向、当地竖轴、初始天线与 IMU 位置 |
| `UpdateIMUMeasurements`、`Navequations_ECEF` | 扣偏，更新姿态、比力、速度和位置 | 原始量、补偿量、平均姿态及重力 |
| `updatePhi`、`Q`、`PX_mat` | 传播误差及协方差 | 实际覆盖时长、交叉块、对称性和最小特征值 |
| `Cbe * leverarm`、`W_mat`、`A_mat` | 预测天线位置，构建创新和设计矩阵 | 每星的观测值、几何项、钟差、偏差项和行号 |
| `VX_mat`、`Kgain`、`dx`、`Postfit` | 求增益、检验和反馈 | 剔除前后的观测集合、零偏和下一步的先验 |

旧稿里 2026 年 5 月的 SYSUNav 记录涉及 PPP 解算后再反馈位置、速度的两段处理。6 月记录则重点讨论紧组合状态列映射。我区分这两种处理时，直接查看最终进滤波器的究竟是位置差，还是每颗卫星的码、相位差。若卫星升降或周跳导致状态列改变，先按“系统、卫星、信号、弧段”匹配，再继承对应的协方差。以上是版本阅读笔记，当前功能以实际代码为准。

<a name="tests"></a>

## 2.7 手机车载实验

### 2.7.1 两段 60 秒断星的误差对照

论文第 5.3.1 节选了两段各 60 s 的人工 GNSS 中断。用 SPAN 参考解提供初始化信息，并把参考点按杆臂移到手机对应位置。中断内不加入 GNSS 更新。参考轨迹仍由完整数据后处理获得。这套试验能单独观察惯性传播，在真实桥下由手机自己提供初值时，误差还会受入桥前定位质量影响。

![断星 A 实测水平误差](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Multi-Sensor-Fusion/assets/fusion/yi-gap-a.png)

*图 10　论文图 5.5(a)，Outage A。红线为 Mi 8，蓝线为 Xsens。断星前引擎已运行约 5 min。*

![断星 B 实测水平误差](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Multi-Sensor-Fusion/assets/fusion/yi-gap-b.png)

*图 11　论文图 5.6(a)，Outage B。两张图采用相同的横纵轴尺度。断星前已运行约 15 min。*

A 段手机误差在整个区间都高于 Xsens。B 段前一部分两条曲线更接近，约 20 s 后逐渐拉开。两段到 60 s 时的差距很大，我又回去看中断前估出来的零偏。

![两台 IMU 的偏差估计时间序列](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Multi-Sensor-Fusion/assets/fusion/yi-bias.png)

*图 12　论文图 5.7，第 108 页。上排加速度计零偏，下排陀螺零偏。两台设备的纵轴尺度不同。*

B 段开始前，零偏已有更长的估计时间，陀螺零偏也趋于稳定。结合第一章的 $`t^3`$ 项，这能解释一部分差异。两段路况、初始误差和转弯情况也有区别，仅凭这两段无法推出手机一定要预热 15 min，或一定能在断星 10 s 内达到某个精度。

OneNote 的 `1130track3k` 调试记录还提到跳过处理序号 915–925，在 926 重置 reader，以及给 Mi 8 试加约两秒偏移。复现实验时我把这种调试分支与正式断星分开。正式试验只屏蔽指定区间的 GNSS 更新，保持 IMU 读入连续，另记恢复后的首个有效创新、弧段重建和重新稳定所需的时间。

### 2.7.2 全程 P95 与最大水平误差

论文表 5.1 的三次同路线实验分别为 2021 年 11 月 30 日、8 月 8 日和 10 月 12 日，时长 24、27、23 min。将表 5.2 至 5.4 按同一试验配对，箭头左、右依次为未加和加入手机 IMU 紧组合的结果，单位均为 m。

| 试验 | 方法 | 水平 P95 | 水平 RMS | 最大水平误差 |
|---|---|---:|---:|---:|
| 1 | RTK | 1.9 → 1.9 | 2.2 → 1.3 | 62.5 → 15.8 |
| 1 | PPP | 2.2 → 2.2 | 1.9 → 1.7 | 35.3 → 18.9 |
| 2 | RTK | 2.5 → 2.5 | 2.1 → 1.5 | 38.5 → 13.3 |
| 2 | PPP | 2.6 → 2.6 | 1.6 → 1.4 | 27.3 → 10.6 |
| 3 | RTK | 2.4 → 2.1 | 2.6 → 1.6 | 41.4 → 24.0 |
| 3 | PPP | 2.7 → 2.6 | 2.2 → 1.9 | 22.7 → 14.8 |

试验 1 的 RTK 最明显。P95 保持在 1.9 m，最大误差却从 62.5 m 降到了 15.8 m。如果异常只发生在很少几个历元，P95 可以不变，误差平方和却会改变很多。于是我把同一批数据再按环境拆开。

![各类道路环境下四种处理方案的水平 RMS](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Multi-Sensor-Fusion/assets/fusion/road.png)

*图 13　按论文表 5.5 重绘。社区街道的两根柱子几乎重合，高架遮挡段的差异才明显。*

| 环境 | RTK → RTK/IMU，P95 | PPP → PPP/IMU，P95 | PPP → PPP/IMU，RMS |
|---|---:|---:|---:|
| 郊区主干路 | 2.0 → 2.0 | 2.2 → 2.1 | 1.5 → 1.5 |
| 社区街道 | 2.0 → 2.0 | 2.2 → 2.2 | 1.6 → 1.6 |
| 高架遮挡段 | 19.1 → 15.2 | 21.5 → 14.7 | 9.0 → 6.3 |

这就回到了开头的两组数字。进入遮挡前，GNSS 持续帮助估计速度、姿态和零偏。短时间缺测时，这些信息仍在预测里。如果继续没有可靠更新，图 10 和图 11 的漂移又会出现。IMU 对一小段粗差和对整段道路平均误差的影响，本来就可能不同。

### 2.7.3 混合解、少星历元与 HAS 实验

![三次路测六种策略统计](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Multi-Sensor-Fusion/assets/fusion/yi-six.png)

*图 14　论文图 5.18，第 118 页。三次路测统计中，混合 PPP/RTK 的水平 RMS 从 2.0 m 降至加入 IMU 后的 1.4 m。图中 95%、68% 和 RMS 是三个不同统计量。*

论文表 5.6 还按实际参与处理的卫星数分组。四颗星那一组，PPP 与 PPP/IMU 的水平 RMS 分别是 67.7 和 1.5 m。七颗星那一组反而是 4.6 和 6.4 m。按卫星数分组混合了不同的几何、遮挡位置和历史状态，不能拿这些数字拟合一条“卫星越少，提升一定越大”的规律。零颗星那组的 3.5 m 也是对应样本的统计，不代表连续断星 60 s 的末端误差。

![HAS 与广播产品组合的四组手机实验](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Multi-Sensor-Fusion/assets/fusion/yi-has.png)

*图 15　论文图 6.15，第 142 页。蓝色比较最大水平误差，绿色比较水平 RMS。四次实验使用 HAS 与广播产品组合的 GREC 方案，和前面的三次试验分别统计。*

第 6 章换了产品、手机和试验日期。图中的数据集 2 是 2022 年 10 月 10 日的 Mi 8，最大误差由 32.5 m 降到 9.3 m。数据集 3 是 2023 年 7 月 26 日的 S21+，开阔与郊区路段较多，图上两种方法的 RMS 都约为 1.3 m。第 6.4.4 节给出的四组总体结论是最大误差约降低 59%，总体 RMS 降低 0.1 m。

如果继续做手机实时组合导航，我会把断星前最后一次可靠更新、第一次恢复观测和误差峰值三个时刻放到一条时间轴上，同时保留可用卫星数、实际更新行数、弧段、零偏和原始创新。这样才能把纯惯导漂移、恢复时的异常观测、时间错位和错误反馈逐一分开。

---

[多传感器融合](Multi-Sensor-Fusion) · [上一章 1 坐标系与 IMU 航位推算](IMU-Frames-Mechanization-and-Lever-Arm) · [下一章 3 相机](Camera-Projection-and-Visual-Constraints) · [资料与公式索引](Multi-Sensor-Fusion#fusion-references)
