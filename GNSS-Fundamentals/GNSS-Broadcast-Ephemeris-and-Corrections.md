# 广播星历与观测改正

[GNSS 定位基础](GNSS-Fundamentals#user-content-sidebar-gnss-fundamentals) · [多星座信号与 RINEX](GNSS-Signals-and-RINEX) · 2026-12-17 修订

**从一条伪距观测算到 PPP 残差，需要先回答三个问题。** 卫星在什么时刻发射信号？轨道坐标指向卫星质心还是天线相位中心？测站坐标表示参考位置还是观测瞬间的位置？这三个问题分别决定了时间差、天线偏移和测站位移该在哪里计入。

[发射时刻](#发射时刻) · [广播轨道](#广播轨道) · [地球自转](#地球自转) · [G06 算例](#g06-算例) · [天线改正](#天线改正) · [ANTEX](#antex) · [HAS 与精密轨道](#has-与精密轨道) · [潮汐位移](#潮汐位移) · [程序核对](#程序核对) · [参考资料](#参考资料)

### 全文约定

| 量 | 本文采用的定义 |
|---|---|
| 卫星钟差 $`\delta t_s`$ | 卫星钟读数减系统时间，单位 s。钟快为正 |
| 接收机钟差 $`\delta t_r`$ | 接收机钟读数减系统时间，单位 s。与伪距使用同一钟改正约定 |
| 视线单位向量 $`\boldsymbol u`$ | 从接收机指向卫星。两端坐标须已表达在同一套地固坐标轴下 |
| 距离改正 $`\Delta\rho`$ | 加在计算值 $`h`$ 上，残差为 $`v=y-h`$。若改在观测值上处理，符号相反 |
| 单位 | 位置和距离用 m，时间用 s，角度计算用 rad。ANTEX 1.4 中的偏移与相位变化先由 mm 转为 m |

## 发射时刻

### 四个容易混用的时刻

以 RINEX 3.05 的 GPS LNAV 导航记录为例。下表行号从每颗卫星的记录首行开始计数，不含文件头。

| 名称 | 文件位置 | 使用方式 |
|---|---|---|
| TOC，$`t_{\mathrm{oc}}`$ | 第 1 行的年月日时分秒 | 卫星钟多项式的参考时刻 |
| TOE，$`t_{\mathrm{oe}}`$ | 第 4 行首个数值，周号在第 6 行第 3 个数值 | 轨道参数的参考时刻。与周号合用以恢复完整时间 |
| 电文发播时刻 $`t_{\mathrm{msg}}`$ | 第 8 行首个数值 | 辅助判断该组导航数据何时发播。实时回放还要检查接收及解码时刻 |
| 当前信号的系统发射时刻 $`t_s`$ | 由 OBS 和卫星钟模型求得 | 在该时刻计算卫星坐标和钟差，逐历元、逐卫星求解 |

TOC 与 TOE 有时数值相同，程序仍应分开保存。一条星历可以服务多个观测历元，每次观测都有自己的 $`t_s`$。同一历元的不同卫星也有不同的 $`t_s`$。

### 为什么要从伪距中扣除卫星钟的影响

记 $`T_r`$ 为与伪距配套的接收机时间标签，$`t_r`$ 为系统接收时刻，$`T_s`$ 为从伪距反推的卫星钟读数。先忽略残余硬件延迟、噪声和多路径。若两端时钟分别满足

```math
T_r=t_r+\delta t_r,\qquad T_s=t_s+\delta t_s,
```

由 $`P\simeq c(T_r-T_s)`$ 得

```math
\boxed{T_s=T_r-\frac{P}{c}},\qquad
\boxed{t_s=T_s-\delta t_s(t_s)}.
```

卫星钟慢时 $`\delta t_s\lt 0`$，换算到系统时后反而要把时间向前推进。若接收机已对历元和伪距同步做过钟改正，两者可直接配套使用。只改历元、保留原始伪距会破坏这个关系。读文件时检查 `RCV CLOCK OFFS APPL` 和接收机钟偏记录。

![G06 的卫星钟读数、系统发射时刻与接收时刻](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/GNSS-Fundamentals/assets/gnss-broadcast-ephemeris-and-corrections/transmit-time.svg)

*图 1　G06 的卫星钟读数、系统发射时刻与接收时刻。*

**两个时间差的用途不同。** $`P/c`$ 把接收机钟读数联系到卫星钟读数，含钟差和传播延迟。用于地球自转的传播时间通常由 $`\rho/c`$ 估算，其中 $`\rho`$ 是几何距离。即使使用无电离层组合，钟差也仍然存在。

### YorkUPPP 笔记中的七步

笔记使用 `ionofreePseudoRangeMeasurement[PRNnum]`。若两频伪距已按相同历元、相同系统和一致的码偏差基准准备，可取

```math
P_{\mathrm{IF}}=\alpha P_1+\beta P_2,\quad
\alpha=\frac{f_1^2}{f_1^2-f_2^2},\quad
\beta=-\frac{f_2^2}{f_1^2-f_2^2}.
```

这一步用 IF 码估计发射时刻，后续仍可以逐频建立非组合 PPP 方程。若只有单频码，可在处理对应的 TGD、BGD 或码偏差后，选用可靠伪距反推发射时刻。

| 步骤 | 截图变量 | 对应的计算与含义 |
|---|---|---|
| 1 | `flightTime_` | $`P_{\mathrm{IF}}/c`$，单位 s |
| 2 | `timeOfTransmission` | $`T_s=T_r-P_{\mathrm{IF}}/c`$，此时尚带有卫星钟差 |
| 3 | `Diff` | 初次以 $`T_s-t_{\mathrm{oc}}`$ 计算钟模型自变量，先对齐时标 |
| 4 | `dts` | 截图中的三项多项式。另查相对论项是否在其他函数加入 |
| 5 | `t_temp` | 暂存 $`t_{\mathrm{oe}}+\mathrm{dts}`$，便于下一步做差 |
| 6 | `t_` | $`T_s-(t_{\mathrm{oe}}+\mathrm{dts})=(T_s-\mathrm{dts})-t_{\mathrm{oe}}`$ |
| 7 | 轨道计算 | 用轨道时间差传播卫星位置。这里的 `t_` 不是绝对发射时刻 |

第 5 步只是代数重排，不应改写星历中原始的 TOE。看代码时可同时打印 `T_s`、`dts`、`t_s`、`TOC` 和 `TOE`。若卫星钟差已用于求 $`t_s`$，观测方程仍须保留 $`-c\delta t_s`$。前者决定卫星在哪里，后者解释伪距和相位中的钟偏。

### 选星历与处理跨周

1. 用 $`T_s`$ 初选该卫星的有效记录，检查卫星健康状态、信号与电文类型、拟合区间和可用时间。做实时回放时，不能仅因某条记录的 TOE 更近就使用尚未收到的电文。
2. 用完整周号与周内秒恢复时间，先排除过期记录。GPS LNAV 的相关周内秒差若大于 302400 s，则减 604800 s，若小于 −302400 s，则加 604800 s。例如上周 604790 s 到本周 10 s 相差 **+20 s**。已用完整时间算出正确短差时，无需再次调周。
3. 求得 $`t_s`$ 后复核有效期。若使用 HAS 等改正，逐星核对参考 IOD。更换广播星历时同步检查改正是否仍然匹配。

## 广播轨道

以下推导针对 **GPS LNAV**。GPS 的参数、时间系统和常数只在这套示例中使用。RINEX 已将相关角参数写成弧度或弧度每秒，从原始电文解码时则要留意半周单位。

### 钟差和偏近点角一起求

卫星钟多项式用 $`\Delta t_c=t_s-t_{\mathrm{oc}}`$，轨道传播用 $`t_k=t_s-t_{\mathrm{oe}}`$。令 $`A=(\sqrt A)^2`$，广播字段 $`\sqrt A`$ 的单位为 $`\sqrt{\mathrm m}`$。

```math
\begin{aligned}
\delta t_{\mathrm{poly}}&=a_{f0}+a_{f1}\Delta t_c+a_{f2}\Delta t_c^2,\\ n_0&=\sqrt{\mu/A^3},\qquad n=n_0+\Delta n,\\ M_k&=M_0+nt_k,\qquad E_k-e\sin E_k=M_k.
\end{aligned}
```

用 $`E^{(0)}=M_k`$ 开始牛顿迭代。内层求偏近点角，外层用更新后的卫星钟差修正发射时刻。

```math
E^{(j+1)}=E^{(j)}-\frac{E^{(j)}-e\sin E^{(j)}-M_k}{1-e\cos E^{(j)}}.
```

GPS LNAV 的轨道偏心率相对论改正和本例的 IF 钟为

```math
\Delta t_{\mathrm{rel}}=F e\sqrt A\sin E_k,\qquad
\delta t_s=\delta t_{\mathrm{poly}}+\Delta t_{\mathrm{rel}}.
```

取 $`c=299792458\ \mathrm{m/s}`$，$`\mu=3.986005\times10^{14}\ \mathrm{m^3/s^2}`$，$`\omega_e=7.2921151467\times10^{-5}\ \mathrm{rad/s}`$，$`F=-4.442807633\times10^{-10}\ \mathrm{s}/\sqrt{\mathrm m}`$。

```text
T_sv = T_rx - P_IF / c
t = T_sv
重复至收敛或达到迭代上限
    dt_c = time_diff(t, TOC)
    t_k  = time_diff(t, TOE)
    E    = solve_kepler(M0 + n * t_k, e)
    dts  = af0 + af1 * dt_c + af2 * dt_c^2 + F * e * sqrtA * sin(E)
    t_new = T_sv - dts
    比较 t_new 与 t，再令 t = t_new
使用最终 t 重算轨道。未收敛时返回失败标志。
```

每次从固定的 `T_sv` 减去新钟差。若写成 `t = t - dts`，迭代会反复扣除整项钟差。上述 IF 钟不含针对某一具体码的群延迟。若接入外部钟差或改正服务，按该服务的定义替换相应步骤。

### 从轨道平面转到地固坐标

**第一步，求真近点角和未改正的纬度幅角。** 使用 `atan2(y,x)` 保留象限，$`\omega`$ 是近地点幅角。

```math
\nu_k=\mathrm{atan2}\!\left(\sqrt{1-e^2}\sin E_k,\cos E_k-e\right),
\qquad \phi_k=\nu_k+\omega.
```

**第二步，对纬度幅角、半径和倾角作二倍角改正。** 三个谐波项都用同一个未改正的 $`\phi_k`$。

```math
\begin{aligned}
u_k&=\phi_k+C_{us}\sin 2\phi_k+C_{uc}\cos 2\phi_k,\\ r_k&=A(1-e\cos E_k)+C_{rs}\sin 2\phi_k+C_{rc}\cos 2\phi_k,\\ i_k&=i_0+\dot i\,t_k+C_{is}\sin 2\phi_k+C_{ic}\cos 2\phi_k.
\end{aligned}
```

**第三步，求轨道平面坐标和升交点经度。** 末项中的 $`t_{\mathrm{oe,SOW}}`$ 是 TOE 的 GPS 周内秒，不能代入自某个纪元起累计的总秒数。

```math
\begin{aligned}
x'_k&=r_k\cos u_k,\qquad y'_k=r_k\sin u_k,\\ \Omega_k&=\Omega_0+(\dot\Omega-\omega_e)t_k-\omega_e t_{\mathrm{oe,SOW}}.
\end{aligned}
```

**第四步，得到发射时刻的 ECEF 坐标。**

```math
\begin{aligned}
X_s&=x'_k\cos\Omega_k-y'_k\cos i_k\sin\Omega_k,\\ Y_s&=x'_k\sin\Omega_k+y'_k\cos i_k\cos\Omega_k,\\ Z_s&=y'_k\sin i_k.
\end{aligned}
```

这里的地球自转项把轨道位置表示在**发射时刻**的地固坐标系中。下一节还要处理信号从卫星飞到接收机期间坐标轴的转动。

### 其他星座的分支

| 系统或轨道 | 计算时要改什么 |
|---|---|
| Galileo | Kepler 传播流程相近。采用 Galileo 常数、GST 和对应电文的数据源标志。I/NAV 与 F/NAV 的钟参考组合分别涉及 E1/E5b 与 E1/E5a |
| 北斗 MEO、IGSO | 按对应 BDS ICD 选择 BDT、常数和广播参数。注意传统电文与现代电文的参数化区别 |
| 北斗 GEO | 按适用电文使用 GEO 专用升交点处理和坐标旋转。轨道类型应按历元查卫星元数据，尤其是 2026 年换号前后 |
| GLONASS 传统 FDMA | RINEX 3.05 的首行历元为 UTC，星历提供位置、速度和日月摄动加速度。由状态向量数值积分，不能套用 GPS 的 Kepler 流程 |

GLONASS 首行已按 $`-\tau_n`$ 和 $`+\gamma_n`$ 存储钟偏与相对频偏。若把读入的两个数记作 $`b_0,b_1`$，钟模型可写为 $`b_0+b_1(t-t_b)`$。不要再对 $`b_0`$ 取负，也不要重复套用 GPS 的偏心率相对论项。积分前将 km、km/s、km/s² 统一换到所用单位。笔记中的 `−leapseconds` 只适用于当时 GPST 与 UTC 混用的差值。若时间库已完成时标转换，此处不能再扣一次。

## 地球自转

记 $`\boldsymbol r_s^{(s)}`$ 为发射瞬间的位置，用发射时刻的地固轴表示。为便于与接收机坐标相减，把**同一位置**转到接收时刻的地固轴。这里固定使用下列被动旋转矩阵。

```math
R_3(\theta)=
\begin{bmatrix}
\cos\theta&\sin\theta&0\\ -\sin\theta&\cos\theta&0\\ 0&0&1
\end{bmatrix},\qquad
\boldsymbol r_s^{(r)}=R_3(\omega_e\tau)\boldsymbol r_s^{(s)}.
```

从两端坐标直接相减得到 $`\rho_0`$。以 $`\tau_0=\rho_0/c`$ 为初值，每次从原始的发射时刻坐标重新旋转，直到距离收敛。

```math
\rho_{j+1}=\left\|R_3(\omega_e\rho_j/c)\boldsymbol r_s^{(s)}-\boldsymbol r_r\right\|.
```

若程序采用未旋转的坐标和一阶距离项，则在本文的约定下

```math
\Delta\rho_{\mathrm{Sag}}\simeq\frac{\omega_e}{c}(X_sY_r-Y_sX_r),\qquad
\rho\simeq\rho_0+\Delta\rho_{\mathrm{Sag}}.
```

**矩阵旋转与一阶距离项二选一。** 可以同时计算两者用于单元测试，不能同时加进观测方程。若卫星 PCO 先在发射时刻转到 ECEF，也要随卫星位置一起转到接收时刻的坐标轴。

## G06 算例

广播参数来自 [RINEX 3.05 附录 A7 的 G06 记录](https://files.igs.org/pub/data/format/rinex305.pdf#page=70)。测站、接收时刻和伪距为教学设定。取接收机钟差为零，忽略大气、天线、潮汐与噪声，按同一模型反算伪距并取至毫米。此例检验公式和符号是否自洽，不代表真实定位精度。

| 输入 | 数值 |
|---|---|
| GPS 周 / IODE | 1025 / 91 |
| TOC / TOE / 电文发播时刻 | 409904 / 409904 / 406800 s |
| 接收时刻 $`T_r`$ | 410000.000000 s |
| 测站 ECEF | (840713.717, −4536085.300, 4389811.440) m |
| 输入 IF 伪距 | 20632587.719 m |

| 核对位置 | 复算结果 |
|---|---:|
| $`P_{\mathrm{IF}}/c`$ | 68.822905 ms |
| 卫星钟读数 $`T_s`$ | 409999.931177095 s |
| 钟多项式 / 相对论项 | −839.702980 µs / −2.529433 ns |
| 卫星钟差 $`\delta t_s`$ | −839.705510 µs |
| 系统发射时刻 $`t_s`$ | 409999.932016801 s |
| $`t_k`$ | 95.932016801 s |
| 平近点角 / 偏近点角 | 0.176084632 / 0.177189347 rad |
| 发射时刻地固轴下的卫星坐标 (m) | (−4186211.618, −18380475.247, 18476741.829) |
| 接收时刻地固轴下的卫星坐标 (m) | (−4186302.738, −18380454.494, 18476741.829) |
| 旋转前 / 后的距离 | 20380841.962859 / 20380850.340474 m |
| 完整旋转 / 一阶距离项 | +8.377614 / +8.377565 m |
| 几何传播时间 $`\rho/c`$ | 67.983199 ms |

将结果代回 $`P_{\mathrm{IF}}-(\rho-c\delta t_s)`$，得到约 **−0.244 mm**。这点差值来自输入伪距的毫米取整。若程序相差约 8.38 m，先检查地球自转项是否漏算或重复计算。若发射时刻与表中相差约 1.68 ms，先检查是否反用了卫星钟差的符号。

**复算**　用 Python 3.8 或更高版本运行 [check_ephemeris.py](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/GNSS-Fundamentals/scripts/gnss-broadcast-ephemeris-and-corrections/check_ephemeris.py)。脚本只依赖标准库，输出本节中间量，并检查跨周、地球自转、IF 参考点转换和潮汐投影。

## 天线改正

### 从哪个点量到哪个点

| 名称 | 卫星端 | 接收机端 |
|---|---|---|
| 参考点 | COM，卫星质心。以下假定精密轨道以此为参考 | ARP，天线机械参考点。它与地面测站标志之间还可能有天线高和水平偏心 |
| 平均相位中心 APC | 随频段和卫星天线而变 | 随频段、天线型号和天线罩组合而变 |
| PCO，Phase Center Offset | 从 COM 指向该频段平均 APC 的三维偏移 | 从 ARP 指向该频段平均 APC 的三维偏移 |
| PCV，Phase Center Variation | 相对平均 APC 的方向相关相位距离项，常按天底角查表 | 相对平均 APC 的方向相关相位距离项，常按天顶角和方位角查表 |

![卫星与接收机的 PCO、查表角度和视线方向](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/GNSS-Fundamentals/assets/gnss-broadcast-ephemeris-and-corrections/antenna-geometry.svg)

*图 2　卫星与接收机的 PCO、查表角度和视线方向。*

**PCO 是向量，PCV 是给定方向上的标量。** 例如一个天线的平均相位中心比 ARP 高 80 mm，这个偏移需要随视线方向投影。另一个 2 mm 的 PCV 表值已经代表该方向上的距离项，不能再乘一次高度角的正弦。

### 两种等价的计算方式

先把卫星天线坐标系中的 PCO 用发射时刻卫星姿态旋转到 ECEF，再按需要转到接收时刻的地固轴。接收机 PCO 根据安装方向和当地坐标系旋转。记结果为 $`\boldsymbol p_{s,f},\boldsymbol p_{r,f}`$，两者都用 m。令

```math
\boldsymbol u=\frac{\boldsymbol r_{s,\mathrm{COM}}-\boldsymbol r_{r,\mathrm{ARP}}}
{\|\boldsymbol r_{s,\mathrm{COM}}-\boldsymbol r_{r,\mathrm{ARP}}\|}.
```

**做法 A，移动坐标。** 对每个频率单独计算 APC 到 APC 的距离，再把两端的 PCV 加入相位模型。以下 $`V`$ 取 ANTEX 对应的模型距离符号。

```math
\begin{aligned}
\rho_f&=\|(\boldsymbol r_{s,\mathrm{COM}}+\boldsymbol p_{s,f})
       -(\boldsymbol r_{r,\mathrm{ARP}}+\boldsymbol p_{r,f})\|,\\ h_{\Phi,f}^{\mathrm{geom+ant}}&=\rho_f+V_{s,f}+V_{r,f}.
\end{aligned}
```

**做法 B，保持参考点坐标并改正距离。** 以 COM 到 ARP 的距离为基准，作一阶展开。

```math
\boxed{\Delta\rho_{\mathrm{ant},f}\simeq
\boldsymbol u^{\mathsf T}(\boldsymbol p_{s,f}-\boldsymbol p_{r,f})+V_{s,f}+V_{r,f}}.
```

卫星沿 $`\boldsymbol u`$ 移动时距离变长，接收机沿 $`\boldsymbol u`$ 移动时距离变短。若两端位移恰好相同，PCO 对距离的净贡献应为零。若卫星坐标已经位于某个 APC，上式中的卫星偏移要换成**目标 APC 减当前参考点**的差向量。

> 上述 PCV 公式针对载波相位。码观测与相位观测的天线响应可能不同。若程序为二者共用一套近似几何改正，应说明近似和产品约定，不能把相位 PCV 表直接解释为已校准的码延迟。

## ANTEX

### 从文件定位到正确的校准记录

截图对应传统 ANTEX 1.4。先读 `ANTEX VERSION / SYST`，再按版本解析。旧式 `mmmmm_wwww.atx` 文件名里的 `wwww` 表示模型文件更新的 GPS 周，不能替代每条天线记录的生效日期。计算时还要核对轨道、钟差、参考框架和天线模型版本是否匹配。

| 1.4 字段 | 应读取的内容 | 常见错误 |
|---|---|---|
| `PCV TYPE / REFANT` | 绝对或相对校准类型，相对校准还要识别参考天线 | 把相对模型与绝对模型直接混用 |
| `TYPE / SERIAL NO` | 卫星端核对卫星标识及 SVN，接收机端核对型号、天线罩及必要的序列号 | 只按 PRN 缓存永久记录，或忽略天线罩 |
| `VALID FROM / UNTIL` | 校准记录的适用时间 | 沿用已换号或失效的卫星记录 |
| `START OF FREQUENCY` | 系统和频段，例如 `G01` | 把频段标记当作卫星号 |
| `NORTH / EAST / UP` | 接收机是北、东、上，卫星是星固 X、Y、Z，单位 mm | 直接当 ECEF，或把 NEU 直接传入 ENU 矩阵 |
| `DAZI` | 方位角格网步长，单位 °。为 0 时使用无方位角依赖的模式 | 将 0 当作真实方位角 |
| `ZEN1 / ZEN2 / DZEN` | 起始角、终止角和步长，单位 ° | 将接收机高度角直接当作天顶角 |
| `NOAZI` | 一维、与方位无关的 PCV 序列，单位 mm | 把 PCV 表值加入三维 PCO，或与二维格网重复相加 |

**版本提醒**　[ANTEX 2.0](https://files.igs.org/pub/data/format/antex20.pdf) 调整了天线记录和方向格网的表达，取消了 1.x 中冗余的 `NOAZI` 行。不要用“是否找到 `NOAZI`”判断 2.0 文件的校准是否有效。截图中的 `DENT`、`DANTS_first` 等名称属于具体程序的内部变量。

### 频段键与 RINEX 观测码

下表给出常用的 ANTEX 频段标识。具体文件可能只提供部分频段的校准。相同中心频率下的不同跟踪属性常共用一个天线标识，码偏差和相位偏差仍需按完整信号码匹配。

| 系统 | ANTEX 频段标识 → 信号 |
|---|---|
| GPS | `G01` → L1，`G02` → L2，`G05` → L5 |
| GLONASS | `R01` → G1，`R02` → G2 |
| Galileo | `E01` → E1，`E05` → E5a，`E07` → E5b，`E08` → E5 全带，`E06` → E6 |
| 北斗 | `C02` → B1I，`C01` → B1C，`C05` → B2a，`C07` → B2I/B2b，`C06` → B3I |
| QZSS | `J01` → L1，`J02` → L2，`J05` → L5，`J06` → L6 |
| SBAS | `S01` → L1，`S05` → L5 |

例如，观测记录 `C06 L1P` 中的 `C06` 是卫星号，`L1P` 是北斗 B1C 导频相位。查天线时先按观测历元确定 `C06` 对应的航天器，再进入该卫星的 **`C01` 频段块**。误用 `C06` 频段块就会查到 B3 频段。参见[北斗换号与 SVN](GNSS-Signals-and-RINEX#北斗换号)。

### PCV 怎样插值

1. **方向**。对按当地天顶安装的接收机，天顶角 $`z=90^\circ-\mathrm{El}`$。卫星端从卫星看向接收机，使用卫星天线轴与该方向的夹角。天线轴指向地心时就是天底角 $`\eta`$。车辆、无人机或姿态偏转的卫星应先转到实际天线坐标系。
2. **一维格网**。若天顶角为 32°，`NOAZI` 在 30° 和 35° 处分别为 1.2、2.2 mm，则 $`V=1.2+(32-30)(2.2-1.2)/5=1.6`$ mm。这里的数字是插值例子。
3. **二维格网**。有方位角依赖模型时，按方位角和离轴角做双线性插值，处理 0°/360° 接缝。超出角度范围、缺少频段或查不到天线罩时，返回标志并记录回退方案，不静默套用另一频率。

## HAS 与精密轨道

### 先应用广播改正，再转换参考点

根据 [Galileo HAS SIS ICD 1.0 第 7 章](https://www.gsc-europa.eu/sites/default/files/sites/all/files/Galileo_HAS_SIS_ICD_v1.0.pdf#page=41)，HAS 改正后的轨道指向**参考导航电文所用钟模型对应的双频 IF APC**。以该版 MT1 中的 GPS LNAV 和 Galileo I/NAV 为例，分别使用 L1/L2 和 E1/E5b。即使用户要做 Galileo E1/E5a 定位，也必须先按 **E1/E5b** 移除输入轨道的 IF 偏移。

| 输入 | 首先核实 | 目标为逐频 APC 时的操作 |
|---|---|---|
| HAS 的 DR、DIT、DCT | 导航电文类型、参考 IOD、掩码、有效期、单位和 NTW 轴 | 先对匹配的广播轨道施加改正，得到 IF APC |
| 已应用 HAS 的轨道 | 确认程序是否已经转换过参考点 | 若仍在 IF APC，减去原 IF PCO，再加目标频段 PCO |
| IGS 精密 SP3 轨道 | 产品说明、坐标框架和单位。常用 IGS 精密轨道以 COM 为参考 | COM 坐标加目标频段 PCO。SP3 的位置字段通常为 km，注意读取器是否已换算 |
| CNES 等实时流 | 核对具体挂载点及产品声明的 COM/APC、钟基准和改正方向 | 笔记中的 CNES 处理以 COM 为前提，不能将这一前提推广到全部流 |

令 $`\boldsymbol x,\boldsymbol v`$ 为配套广播星历给出的 ECEF 位置与速度。按 HAS 定义构造 NTW 基向量和改正后位置。

```math
\begin{aligned}
\boldsymbol e_T&=\boldsymbol v/\|\boldsymbol v\|,\qquad
\boldsymbol e_W=(\boldsymbol x\times\boldsymbol v)/\|\boldsymbol x\times\boldsymbol v\|,\\ \boldsymbol e_N&=\boldsymbol e_T\times\boldsymbol e_W,\\ \boldsymbol x_{\mathrm{HAS,IF}}
&=\boldsymbol x+
[\,\boldsymbol e_N\ \boldsymbol e_T\ \boldsymbol e_W\,]
\begin{bmatrix}\mathrm{DR}\\\mathrm{DIT}\\\mathrm{DCT}\end{bmatrix}.
\end{aligned}
```

这里的 N 由 T 与 W 叉乘得到，不要在偏心轨道上直接把 N 替换为归一化位置向量。HAS 的轨道改正取加号，其他 SSR 流需按各自接口核对。

HAS 钟改正以米表示时先除以 $`c`$。按同一 ICD 的式 23–25，$`\delta C=\mathrm{DCM}\times\mathrm{DCC}`$ 为已解码、已定标的钟改正，$`\mathrm{CB}_j`$ 是目标信号的码偏差。

```math
\delta t_{\mathrm{HAS}}=\delta t_{\mathrm{poly}}+\Delta t_{\mathrm{rel}}+
\frac{\delta C}{c},\qquad
\widetilde P_j=P_j+\mathrm{CB}_j.
```

该 ICD 的相对论项采用 $`-2\boldsymbol x^{\mathsf T}\boldsymbol v/c^2`$。若广播钟函数已经含相对论项，应先明确返回值的组成。若上游已乘 DCM 或已加码偏差，下游不能再做一次。同一信号的 TGD、BGD、OSB 和 HAS CB 应按基准关系选择，不能逐项机械叠加。

### 从 IF APC 到逐频 APC

用**输入产品**参考频率的 $`\alpha,\beta`$ 组合 PCO。以下各向量必须使用相同姿态、坐标轴、单位和历元。

```math
\begin{aligned}
\boldsymbol p_{\mathrm{IF}}&=\alpha\boldsymbol p_1+\beta\boldsymbol p_2,\\ \boldsymbol r_{\mathrm{COM}}&=\boldsymbol r_{\mathrm{HAS,IF}}-\boldsymbol p_{\mathrm{IF}},\\ \boldsymbol r_{\mathrm{APC},f}&=\boldsymbol r_{\mathrm{HAS,IF}}+
\underbrace{(\boldsymbol p_f-\boldsymbol p_{\mathrm{IF}})}_{\text{由当前参考点移至目标频段}}.
\end{aligned}
```

若输入为 COM，直接用 $`\boldsymbol r_{\mathrm{APC},f}=\boldsymbol r_{\mathrm{COM}}+\boldsymbol p_f`$。若程序只存储沿视线的 `sat_ant_cor_IF` 标量，就在距离域进行差分。只有三维 PCO 才能直接与 ECEF 位置相加减。

![HAS 与 COM 精密轨道如何转换到 L1 APC](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/GNSS-Fundamentals/assets/gnss-broadcast-ephemeris-and-corrections/has-reference.svg)

*图 3　HAS 与 COM 精密轨道如何转换到 L1 APC。*

### 一个可以手算的符号检查

假设 GPS L1/L2 的卫星 PCO 在 $`\boldsymbol u`$ 上投影为 $`q_1=-1.200`$ m、$`q_2=-1.300`$ m。演示用的是投影值，不是某颗卫星 ANTEX 文件的 Z 分量。

| 项目 | 算法 | 结果 |
|---|---|---:|
| IF 系数 | $`\alpha,\beta`$ | 2.545728，−1.545728 |
| COM → IF APC | $`q_{\mathrm{IF}}=\alpha q_1+\beta q_2`$ | −1.045427 m |
| IF APC → COM | $`-q_{\mathrm{IF}}`$ | +1.045427 m |
| IF APC → L1 APC | $`q_1-q_{\mathrm{IF}}`$ | −0.154573 m |
| IF APC → L2 APC | $`q_2-q_{\mathrm{IF}}`$ | −0.254573 m |

再设接收机 L1 PCO 投影为 +0.080 m，卫星和接收机的 PCV 分别为 +0.002 m、−0.001 m。以 HAS 的 IF APC 到接收机 ARP 的距离为起点，L1 相位模型需要增加的总天线项为

```math
-0.154573-0.080+0.002-0.001=\boxed{-0.233573\ \mathrm m}.
```

若漏掉移除 IF 偏移这一步，模型距离会多减 1.045427 m。还可以检查 $`\alpha(q_1-q_{\mathrm{IF}})+\beta(q_2-q_{\mathrm{IF}})=0`$。这是验证分频改正能否组合回原 IF 参考点的简单办法。

### SISRE 和非组合 PPP 为什么做法不同

- **比较轨道或计算 SISRE**。先在同一时刻、同一参考框架和同一卫星参考点上比较。例如保留 HAS 的 IF APC，把精密 COM 轨道加上同一 IF PCO。也可把 HAS 移回 COM 后比较。计算包含钟差的 SISRE 还需统一时标、钟差基准、信号偏差和公共钟偏处理。PCV 依赖视线，不应固化为一条全局卫星轨道改正。
- **非组合 PPP**。每个频率各自建模。可以像笔记中的 YorkUPPP 一样先恢复 COM，再分别构造 `geometricRange_L1` 和 `geometricRange_L2`。若始终保留 IF APC 坐标，使用对应的差分 PCO 即可。

## 潮汐位移

### 测站坐标随时间变化

对固定地面站，先将基准坐标按速度、参考历元和必要的坐标间断传播到观测日期，再计算观测时刻的潮汐位移。下表列出 [IERS Conventions 第 7 章](https://iers-conventions.obspm.fr/chapter7.php) 中与笔记相关的四项。

| 分量 | 物理来源与时间特征 | 实现时检查 |
|---|---|---|
| 固体地球潮 SET | 日月引潮力引起固体地球形变，垂向可达分米级 | 日月位置、时间尺度、地球定向参数以及永久潮约定 |
| 海潮负荷 OTL | 海水质量重新分布使地壳受载，具有显著日周与半日周变化。沿海部分站点的垂向可超过 10 cm | 本站负荷系数、潮汐模型、振幅和相位单位。不能用邻站或当地潮位直接替代 |
| 固体地球极潮 | 极移引起离心势改变，常见约 430 天的 Chandler 分量与周年分量 | 使用历元对应的极移 $`x_p,y_p`$ 与选定版本的参考极模型，不用两个固定周期替代 EOP |
| 海洋极潮负荷 | 极移引起海洋质量分布变化，继而加载地壳 | 采用配套格网和极移参数，核对软件是否已经合并到极潮输出 |

**海潮负荷的轴向。** 常见 [BLQ 文件](https://barre.oso.chalmers.se/loading/example_blq.html) 前三行是径向、西向、南向的振幅，后三行是对应相位滞后，常用 11 个分潮。应先按所选潮汐程序合成带符号的瞬时位移。若该输出为局地上、西、南，则 $`E=-W,\ N=-S,\ U=U_{\mathrm{out}}`$。若程序采用地心径向，按其定义构造局部基。已输出 ECEF 的例程无需再交换分量。

**极潮版本。** IERS 第 7 章的更新稿已用长期参考极（secular pole）替代旧版平均极模型。复现实验时应记录所用章节版本、软件例程和 EOP 来源。对永久潮的处理也要与参考框架保持一致。

### 位移怎样进入距离模型

把各项位移统一成 ECEF 后，令 $`\boldsymbol r_{\mathrm{ref}}(t)`$ 为不含上述周期位移的测站参考位置，$`\boldsymbol d_{\mathrm{ecc}}`$ 为测站标志到 ARP 的偏心向量。

```math
\begin{aligned}
\Delta\boldsymbol r_{\mathrm{site}}
 &=\Delta\boldsymbol r_{\mathrm{SET}}+\Delta\boldsymbol r_{\mathrm{OTL}}
 +\Delta\boldsymbol r_{\mathrm{pole}}+\Delta\boldsymbol r_{\mathrm{opole}},\\ \boldsymbol r_{r,\mathrm{ARP}}(t)
 &=\boldsymbol r_{\mathrm{ref}}(t)+\Delta\boldsymbol r_{\mathrm{site}}(t)
 +\boldsymbol d_{\mathrm{ecc}},\\ \Delta\rho_{\mathrm{site}}
 &\simeq-\boldsymbol u^{\mathsf T}\Delta\boldsymbol r_{\mathrm{site}}.
\end{aligned}
```

前两行给出坐标域实现。最后一行供保持参考位置不变的程序使用。若先计算瞬时坐标，再向计算距离加入最后一项，就会重复改正。反过来，若解算结果本身表示瞬时位置，恢复约定参考位置时才按相同模型减去相应位移。

![垂向位移与距离改正的符号](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/GNSS-Fundamentals/assets/gnss-broadcast-ephemeris-and-corrections/station-tides.svg)

*图 4　垂向位移与距离改正的符号。*

**数值例子**　假设四个垂向分量依次为 +100、+18、−4、+1 mm，合计 +115 mm。高度角 30° 时，计算距离改变 $`-115\sin30^\circ=-57.5`$ mm。若保持原计算值不动，等价操作是给观测值加 57.5 mm。

车载、无人机和手持终端需要先明确状态代表瞬时天线位置还是相对基准站的坐标。上述四项描述地面测站的位移。移动平台还需独立处理杆臂、安装姿态和时间同步，不应把地面站的整套位移直接加到每个移动天线上。

## 程序核对

### 把各项放回一条相位方程

设 $`\rho_{\mathrm{ref}}`$ 已包含地球自转，卫星端采用 COM，接收机端采用未加潮汐、已加标志到 ARP 偏心的位置。用上面的距离投影法，可将以米表示的非组合载波相位计算值写成

```math
\begin{aligned}
h_{\Phi,f}={}&\rho_{\mathrm{ref}}+\Delta\rho_{\mathrm{site}}+\Delta\rho_{\mathrm{ant},f}
+c(\delta t_r-\delta t_s)\\ &+T-I_f+\lambda_f N_f+b_{\Phi,f}+\lambda_f w .
\end{aligned}
```

这里 $`T`$ 是对流层延迟，$`I_f`$ 是该频率的一阶电离层群延迟，$`N_f`$ 是以周表示的模糊度，$`b_{\Phi,f}`$ 是按模型约定保留的相位硬件偏差（m），$`w`$ 是以周表示的相位缠绕项。若偏差已吸收到浮点模糊度，就不再单列同一项。验算时用 $`v_{\Phi,f}=\lambda_f L_f-h_{\Phi,f}`$。伪距方程中一阶电离层项改为正号，采用码偏差与码天线模型，并去掉相位模糊度及缠绕项。

如果程序已经把潮汐、卫星 PCO 和接收机 PCO 都移入坐标，式中前三项应合并成 $`\rho_f+V_{s,f}+V_{r,f}`$。这正是核对两套实现时应比较的量。

### YorkUPPP 与 Jaqen 如何对照

以下对应关系来自 OneNote 截图。变量名用于定位代码，实际返回值是向量还是投影、加在模型还是扣在观测上，仍须以所用版本的函数定义为准。

| 检查点 | YorkUPPP 笔记 | Jaqen 笔记 |
|---|---|---|
| PCO | `sat_ant_cor_L1`、`sat_ant_cor_L2` 进入分频几何距离，HAS 路径先处理 `sat_ant_cor_IF` | 从 `satellitePhaseCenterCorrection` 返回的 `dr` 开始跟踪，确认参考点和符号 |
| PCV | 与 PCO 分开求值，再进入观测模型 | 检查 `satellitePhaseCenterProjection` 中是否已合并 PCO 和 PCV |
| 最终比较 | 导出分频距离、PCV 和改正后计算值 | 导出未改正距离、合并投影和改正后计算值 |

固定同一颗卫星、同一历元、同一观测码和同一套输入产品。先关闭大气、模糊度和其他非待测项，比较两套程序的 $`h_{\mathrm{on}}-h_{\mathrm{off}}`$。如果程序在观测端改正，则比较等价的 $`-(y_{\mathrm{on}}-y_{\mathrm{off}})`$。随后恢复完整观测模型，逐项检查残差。

### 最小回归测试

| 测试 | 应满足的结果 | 若失败优先查 |
|---|---|---|
| 跨 GPS 周 | 上周 604790 s → 本周 10 s 为 +20 s | 周号恢复、重复调周 |
| 广播 IODE 切换 | 缺少新 IOD 对应改正时，不把旧 HAS 改正在新星历上 | 参考 IOD、掩码和有效期 |
| G06 传播 | $`t_k`$ 约 95.932017 s，旋转后距离约 20380850.340 m | 时标、TOE、角度单位、矩阵方向 |
| 自转两种算法 | 本例相差约 0.05 mm，不应把两项相加 | 是否从未旋转坐标开始 |
| IF 参考点往返 | COM → IF APC → COM 后恢复原坐标，改正重组为零 | IF 频对、姿态、m/mm |
| 纯接收机上移 | 卫星位于天顶、接收机上移 10 mm 时，几何距离减少 10 mm | 视线方向、局部坐标顺序 |
| 潮汐与天线合并 | 在同一线性化点，坐标域的距离差与一阶投影一致到二阶小量 | 测站偏心、PCO 或位移是否已加入 |

建议日志按 `历元、系统、PRN、SVN、观测码、IOD` 组织。时间部分输出 `T_sv / t_s / TOC / TOE / dt_poly / dt_rel`，距离部分输出 `rho0 / rho / PCO_sat / PCO_rcv / PCV_sat / PCV_rcv / dRho_site / O−C`。注明单位，并给轨道标注 `COM`、`IF APC` 或具体频段。这样可以直接定位首次产生差异的步骤。

## 参考资料

- **导航记录与轨道算法**　[RINEX 3.05 附录 A6、A7、A10](https://files.igs.org/pub/data/format/rinex305.pdf#page=69) · [IS-GPS-200N 第 20.3.3.3.3 与 20.3.3.4.3 节](https://archive.gps.gov/technical/icwg/IS-GPS-200N.pdf) · [GLONASS 状态传播](https://gssc.esa.int/navipedia/index.php/GLONASS_Satellite_Coordinates_Computation) · [北斗 B1I 接口文件](https://www.beidou.gov.cn/xt/gfxz/201712/P020171226741342013031.pdf)。
- **时间与地球自转**　ESA Navipedia 的[发射时刻](https://gssc.esa.int/navipedia/index.php/Emission_Time_Computation)、[卫星坐标与地球自转](https://gssc.esa.int/navipedia/index.php/Satellite_Coordinates_Computation)、[相对论钟改正](https://gssc.esa.int/navipedia/index.php/Relativistic_Clock_Correction)。
- **天线与改正产品**　[IGS 天线工作组](https://www.igs.org/wg/antenna/) · [ANTEX 1.4 格式示例](https://server.gage.upc.edu/gLAB/HTML/ANTEX_v1.4.html) · [ANTEX 2.0 式 2–4 与频段表](https://files.igs.org/pub/data/format/antex20.pdf#page=7) · [Galileo 卫星元数据](https://www.gsc-europa.eu/support-to-developers/galileo-satellite-metadata) · [HAS SIS ICD 1.0 表 21 及第 7 章](https://www.gsc-europa.eu/sites/default/files/sites/all/files/Galileo_HAS_SIS_ICD_v1.0.pdf)。
- **测站位移**　[IERS 第 7 章及模型更新](https://iers-conventions.obspm.fr/chapter7.php) · [海潮负荷](https://gssc.esa.int/navipedia/index.php/Ocean_loading) · [极潮](https://gssc.esa.int/navipedia/index.php?title=Pole_Tide)。
- **原始笔记**　OneNote「PPP equations」中的「广播星历计算卫星位置」「PCO and PCV」「HW phase 3」，以及「EU project」中的「Nav reader」。
