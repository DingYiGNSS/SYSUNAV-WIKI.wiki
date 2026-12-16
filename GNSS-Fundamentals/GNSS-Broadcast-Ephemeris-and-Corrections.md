# 广播星历与观测改正

[GNSS 定位基础](GNSS-Fundamentals#user-content-sidebar-gnss-fundamentals)

### TOC、TOE 与发射时刻

| 时间量 | 在处理中的用途 | RINEX 3.05 GPS NAV 中的位置 |
| --- | --- | --- |
| TOC（Time of Clock） | 卫星钟差多项式的参考时刻。计算卫星钟差时以发射时刻相对 TOC 的时间差为自变量。 | 每条卫星记录首行的历元 |
| TOE（Time of Ephemeris） | 轨道参数的参考时刻。传播广播轨道时使用发射时刻相对 TOE 的时间差。 | 第 4 行首个数值字段，单位为 GPS 周内秒 |
| 电文发送时间（Transmission Time of Message） | 标识该导航电文何时发送，可用于判断记录是否已经可用。 | 第 8 行首个数值字段，单位为 GPS 周内秒 |
| 当前观测的信号发射时刻 | 由当前接收时刻与传播时间推算，用于求这一历元对应的卫星钟差和位置。 | 由观测和星历计算 |

上表的行号从 GPS 导航记录首行开始。GLONASS 在 RINEX 3.05 中记录 UTC 参考历元和电文帧时刻，并提供位置、速度和加速度用于轨道传播。原稿将 GLONASS 首行历元同时用作钟差和状态传播的参考时刻。[RINEX 3.05，附录 A6、A10](https://files.igs.org/pub/data/format/rinex305.pdf)

### 从伪距到卫星位置

YorkUPPP 笔记用伪距除以光速估计传播时间，再从接收历元反推发射时刻，并在轨道传播前修正卫星钟差。若使用双频无电离层组合伪距，可把同一处理模式下的组合值代入。下面采用「卫星钟读数减系统时间」作为卫星钟差的符号约定，时刻须先对齐到该广播星历采用的时间系统。

```math
\tau_0=\frac{P}{c},\qquad \tilde t_s=t_r-\tau_0,\qquad t_s\simeq \tilde t_s-\delta t_{\mathrm{sv}}
```

其中 $`P`$ 是以米表示的输入伪距，$`c`$ 是光速，$`t_r`$ 是接收历元。对 GPS 类广播电文，可按下列步骤从近似发射时刻算到卫星位置。

1. 选取对应卫星、健康状态可用且在适用时段内的星历记录。将周号和周内秒恢复成同一时间轴，避免跨周时误用另一条记录。
2. 用 TOC 计算下式的钟差多项式。需要单独处理的相对论项按所用星座和产品定义加入。群延迟或信号偏差按观测码改正，需要与产品已含的项对照。
3. 用修正后的发射时刻求相对 TOE 的轨道传播时间。GPS、Galileo 等 Kepler 型记录按其规范求平近点角、解 Kepler 方程，再应用对纬度幅角、轨道半径和倾角的谐波改正，最后得到发射时刻的地固坐标。GLONASS 使用状态矢量传播，BDS GEO 也有专门的坐标变换。
4. 求接收机与卫星的几何距离时，将卫星坐标转到接收时刻对应的地固框架，或在距离模型中施加等价的地球自转改正。两种写法选其一。[ESA Navipedia 对广播轨道计算的说明](https://gssc.esa.int/navipedia/index.php/GPS_and_Galileo_Satellite_Coordinates_Computation)

```math
\Delta t_c=\tilde t_s-t_{\mathrm{oc}},\qquad \delta t_{\mathrm{poly}}=a_{f0}+a_{f1}\Delta t_c+a_{f2}\Delta t_c^2,\qquad \Delta t_e=t_s-t_{\mathrm{oe}}
```

原笔记中将卫星钟差加到 TOE 后再与近似发射时刻相减，与上面先减钟差再减 TOE 的轨道时间差写法一致。排查时间问题时建议分别打印接收历元、TOC、TOE、近似发射时刻、卫星钟差和最终传播时间。旧代码里的 GLONASS 闰秒差值对应具体实现使用的时间系统，迁移时按新的接收时钟与星历时标重新核对。

### 天线参考点和潮汐

| 改正 | 参考关系 | 实验中需要核对 |
| --- | --- | --- |
| 卫星 PCO | 卫星质心 COM 到该频段平均相位中心 APC 的偏移矢量 | ANTEX 校准、卫星姿态、轨道产品参考点，以及 PCO 是否已在几何距离中计入 |
| 接收机 PCO | 天线参考点 ARP 到该频段平均相位中心的偏移矢量 | 天线及天线罩型号、天线高和本地 North/East/Up 轴向 |
| PCV | 相对于平均相位中心、随信号入射方向变化的相位改正 | 卫星端的天底角，接收机端的天顶角及方位角，`NOAZI` 与方位格网，以及毫米到米的换算 |
| 固体潮、海潮负荷、极潮 | 测站随时间发生的位移 | 参考框架、潮汐约定、海潮负荷系数与所用地球定向参数 |

按卫星质心和频段相位中心表达时，设 $`\boldsymbol p_f`$ 为由卫星天线坐标系转到 ECEF 的该频段 PCO。若轨道产品已经在无电离层相位中心 IF APC 上，先移除对应的 $`\boldsymbol p_{\mathrm{IF}}`$，再加目标频段 PCO。用于 HAS 与 SP3 比较时，可选择任一共同参考点并对两边统一转换。实际产品采用的参考点需查看说明或配置。PCV 随视线方向变化，仍应按所用观测模型处理。[IGS ANTEX 规范](https://files.igs.org/pub/data/format/antex14.txt) · [IERS Conventions 第 7 章](https://iers-conventions.obspm.fr/content/chapter7/icc7.pdf)

```math
\boldsymbol r_{\mathrm{APC},f}=\boldsymbol r_{\mathrm{COM}}+\boldsymbol p_f,\qquad \boldsymbol r_{\mathrm{APC},f}=\boldsymbol r_{\mathrm{APC},\mathrm{IF}}-\boldsymbol p_{\mathrm{IF}}+\boldsymbol p_f
```

OneNote 里的两个实现可用来排查重复改正。YorkUPPP 的记录把 PCO 体现在分频率几何距离中，再处理 PCV。Jaqen 的记录把相应投影纳入 `satellitePhaseCenterProjection`。对照两套程序时，可固定同一历元、卫星、频率和产品，比较进入观测方程的最终距离改正。

## GPS 广播轨道的逐步计算

用传输时刻选本卫星的星历记录。`TOC` 是卫星钟多项式的参考时刻，`TOE` 是轨道参考时刻，记录末尾的发播时间不能代替二者。跨 GPS 周时先统一周数，再按接口规范将差值归入规定范围。对 GPS LNAV，若 A 为轨道半长轴、e 为偏心率，先求修正平均运动与平近点角，再迭代求偏近点角。

```math
\begin{aligned}
n &= \sqrt{\mu/A^3}+\Delta n, \\ M &= M_0+n(t_s-t_{\mathrm{oe}}), \\ E-e\sin E &= M .
\end{aligned}
```

由偏近点角求真近点角，用广播谐波项改正纬度幅角、轨道半径和倾角，再按升交点经度旋转到 ECEF。最后按接收时刻统一坐标并应用信号对应的钟差、群延迟和天线项。GLONASS 导航记录给状态向量，应走位置速度的传播流程。最小回归样本应同时覆盖周边界、IODE 切换和一个频段换基准的例子。

## OneNote 来源

- **PPP equations** → 「广播星历计算卫星位置」「PCO and PCV」「HW phase 3」
- **EU project** → 「Nav reader」
