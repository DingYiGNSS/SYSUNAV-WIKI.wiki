# 手机原始观测与 GNSSLogger

[GNSS 定位基础](GNSS-Fundamentals#user-content-sidebar-gnss-fundamentals) · [GNSS 信号与 RINEX](GNSS-Signals-and-RINEX) · [广播星历与观测改正](GNSS-Broadcast-Ephemeris-and-Corrections) · 2026-12-17 修订

**GNSSLogger 的一行数据代表什么？** 在 Google GNSSLogger 导出的 TXT 日志中，一行 `Raw` 通常是一颗卫星在一个接收历元、一个信号上的观测。一行 `Fix` 是一次位置解，一行 `UncalGyro` 则是一次陀螺仪采样。三种记录的时间戳、数据来源和更新频率各不相同。

以原笔记的 G01 为例，这条记录可以算出 **21 708 594.553 m** 的原始伪距和 **+2753.334 Hz** 的 RINEX 多普勒。它也有有效的累积相位距离，但半周模糊度尚未解除，`CodeType` 和 GNSS 开机时间戳都为空。能算出观测量、能确定跟踪属性、能跨历元连续使用，是三件需要分别核实的事。

**查字段**　[记录总览](#记录总览) · [Raw 字段字典](#raw-字段字典) · [同步与相位状态](#同步与相位状态) · [定位与卫星状态](#定位与卫星状态) · [电文与射频信息](#电文与射频信息) · [惯性与环境传感器](#惯性与环境传感器)

**做计算**　[时间与伪距](#时间与伪距) · [相位和多普勒](#相位和多普勒) · [G01 逐项复算](#g01-逐项复算) · [GNSS 与 IMU 对时](#gnss-与-imu-对时) · [质量检查与实验对比](#质量检查与实验对比) · [参考资料](#参考资料)

## 记录总览

### 文件里有哪些数据

下表按 Google 的 [GNSSLogger 日志格式说明](https://github.com/google/gps-measurement-tools/blob/master/LOGGING_FORMAT.md) 整理。它描述了应用可能输出的内容。附件只展示了一个 `Raw` 表头和一行观测，无法据此判断原始整份日志还包含哪些记录。实际解析以本次导出的表头和数据行为准。

| 行首标签 | 一行的含义 | 最适合回答的问题 |
|---|---|---|
| `Raw` | 一个卫星信号的原始测量及当次硬件钟参数 | 怎样恢复伪距、相位、多普勒和载噪比？ |
| `Status` | 一次状态列表中的一个卫星或信号条目 | 卫星在什么方向？系统定位是否使用了它？ |
| `Fix` | 一个位置来源给出的 PVT 相关结果 | 手机系统报出的位置、速度和运动方向怎样？ |
| `Nav` | 一个导航电文片段及校验状态 | 能否拼出广播星历？收到的是哪种电文？ |
| `NMEA` 或独立 NMEA 文件 | 接收机输出的标准语句 | 能否快速核对定位状态、轨迹、星数和 DOP？ |
| `Agc` | 某次时钟事件下，一个星座和载频的自动增益控制值 | 同频段是否出现整体射频功率变化？ |
| `GnssAntennaInfo` | 设备型号的频率相关天线校准信息 | 手机天线相位中心相对设备原点在哪里？ |
| `UncalAccel` / `Accel` | 三轴加速度计的一次采样 | 能否做姿态初值、静止检测和惯导传播？ |
| `UncalGyro` / `Gyro` | 三轴陀螺仪的一次采样 | 手机的角速度及零偏如何变化？ |
| `UncalMag` / `Mag` | 三轴磁场的一次采样 | 磁航向是否可信？周围是否存在磁扰？ |
| `OrientationDeg` | 由系统旋转矢量等得到的手机姿态角 | 手机怎样摆放？姿态估计有无异常跳变？ |

**选择数据文件。** TXT 保留 Android 原始字段，适合重建观测、检查状态和传感器对时。RINEX OBS 更便于接入定位软件，转出后通常不能恢复全部 Android 状态、时钟和 IMU 信息。NMEA 便于快速查看定位输出。科研采集时建议保留原始 TXT、版本信息、采集设置及同时导出的其他文件。

![一个历元中的卫星数和信号数](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/GNSS-Fundamentals/assets/gnss-logger/log-epochs.svg)

*图 1　一个历元中的卫星数和信号数。*

### 怎样读表头

`#` 开头的行包含版本、设备说明和不同记录各自的字段定义。数据按逗号分隔。下面只演示文件结构，省略号表示省去的字段。

```text
# Raw,utcTimeMillis,TimeNanos,...,CodeType,ChipsetElapsedRealtimeNanos
# Fix,Provider,LatitudeDegrees,LongitudeDegrees,...
# UncalAccel,utcTimeMillis,elapsedRealtimeNanos,UncalAccelXMps2,...
Raw,1638237721999,4101917000000,...
```

1. **按标签建立索引。** 读取 `# Raw,...` 和 `# Fix,...` 时分别保存列名。先识别每行第一项，再调用相应解析器。`Nav` 的字节尾段和 NMEA 语句要按各自格式处理。
2. **保留空字段和尾部逗号。** `1.57542003E9,,,,0` 中间有三个空值。丢掉空列会把多路径指示误读成载波字段。`0`、空字符串和 Android 的 `UNKNOWN` 分别表示数值、缺测和状态未知。
3. **先分段，再分历元。** 同一会话内优先按 `HardwareClockDiscontinuityCount` 和 `TimeNanos` 识别共同的 GNSS 时钟事件。每条信号还可能有自己的 `TimeOffsetNanos`。不要以行数统计历元。
4. **再区分卫星和信号。** 星座与 `Svid` 识别卫星，继续加入频段、`CodeType` 区分信号。同一历元中 G01 L1 和 G01 L5 是两条信号、一颗卫星。频率或跟踪属性缺失时保留未知标志，避免直接覆盖同名记录。

## Raw 字段字典

截图版本共有 **37 列，含第 0 列标签 `Raw` 和 36 个数据字段**。下列编号从 0 开始，可直接对照 Python 的 `row[i]`。样例列中的“空”表示截图未填，绝不自动当成零。表中的长整数按文本保留，复制时注意不要丢位。

### 01　接收机时钟

| 列 | 字段名 | 单位 | G01 样例 | 含义与处理 |
|---:|---|---|---|---|
| 1 | `utcTimeMillis` | ms | `1638237721999` | 与此 GNSS 时钟事件关联的 Unix 毫秒。适合粗对时，不能替代硬件钟 |
| 2 | `TimeNanos` | ns | `4101917000000` | GNSS 接收机内部硬件时钟。同次事件通常由多颗星共享 |
| 3 | `LeapSecond` | s | 空 | 该时钟使用的 GPS 与 UTC 闰秒偏移。缺失时查观测日期 |
| 4 | `TimeUncertaintyNanos` | ns | 空 | 硬件钟读数的 1σ 不确定度 |
| 5 | `FullBiasNanos` | ns | `-1322268838082589871` | 硬件时间减去自 GPS 起点开始的时间的主要偏差，常为大负整数 |
| 6 | `BiasNanos` | ns | `0.0` | 对 FullBias 的细化，可带小数。与 FullBias 一并从硬件钟中减去 |
| 7 | `BiasUncertaintyNanos` | ns | `5.507750085774466` | FullBias 与 Bias 之和的 1σ 不确定度 |
| 8 | `DriftNanosPerSecond` | ns/s | 空 | 时钟偏差对时间的变化率，可辅助估计接收机钟漂 |
| 9 | `DriftUncertaintyNanosPerSecond` | ns/s | 空 | 钟漂估计的 1σ 不确定度 |
| 10 | `HardwareClockDiscontinuityCount` | 计数 | `0` | 硬件时钟不连续计数。数值变化时重建时钟段 |

`TimeNanos` 是硬件计数，`FullBiasNanos` 是其与 GPS 时间之间的大偏差。二者都适合用有符号 64 位整数保存。`BiasNanos` 补充小数部分。`TimeUncertaintyNanos` 表征硬件计时不确定度，`BiasUncertaintyNanos` 对应全偏差与细偏差之和，不能把两者看成同一列的不同单位。

### 02　卫星标识与发射时间

| 列 | 字段名 | 单位 | G01 样例 | 含义与处理 |
|---:|---|---|---|---|
| 11 | `Svid` | 编号 | `1` | 系统内部的卫星标识，与第 28 列共同解释 |
| 12 | `TimeOffsetNanos` | ns | `0.0` | 这条信号相对 TimeNanos 的测量偏移，计算接收时间时取加号 |
| 13 | `State` | 位掩码 | `16431` | 码、比特、帧与时刻同步情况，决定第 14 列的含义 |
| 14 | `ReceivedSvTimeNanos` | ns | `180139927177794` | 接收到的信号所携带的卫星时间。起点和有效范围随星座、信号与状态变化 |
| 15 | `ReceivedSvTimeUncertaintyNanos` | ns | `23` | 第 14 列的 1σ 不确定度，可换算成部分码测量误差 |

`ReceivedSvTimeNanos` 表示到达接收机的信号所对应的卫星时间。它可能已经覆盖完整周，也可能只给出一个码周期内的位置。必须先解读 `State`，再决定能否用它计算绝对伪距。

### 03　信号强度、伪距率和载波相位

| 列 | 字段名 | 单位 | G01 样例 | 含义与处理 |
|---:|---|---|---|---|
| 16 | `Cn0DbHz` | dB-Hz | `32.0776443814453` | 天线端载噪密度比 C/N₀。可用于信号质量统计和 RINEX S 观测 |
| 17 | `PseudorangeRateMetersPerSecond` | m/s | `-523.9419749421068` | 未校正接收机和卫星钟漂的伪距率。远离为正 |
| 18 | `PseudorangeRateUncertaintyMetersPerSecond` | m/s | `0.004265178926289082` | 伪距率 1σ 不确定度，可传播到多普勒 |
| 19 | `AccumulatedDeltaRangeState` | 位掩码 | `17` | 累积相位距离的有效、重置、周跳和半周标志 |
| 20 | `AccumulatedDeltaRangeMeters` | m | `-1606251.8589153525` | 累积距离 ADR。连续跟踪段内可用于相位及历元差分 |
| 21 | `AccumulatedDeltaRangeUncertaintyMeters` | m | `0.002132589463144541` | ADR 的 1σ 不确定度，除以波长换算到周 |
| 22 | `CarrierFrequencyHz` | Hz | `1.57542003E9` | 跟踪信号的载频。用于识别频段和确定波长 |

`PseudorangeRateMetersPerSecond` 是卫星与接收机沿视线的伪距变化率，还包含接收机和卫星钟漂等影响。`AccumulatedDeltaRangeMeters` 简称 ADR，表示自跟踪通道初始化或复位以来的累积距离。绝对值受初始化影响，**负 ADR 完全可能正常**。同一连续弧段内的变化量往往比初始数值更有解释力。

### 04　传统载波字段与信号质量

| 列 | 字段名 | 单位 | G01 样例 | 含义与处理 |
|---:|---|---|---|---|
| 23 | `CarrierCycles` | 周 | 空 | 旧接口的完整载波周数，常为空 |
| 24 | `CarrierPhase` | 周 | 空 | 旧接口的射频相位小数部分，符号与 ADR 的距离约定相反 |
| 25 | `CarrierPhaseUncertainty` | 周 | 空 | 旧载波相位的 1σ 不确定度 |
| 26 | `MultipathIndicator` | 枚举 | `0` | 0 未知，1 检出多路径，2 未检出。未检出也不能证明是直达信号 |
| 27 | `SnrInDb` | dB | 空 | 相关积分后的信噪比，不能直接当成 C/N₀ |
| 28 | `ConstellationType` | 枚举 | `1` | GNSS 星座。与第 11、22、35 列共同识别信号 |
| 29 | `AgcDb` | dB | `52.750877380371094` | 旧版自动增益控制读数，部分设备改在独立 Agc 行记录 |
| 30 | `BasebandCn0DbHz` | dB-Hz | 空 | 基带端载噪密度比，受接收链路影响，应与第 16 列分开保存 |

`CarrierCycles`、`CarrierPhase` 和 `CarrierPhaseUncertainty` 是旧接口字段。在本例中三列均空，但 `AccumulatedDeltaRangeMeters` 有值。因此，判断一部手机能否提供相位时，应统计 ADR 的有效状态和连续性。`MultipathIndicator=0` 表示未知，不能将它筛成“无多路径”。

### 05　信号间偏差和时间对齐

| 列 | 字段名 | 单位 | G01 样例 | 含义与处理 |
|---:|---|---|---|---|
| 31 | `FullInterSignalBiasNanos` | ns | 空 | 相对参考信号的完整信号间偏差，可能含接收机端和空间段 |
| 32 | `FullInterSignalBiasUncertaintyNanos` | ns | 空 | 完整信号间偏差的 1σ 不确定度 |
| 33 | `SatelliteInterSignalBiasNanos` | ns | 空 | 信号间偏差的空间段部分，可能已包含于第 31 列 |
| 34 | `SatelliteInterSignalBiasUncertaintyNanos` | ns | 空 | 空间段信号间偏差的 1σ 不确定度 |
| 35 | `CodeType` | 字符串 | 空 | 跟踪属性，如 C、Q、X 或 UNKNOWN。单独使用不能确定信号 |
| 36 | `ChipsetElapsedRealtimeNanos` | ns | 空 | 与本次 GNSS 钟事件关联的开机单调时间，可与同设备传感器事件对齐 |

**Full ISB 和 Satellite ISB 怎么选。** 完整信号间偏差（Full inter-signal bias）可包含接收机端和空间段的星座间、频间、码间偏差。Satellite ISB 只含空间段相关项。二者有重叠，且不同于 PPP 中自行估计的接收机系统间偏差状态。

若目标是按 Android 的 Full ISB 定义归算伪距，并已核实参考星座、频率和码类型，则以 m 表示的公式为

```math
P_{\mathrm{ref}}=P_{\mathrm{raw}}-c\,10^{-9}b_{\mathrm{full,ns}}.
```

例如 +5 ns 对应从原始伪距中减去约 1.499 m。不能再把 Satellite ISB 整项减一遍。若还要使用 TGD、BGD、DCB 或 OSB，先查各项的信号基准和已改正内容。Android 的 `GnssClock` 可提供 ISB 参考信号信息，截图的 37 列并未完整记录这些参考信息。缺少依据时保留原始值和偏差字段，避免盲目改正。

### 星座、卫星号和频点

| `ConstellationType` | 系统 | RINEX | 识别时注意 |
|---:|---|---|---|
| 0 | Unknown | 待定 | 保留原始记录，不能默认为 GPS |
| 1 | GPS | G | 样例 `Svid=1` 对应 G01 |
| 2 | SBAS | S | Android PRN 与 RINEX 两位编号需按规范转换 |
| 3 | GLONASS | R | 可能是轨道槽号 OSN，也可能是 `FCN+100`。频率频道与槽号不是同一量 |
| 4 | QZSS | J | 按系统编号规则转换，不能只截取十进制后两位 |
| 5 | BeiDou | C | 用观测日期查 PRN 与 SVN，2026 年换号后尤其要注意 |
| 6 | Galileo | E | 例如 E1-C 与 E5a-Q 属于两个不同频段 |
| 7 | NavIC / IRNSS | I | 核对设备支持的频段、码属性和 RINEX 版本 |

`CodeType` 大致对应 RINEX 三字符观测码的**第三位**。星座和频率先确定候选频段，跟踪属性再确定分量，最后由观测量种类决定第一位。以下仅在属性明确、观测有效时成立。

| 系统 | 标称载频 (MHz) | `CodeType` | 物理信号 | 伪距 / 相位 / 多普勒 / 强度 |
|---|---:|---|---|---|
| GPS | 1575.420 | `C` | L1 C/A | `C1C L1C D1C S1C` |
| GPS | 1176.450 | `Q` | L5-Q | `C5Q L5Q D5Q S5Q` |
| Galileo | 1575.420 | `C` | E1-C | `C1C L1C D1C S1C` |
| Galileo | 1176.450 | `Q` | E5a-Q | `C5Q L5Q D5Q S5Q` |
| 北斗 | 1561.098 | `I` | B1I | `C2I L2I D2I S2I` |
| 北斗 | 1575.420 | `P` | B1C 导频 | `C1P L1P D1P S1P` |
| 北斗 | 1176.450 | `P` | B2a 导频 | `C5P L5P D5P S5P` |

Android 的载频字段来自浮点接口。识别频段时应在该系统允许的载频中做容差匹配，禁止只做浮点数完全相等的判断。GLONASS FDMA 必须先确定频道。即使频段已知，空白 `CodeType` 也不能自动填成 `C`、`Q` 或 `X`。

## 同步与相位状态

### State 决定卫星时间能解释到哪一级

`State` 是位掩码。一个十进制数可以同时含多个标志，检查规则为 `(state & mask) != 0`。下表列出 Android 的 `STATE_` 后缀，0 表示状态未知。

| 十进制位值 | 标志 | 含义 |
|---:|---|---|
| 1 | `CODE_LOCK` | 扩频码锁定。单独置位时通常只有短码周期信息 |
| 2 | `BIT_SYNC` | 比特同步 |
| 4 | `SUBFRAME_SYNC` | 子帧同步 |
| 8 | `TOW_DECODED` | 已从电文解出周内时 |
| 16 | `MSEC_AMBIGUOUS` | 仍有整数毫秒模糊，不能直接形成无歧义伪距 |
| 32 | `SYMBOL_SYNC` | 符号同步 |
| 64 | `GLO_STRING_SYNC` | GLONASS 字串同步 |
| 128 | `GLO_TOD_DECODED` | 已解出 GLONASS 日内时 |
| 256 / 512 | `BDS_D2_BIT_SYNC` / `BDS_D2_SUBFRAME_SYNC` | 北斗 D2 比特 / 子帧同步 |
| 1024 | `GAL_E1BC_CODE_LOCK` | Galileo E1-B/C 码锁定 |
| 2048 | `GAL_E1C_2ND_CODE_LOCK` | Galileo E1-C 二级码锁定 |
| 4096 | `GAL_E1B_PAGE_SYNC` | Galileo E1-B 页面同步 |
| 8192 | `SBAS_SYNC` | SBAS 同步 |
| 16384 | `TOW_KNOWN` | 周内时已知，也可由外部辅助获得 |
| 32768 | `GLO_TOD_KNOWN` | GLONASS 日内时已知 |
| 65536 | `2ND_CODE_LOCK` | 二级码锁定，时间范围随信号而变 |

截图的 **`16431 = 0x402F = 16384 + 32 + 8 + 4 + 2 + 1`**。其中 `TOW_KNOWN`、`TOW_DECODED` 均置位，整数毫秒模糊标志未置位，因此可以采用 GPS 周内时间计算本条伪距。只判断 `State == 8` 会错误剔除它。

| 只获得下列同步信息时 | 可识别的时间范围示例 | 对码观测的影响 |
|---|---|---|
| GPS L1 C/A 只有 `CODE_LOCK` | 1 ms | 仍缺完整毫秒数 |
| Galileo E1-B/C 只有码锁定 | 4 ms | 无法直接与整周的接收时刻相减 |
| Galileo E1-C 已锁二级码，尚无完整 TOW | 100 ms | 需要额外先验消歧 |
| 适用信号已有完整 TOW，或 GLONASS 已有完整 TOD | 一周或一日 | 统一时标后可计算时间差，仍须检查异常值 |

### AccumulatedDeltaRangeState 决定相位能否衔接

为简洁起见，下文把 `AccumulatedDeltaRangeState` 写成 `ADRState`。它与 `State` 是**两套独立的位掩码**。例如数值 16 在前者表示已报告半周状态，在后者表示仍有整数毫秒模糊。

| 位值 | `ADR_STATE_` 标志 | 如何处理 |
|---:|---|---|
| 0 | `UNKNOWN` | ADR 无效或未知。不要用数值是否为零代替状态检查 |
| 1 | `VALID` | 本历元 ADR 有效，尚需检查其他位和前一历元 |
| 2 | `RESET` | 累积距离重置。若当前值有效，可作为新弧段起点 |
| 4 | `CYCLE_SLIP` | 检测到周跳。断开与前一历元的差分 |
| 8 | `HALF_CYCLE_RESOLVED` | 半周模糊已解除。需结合是否报告该状态解释 |
| 16 | `HALF_CYCLE_REPORTED` | 硬件提供了半周状态，需继续读位值 8 |

| 组合值 | 本历元的意义 | 对 TDCP 与模糊度的建议 |
|---:|---|---|
| 1 | 有效，未报告半周状态 | 标记半周未知，不能默认已解 |
| 3 / 5 | 有效，同时发生复位 / 周跳 | 不跨边界差分，从当前有效值建立新弧段 |
| 16 | 仅报告半周状态，未置 `VALID` | 不使用该条 ADR |
| **17** | 有效，已报告，半周未解 | 保留状态。检查连续性后可评估浮点相位或短时差分，不能直接按整周已解使用 |
| 25 | 有效，已报告且半周已解 | 仍须检查时钟、弧段和偏差模型，不能单凭 25 判定可固定 |

![G01 的同步与相位状态位](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/GNSS-Fundamentals/assets/gnss-logger/g01-flags.svg)

*图 2　G01 的同步与相位状态位。*

将半周未解的相位导出至 RINEX 时，应保留相关指示。LLI 的 bit 0（值 1）用于提示前后可能失锁或周跳，bit 1（值 2）提示可能存在半周问题。两个字段的位布局不同，不能把 `17` 直接写入 LLI。若下游软件无法处理半周问题，应按其要求筛除或另行分段。

## 时间与伪距

### 三种时间基准

| 基准 | 常见字段 | 适合做什么 | 容易出错的地方 |
|---|---|---|---|
| Unix 时间 | `utcTimeMillis`、`UnixTimeMillis` | 看日期、粗略联查日志、匹配其他设备 | 不同记录的生成途径不同，毫秒位相同也可能存在时延 |
| GNSS 硬件时间与系统时 | `TimeNanos`、`FullBiasNanos`、`BiasNanos`、`ReceivedSvTimeNanos` | 计算原始伪距、匹配星历和钟差 | 硬件钟不是 GPS 周内时。卫星时间又可能只在周、日或码周期内有效 |
| 设备开机单调时间 | `ChipsetElapsedRealtimeNanos`、`elapsedRealtimeNanos` | 同一设备、同一次开机期间的 GNSS、IMU、Fix 事件对齐 | 不同设备没有共同起点。手机重启后必须重新分段 |

### 第一步，从硬件钟恢复 GPS 接收时刻

按照 [GnssClock](https://developer.android.com/reference/android/location/GnssClock) 和 [GnssMeasurement](https://developer.android.com/reference/android/location/GnssMeasurement) 的符号，先计算公共时钟事件对应的 GPS 时间，再加单条量测的时间偏移。下式所有项均为 ns。

```math
\begin{aligned}
t_{\mathrm{event}}&=\mathrm{TimeNanos}-\mathrm{FullBiasNanos}-\mathrm{BiasNanos},\\ t_{\mathrm{rx},i}&=t_{\mathrm{event}}+\mathrm{TimeOffsetNanos}_i.
\end{aligned}
```

`FullBiasNanos` 为负时，减去它会得到一个很大的正数。若缺少 FullBias，不能按这条公式恢复绝对 GPS 时间。若只缺少 Bias，可在明确标记近似的情况下尝试仅用 FullBias。不要用上一时钟段的偏差补新段。

**保留纳秒精度。** 先用整数做 `TimeNanos − FullBiasNanos`，在整数域取周内余数并与卫星时间做差，最后再加入小数纳秒项。也可用高精度十进制定点计算。避免让 CSV 读取器因存在空白列而把整个长整数列自动转为浮点数。用表格软件查看时，把这些列按文本导入。

### 第二步，把收发时刻放到同一时间系统

| 系统 | 完整卫星时间的周期 | 接收时刻如何准备 |
|---|---|---|
| GPS / QZSS | 周 | 使用 GPS 周内时间，精密处理再核对具体系统偏移 |
| Galileo | 周 | 统一到 GST。整周起点的历元与 GPS 不同，精密处理还要核对 GPST 与 GST 的细小偏差 |
| 北斗 | 周 | 若卫星时间为原生 BDT，先按标称关系 `BDT = GPST − 14 s` 转换，再取周内余数 |
| GLONASS | 日 | 若卫星时间为原生 GLONASS 日内时，先由 GPST 转 UTC，再按 UTC(SU) 加约 3 h 的关系处理，最后取日内余数 |
| SBAS / NavIC | 视信号和同步程度 | 查询对应电文与 Android 时间范围表，核对是否已经有完整 TOW |

这些关系用于识别主要时标差。应核查芯片对卫星时间已经做了何种补偿，尤其是其他转换器导出的二次数据。GLONASS 日界与闰秒附近应使用时间系统转换库。以 2021 年样例为例，GPST 比 UTC 快 18 s，这个历史偏移不能硬编码到所有年份。

### 第三步，处理回绕并换成米

对已确认有完整周内时的 GPS，设一周为 $`W=604800\times10^9`$ ns。先对接收时间取周内余数，得到 $`t_{\mathrm{rx,TOW}}`$。再求与卫星周内时的短差，处理前后跨周。

```math
\begin{aligned}
d&=t_{\mathrm{rx,TOW}}-t_{\mathrm{tx,TOW}},\\ \Delta t_{\mathrm{ns}}&=d-W\left\lfloor \frac{d+W/2}{W}\right\rfloor,\\ P_{\mathrm{raw}}&=c\,10^{-9}\Delta t_{\mathrm{ns}},
\qquad c=299792458\ \mathrm{m/s}.
\end{aligned}
```

例如接收时刻为本周 0.020 s，卫星时间为上周 604799.950 s，跨周调整后差值为 0.070 s。完整日内时可按相应日长处理。取模只能解决已知周期的回绕，不能凭空解出整数毫秒。遗漏 1 ms 会引入 **299 792.458 m** 的伪距偏移。

得到的是含钟差、硬件偏差、大气延迟、多路径及噪声的码观测。原始伪距与卫星和接收机之间的纯几何距离不同。后续用伪距反推发射时刻、计算卫星位置与地球自转改正，见[广播星历与观测改正](GNSS-Broadcast-Ephemeris-and-Corrections#发射时刻)。

## 相位和多普勒

### 从 Raw 恢复四种观测量

| RINEX 类型 | 来源 | 计算约定 |
|---|---|---|
| `C` 伪距，m | 同一信号的收发时间差 | 时间差换成 s 后乘 $`c`$ |
| `L` 载波相位，周 | 有效的 `AccumulatedDeltaRangeMeters` | $`L_{\mathrm{ADR}}=\mathrm{ADR}/\lambda`$，保留初始偏差和弧段信息 |
| `D` 多普勒，Hz | `PseudorangeRateMetersPerSecond` | $`D_{\mathrm{RINEX}}=-\dot P/\lambda`$ |
| `S` 信号强度，dB-Hz | `Cn0DbHz` | 以 DBHZ 为单位输出。区别于相位记录尾部的一位 SSI 等级 |

其中 $`\lambda=c/f`$。Android 的伪距率正值表示远离，RINEX 多普勒正值表示接近。因此原笔记中的 `PRR / wavelength` 给出距离增长对应的周率，**转为 RINEX 多普勒还需取负号**。ADR 已采用距离变化方向。旧 API 的 `CarrierPhase` 描述射频相位小数部分，它与 ADR 在 Android 定义中符号相反，不能把这两个字段当作相同的相位值。

### 不确定度换算

```math
\begin{aligned}
\sigma_{P,\mathrm{tx}}&=c\,10^{-9}\,\sigma_{\mathrm{svTime,ns}},\\ \sigma_{L,\mathrm{cycles}}&=\sigma_{\mathrm{ADR,m}}/\lambda,\\ \sigma_{D,\mathrm{Hz}}&=\sigma_{\dot P,\mathrm{m/s}}/\lambda.
\end{aligned}
```

原笔记将第一项简称 PRU，将第二项换算前的米制数值简称 ADRU。PRU 只反映卫星时间测量对应的距离不确定度，未包含所有接收机钟误差、非视距和多路径影响。若在 EKF 中按此加权，应以实测残差检查其量级。共享的接收机钟误差不能简单当成每颗卫星独立的白噪声。

### 用相位变化量检查伪距率

对同一信号的连续两历元，若中间无复位、周跳或半周状态变化，可近似计算

```math
\bar v_{\mathrm{ADR}}=\frac{\mathrm{ADR}_k-\mathrm{ADR}_{k-1}}{\Delta t},
\qquad
r_v=\bar v_{\mathrm{ADR}}-\frac{\dot P_k+\dot P_{k-1}}{2}.
```

两项均为 m/s。也可由 RINEX 多普勒计算 $`-\lambda(D_k+D_{k-1})/2`$。这个残差有助于检查多普勒符号、相位跳变和采样时间。强动态、接收机平滑、积分窗口和时钟调整也能使残差增大，单次异常不足以认定周跳。用 TDCP 估计平台速度还要扣除卫星运动、钟漂等贡献，并联合多颗卫星求解。

## G01 逐项复算

样例来自 OneNote 的 `gnss_log_2021_11_29_21_02_04.txt`。本节使用截图中一行数据，不假设该文件有连续相位或 IMU 记录。

### 1．伪距

| 步骤 | 代入或计算结果 |
|---|---:|
| `TimeNanos` | 4 101 917 000 000 ns |
| `FullBiasNanos` | −1 322 268 838 082 589 871 ns |
| `BiasNanos` / `TimeOffsetNanos` | 0.0 / 0.0 ns |
| 自 GPS 起点起算的接收时刻 | 1 322 272 939 999 589 871 ns |
| GPS 周号 | 2186 |
| 接收周内时 | 180 139 999 589 871 ns |
| `ReceivedSvTimeNanos` | 180 139 927 177 794 ns |
| 接收减发射 | 72 412 077 ns，即 72.412077 ms |
| 原始伪距 | **21 708 594.552715 m** |

用该日期的 18 s 时差换算，GNSS 时间对应 **2021-11-30 02:02:01.999589871 UTC**。`utcTimeMillis=1638237721999` 对应 **02:02:01.999 UTC**。二者相差 0.589871 ms，与毫秒截断相容，不能把它解释为 GNSS 和 IMU 间的物理时延。多位小数展示的是运算精度，无法据此推断真实授时精度。

**精度陷阱。** 把本例整型 GPS 纳秒时间先转成 IEEE 754 双精度再转回整数，会得到 `1322272939999589888`，比正确值多 17 ns。若随后直接做差，伪距就会多约 **5.096 m**。

### 2．相位、多普勒与强度

原笔记用设备上报频率 `1.57542003E9 Hz`。它与 GPS L1 标称频率相差 30 Hz。下表并列给出按原记录复算和按标准信号频率换算的结果。

| 项目 | 日志上报频率 | GPS L1 标称频率 |
|---|---:|---:|
| $`f`$ (Hz) | 1 575 420 030 | 1 575 420 000 |
| $`\lambda`$ (m) | 0.190293669175 | 0.190293672798 |
| ADR 换算相位 (周) | −8 440 910.650794 | −8 440 910.490058 |
| RINEX 多普勒 (Hz) | +2753.333714 | +2753.333662 |
| 相位不确定度 (周) | 0.011207 | 0.011207 |
| 多普勒不确定度 (Hz) | 0.022414 | 0.022414 |
| 发射时间不确定度 23 ns 对应的距离 (m) | 6.895227 | 6.895227 |
| `Cn0DbHz` (dB-Hz) | 32.078 | 32.078 |

本例 ADR 为 −1 606 251.8589153525 m。波长的微小差异经这个大数放大后，两种换算的相位相差约 **0.161 周**。这是同一条记录的两种数值换算，不能当作真实周跳。复现旧结果可保留原频率，批量转 RINEX 时对已确认的信号采用统一的标称频率或正确的 FDMA 频道，整条弧段保持一致。

### 3．这条记录能用到哪一步

| 问题 | 从截图可以作出的判断 |
|---|---|
| 有没有完整的码时间？ | 有。`State=16431` 给出完整 TOW，本例原始伪距可计算 |
| 有没有相位？ | 有。ADR 有效，旧 `CarrierPhase` 为空不影响本次换算 |
| 能否直接做整周固定？ | 不能。`ADRState=17` 报告半周未解，约 2.13 mm 的 ADR 不确定度也不能证明半周已解 |
| 能否给这一行写死 `C1C/L1C/D1C/S1C`？ | 仅能确认 GPS L1 频段。`CodeType` 为空，完整属性还要靠同信号的其他记录、设备说明或可靠的转换规则核实 |
| 能否直接做 TDCP？ | 单历元无法差分。需要下一条同信号观测并检查连续性 |
| 能否直接与 IMU 做纳秒级对时？ | 该行 `ChipsetElapsedRealtimeNanos` 为空，无法由该行建立公共单调时间锚点 |

### 4．复算与清点自己的日志

配套文件包括 [截图转录样例](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/GNSS-Fundamentals/data/gnss-logger/G01-example.txt)、[Raw 字段字典](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/GNSS-Fundamentals/data/gnss-logger/Raw-fields.csv) 和 [Python 检查程序](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/GNSS-Fundamentals/scripts/gnss-logger/inspect_gnsslogger.py)。从 Wiki 下载时，将样例 TXT 和检查脚本保存到同一目录，然后在该目录运行以下命令。本地 Wiki 仓库内也可直接运行脚本，它会从本主题的数据目录读取样例。需要 Python 3.8 或更高版本，无需安装第三方库。

```bash
python inspect_gnsslogger.py
python inspect_gnsslogger.py "gnss_log.txt"
```

第一行复算本例并检查跨周处理。第二行读取自己的文件，统计各标签的行数和 Raw 非空字段数，再复算第一条满足示例条件的 GPS L1 观测。脚本按名称查找字段，要求时钟偏差项明确给出，保留半周标志。未找到符合条件的样本不代表整份文件无效。它不解码电文，也不生成多星座 RINEX。

## 定位与卫星状态

### Fix 记录的是哪一种位置

`Fix` 来自 Android Location。分析前按 `Provider` 拆分，保留不同来源各自的时间序列。Google 格式中常见 `GPS`（GNSS 定位提供者）、`NLP`（网络定位）和 `FLP`（融合定位）。GPS 这个标签不保证只用了 GPS 星座。融合结果可能已包含多种信息，单靠轨迹平滑度无法反推内部算法。

| 字段 | 单位 | 含义和使用建议 |
|---|---|---|
| `Provider` | 字符串 | 区分结果来源。不要把交错输出的多个 Provider 串成一条轨迹 |
| `LatitudeDegrees`、`LongitudeDegrees` | ° | 纬度、经度。转 ECEF/ENU 前注意经纬输入顺序 |
| `AltitudeMeters` | m | WGS 84 椭球高。与 GGA 的平均海平面高对比前先统一高度基准 |
| `SpeedMps` | m/s | 平台的标量速度。与逐星的 PRR 含义不同 |
| `BearingDegrees` | ° | 相对真北的水平运动方向。低速时可能不稳定，与手机顶边指向不同 |
| `AccuracyMeters` | m | 估计的水平 68% 置信半径，不能直接当作 E、N 两轴各自的标准差 |
| `SpeedAccuracyMps` | m/s | 速度不确定度，检查该值是否存在 |
| `BearingAccuracyDegrees` | ° | 运动方向不确定度。跨 0°/360° 比较时取圆周短差 |
| `VerticalAccuracyMeters` | m | 垂向不确定度，与水平精度分开使用 |
| `UnixTimeMillis` | ms | 这条位置解的 Unix 时间 |
| `elapsedRealtimeNanos` | ns | 与该位置解对应的设备开机单调时间 |
| `MockLocation` | 标志 | 是否标为模拟位置。缺失代表没有该信息 |

**实验用途。** 在相同历元和相同参考点上分别评估自解 SPP、PPP、手机 GPS Fix、FLP。`Fix` 可以作工程基线。评价绝对精度时，需另有经过时间同步和杆臂改正的参考轨迹。若同时融合 Raw 和同一手机的 Fix，要考虑信息相关性。

### Status 记录的是接收机看到的卫星

| 字段 | 说明 |
|---|---|
| `UnixTimeMillis` | Google 格式说明中它取最近一次 GPS 位置更新的时间。尚未获得定位时可能为空，多次状态更新也可能重复使用同一时刻 |
| `SignalCount`、`SignalIndex` | 本次列表的总条目数及当前索引。按列表识别一次回调，再按星座与 SVID 去重统计卫星数 |
| `ConstellationType`、`Svid`、`CarrierFrequencyHz` | 与 Raw 联查的主要信号标识。缺频率时，一颗双频星可能出现多种候选 |
| `Cn0DbHz`、`BasebandCn0DbHz` | 天线端和基带端的载噪密度比，单位 dB-Hz |
| `AzimuthDegrees`、`ElevationDegrees` | 方位角与高度角，单位 °。可用于天空图和按高度角统计信号质量 |
| `UsedInFix` | 最近一次系统解是否使用这颗卫星。不能据此推断使用了哪种码、相位或频点 |
| `HasAlmanacData`、`HasEphemerisData` | 芯片是否具备历书或星历信息。为 1 也不保证本地 TXT 保存了完整电文 |

**联查例子。** 某次状态列表有 24 条信号，去重后有 15 颗卫星，其中 11 颗被系统使用。此时“信号数、可见星数、参与解算的星数”分别为 24、15、11。若自解 PPP 最后只接纳 8 颗，应另查原始时间状态、仰角、星历、偏差产品与残差筛选。这里的数量仅作说明。

将 Status 与 Raw 关联时先分离回调批次，再在同星、同频候选中按时间邻近匹配，保留时间差和匹配置信度。若多个候选不能消歧，保留缺测。做精密几何建模时，用本次解算的星历、发射时刻和接收机坐标重算方位角与高度角。

## 电文与射频信息

### Nav 与 RINEX NAV 的区别

`Nav` 保存 Android 返回的导航电文片段。常见列序为 `Svid, Type, Status, MessageId, Sub-messageId, Data(Bytes)`。表头中最后一项代表一串可变长字节，不代表每行只有一个数。这个格式的 Nav 行没有独立的接收时间列，不能把上一条 Raw 的时间直接当成精确收帧时刻。

| 字段 | 如何解释 |
|---|---|
| `Svid` | 发射这段电文的卫星标识，结合 Type 确定系统 |
| `Type` | 星座和电文格式的联合枚举，区别于 Raw 的 `ConstellationType` |
| `Status` | 0 为未知，1 为校验通过，2 为校验信息经重建。它不代表卫星健康状态 |
| `MessageId`、`Sub-messageId` | 帧、子帧、页或字串标识，含义由电文格式决定。部分场景返回 −1 |
| `Data(Bytes)` | 字节负值可用 `b & 0xff` 恢复成无符号八位数。例如 −1 对应 255。随后按该信号的打包规则提取有效位 |

| 常见 Type 十进制值 | 电文 | 解码要点 |
|---|---|---|
| 257 | GPS L1 C/A | 每子帧 10 个 30 位字，按 40 字节存储，每个 32 位容器有两位填充 |
| 258 / 259 / 260 | GPS L2 CNAV / L5 CNAV / CNAV2 | 使用各自电文结构 |
| 769 | GLONASS L1 C/A | 一个 85 位字串存入 11 字节 |
| 1281 / 1282 | 北斗 D1 / D2 | 区分不同电文结构和页号 |
| 1283 / 1284 | 北斗 CNAV1 / CNAV2 | 分别匹配现代化电文结构 |
| 1537 / 1538 | Galileo I/NAV / F/NAV | I/NAV 的一对奇偶页有效部分共 228 位，F/NAV 的字为 238 位 |

若要恢复广播星历，需要检查校验、拼齐同卫星和同一数据期所需的页或子帧、完成比例因子与时间系统转换，再校验健康状态和有效期。`Nav` 缺段时，可匹配同日外部广播星历并记录来源。做实时回放还要防止使用当时尚不可用的星历。

### NMEA 能提供什么

NMEA 是接收机整理后的标准文本输出。日志可能包含独立语句文件，也可能带有记录标签或时间前缀。解析时保留语句本身，先核对校验和，再按语句后缀识别内容。`GP`、`GN` 等 talker ID 反映语句来源，不能替代逐星原始观测。

| 语句 | 主要内容 | 联查用途 |
|---|---|---|
| `GGA` | UTC 时分秒、经纬度、定位质量、星数、HDOP、高程、大地水准面分离值 | 核对定位质量与高度基准。通常按 $`h=H+N`$ 由海平面高与分离值恢复椭球高 |
| `RMC` | 日期、UTC、有效标志、经纬度、地速、地面航迹角 | 联查轨迹和日期。节换算成 m/s 时乘 1852/3600 |
| `GSA` | 定位维度、参与定位的卫星、PDOP/HDOP/VDOP | 查看卫星几何条件，DOP 没有 m 单位 |
| `GSV` | 可见卫星、方位角、高度角、信号强度等 | 通常分多句发送，先拼完整组再统计 |
| `VTG` | 地面航迹角和地速 | 对比 Fix 的运动方向与速度，核对节和 km/h |

GGA 的纬度常用 `ddmm.mmmm`、经度常用 `dddmm.mmmm`。例如 `2231.5000,N` 对应 $`22+31.5/60=22.525^\circ`$，南纬与西经取负。GGA 只有日内时间时，还需用 RMC 日期或独立时间信息处理午夜跨日。

### Agc 与 C/N₀

Google 的格式说明指出，出厂搭载 Android 13（T）及以上的设备可把 AGC 记录在独立的 `Agc` 行。此时 `Raw.AgcDb` 可能为空。独立记录的前段是与 Raw 相同的时钟字段，后接 `AgcDb`、`CarrierFrequencyHz`、`ConstellationType`。

- **AgcDb** 反映接收机自动增益状态。按 Android 约定，输入功率更强时接收机一般降低增益。不同芯片的零点和量程不宜直接横向比较。
- **Cn0DbHz** 按信号描述载波与噪声功率谱密度之比。**BasebandCn0DbHz** 则对应基带端。**SnrInDb** 是相关和积分后的信噪比，定义和单位都不同。
- 独立 Agc 记录按时钟事件、星座和频率与 Raw 关联，通常没有逐星 SVID。同频 10 颗卫星匹配到同一增益值，只算一次增益测量。同步查看增益、同频 C/N₀ 中位数、有效星数与失锁率有助于识别异常，但单个 AGC 数值不足以认定存在干扰。

### GnssAntennaInfo

支持设备可以提供天线校准信息。常见 API 内容包括载频（**MHz**）、相位中心偏移 PCO 及不确定度（mm）、随方向变化的相位中心改正及不确定度（mm）、增益改正及不确定度（dBi）。注意 Raw 中的载频单位是 **Hz**。

手机 PCO 相对于 Android 设备传感器坐标原点定义。用于车载时，先确认手机参考原点，再处理手机到车辆的安装旋转、设备原点到外部参考天线的杆臂，以及各频段相位中心。Android 天线信息通常反映型号级校准，保护壳、握持、仪表盘和车体反射仍可能改变实际响应。若日志未提供校准表，应记录缺失情况。

## 惯性与环境传感器

### 加速度计、陀螺仪与磁力计

Google 公开格式中，设备支持未校准输出时一般优先记录 `Uncal*`，否则记录对应的已校准类型。每行通常含 `utcTimeMillis` 和 `elapsedRealtimeNanos`，后者标记事件实际发生的开机时间。三轴用 `X/Y/Z` 展开，例如 `UncalAccelXMps2`、`UncalAccelYMps2`、`UncalAccelZMps2`。

| 类型 | 三轴字段模式 | 附加估计量 | 单位 |
|---|---|---|---|
| `UncalAccel` | `UncalAccel{X,Y,Z}Mps2` | `Bias{X,Y,Z}Mps2` | m/s² |
| `Accel` | `Accel{X,Y,Z}Mps2` | 无单列偏置 | m/s² |
| `UncalGyro` | `UncalGyro{X,Y,Z}RadPerSec` | `Drift{X,Y,Z}RadPerSec` | rad/s |
| `Gyro` | `Gyro{X,Y,Z}RadPerSec` | 无单列漂移 | rad/s |
| `UncalMag` | `UncalMag{X,Y,Z}MicroT` | `Bias{X,Y,Z}MicroT`，硬铁偏差估计 | µT |
| `Mag` | `Mag{X,Y,Z}MicroT` | 无单列偏差 | µT |

`Uncal` 表示相关的在线偏差没有从测量值中扣除，设备仍可能做过工厂标定和温度补偿。若要构造一组使用系统估计偏差的近似校准量，可按分量计算

```math
\boldsymbol f_c=\boldsymbol f_u-\hat{\boldsymbol b}_a,\quad
\boldsymbol\omega_c=\boldsymbol\omega_u-\hat{\boldsymbol b}_g,\quad
\boldsymbol m_c=\boldsymbol m_u-\hat{\boldsymbol b}_m.
```

若先减掉设备报告的偏差，滤波器应估计剩余误差。直接输入未校准量时，可将设备偏差作为初值或辅助信息。不要在预处理和滤波器中重复减同一偏差，也不要再从已校准的 `Gyro` 中机械减去 `UncalGyro.Drift`。

### 坐标轴与静态检查

按 Android 设备自然方向，常见竖屏手机的 X 轴朝屏幕右侧，Y 轴朝手机顶边，Z 轴垂直屏幕向外。旋转显示界面通常不改变物理传感器坐标。陀螺仪角速度按右手规则取正。

1. 屏幕朝上平放静止时，加速度计模长应接近当地重力加速度，Z 轴约为 +9.8 m/s²。`Accel` 包含重力相关项，不能直接二次积分为车辆位移。
2. 静置一段时间检查陀螺三轴均值、标准差与时间间隔。读到的是角速度，计算角增量需要乘真实时间间隔。
3. 车内磁场容易受扬声器、电机和金属结构影响。对比磁场模长、姿态、车辆转向与位置变化，再决定是否引入磁航向。

### OrientationDeg 的顺序

文件列顺序是 **`yawDeg, rollDeg, pitchDeg`**。在常见自然竖屏方向，yaw 与相对于磁北的方位角有关，横屏时应用可能还会补偿屏幕旋转。roll 对应绕设备 Y 轴，pitch 对应绕设备 X 轴，单位均为度。将它送入惯导代码前，要核对角顺序、正方向、磁北与真北、设备到车体的安装角及 ENU/NED 定义。

`Fix.BearingDegrees` 描述水平运动方向，`OrientationDeg.yawDeg` 描述设备姿态。车辆倒车或手机横向安装时两者可以相差很大。系统姿态可能已经使用同一组 IMU 和磁力计，将其视为完全独立观测会使滤波器过于乐观。

### 有没有气压计、相机或其他传感器

Android 提供某种传感器 API，不等于当前 GNSSLogger 版本已把它写进日志。Google 上述公开表头没有把气压、相机帧或 Wi-Fi 扫描列为必有记录。若设备或其他记录器另存 `Pressure`，需核对字段及单位，Android 常用 hPa。没有相应记录时，无法仅从 `Fix.AltitudeMeters` 还原气压，也不能从姿态角还原相机帧。

## GNSS 与 IMU 对时

### 为什么两个 utcTimeMillis 对不上

按 Google 日志说明，Raw 的 UTC 来自 GNSS 时钟换算，传感器 UTC 可由开机时间与估计的开机 UTC 相加得到，Status 的时间可能取最近一次 GPS 定位。来源、取整和更新时机均有差别。把所有行按 `utcTimeMillis` 相等做连接，可能丢掉高频 IMU 样本，也可能引入误配。

![同一设备上 GNSS 与 IMU 的时间映射](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/GNSS-Fundamentals/assets/gnss-logger/imu-clock.svg)

*图 3　同一设备上 GNSS 与 IMU 的时间映射。*

### 有公共单调时钟时

在同一台手机、同一次开机中，取 Raw 的 `ChipsetElapsedRealtimeNanos` 为 $`e_k`$，取该事件由硬件钟恢复的 GPS 时间为 $`g_k`$。IMU 行的 `elapsedRealtimeNanos` 为 $`e_i`$。这里 $`g_k`$ 对应公共钟事件，不带单颗卫星的 `TimeOffsetNanos`。

```math
\widehat g_i=g_k+a(e_i-e_k).
```

全部使用 ns 时，可先用 $`a=1`$ 做短时映射。若存在稳定漂移，用同一连续段内的多个时间锚点估计斜率和截距。拟合前减去段起点，避免大数精度损失。实时滤波只用当前及过去的锚点，离线复核才可用前后锚点插值。

**示例**　设一条 GNSS 锚点的开机时间是 500.000 s，GPS 周内时为 180140.000 s。某条 IMU 的开机时间为 500.012 s，在单位斜率下它对应 GPS 周内时 180140.012 s。这是人为设置的对时示例，与截图的单行 G01 无关。

1. 以时间戳差统计每个传感器的实际采样间隔和缺口。加速度计与陀螺仪可能异步输出，不按行号配对。
2. 检查相邻锚点的 $`(g_k-g_{k-1})-(e_k-e_{k-1})`$。遇到硬件钟不连续、重启、异常回退或明显突变时分段重建映射。
3. 按 IMU 实际事件时间积分到目标 GNSS 更新时刻。若更新落在两个 IMU 样本之间，按采用的传播模型拆分时间间隔。
4. 公共时间轴只提供对齐基础。芯片时间戳映射误差、传感器内部滤波、杆臂和安装角都可能表现成额外时延，应结合动态数据验证。应用收到回调的时间也可能晚于采样时间。

### 缺少 ChipsetElapsedRealtimeNanos 时

先检查同文件其他 Raw 历元是否有可用锚点。若仅 `Fix` 同时保存 Unix 时间和单调时间，可用它建立较粗的时间桥接，再核对 GNSS 时间与系统时间的差异。若只有 UTC 毫秒，则保留较大的对时不确定度，切勿给尾数补零后声称达到纳秒精度。

车载测试可在加减速和转弯段检查剩余时延。例如 15 m/s 下的 50 ms 时间错位对应约 0.75 m 的沿轨位移。匀速直行时，恒定的沿轨杆臂和时间误差可能难以分离。宜先测量杆臂和安装角，再用独立动态路段验证结果。

## 质量检查与实验对比

### 先解释数据缺失，再比较定位结果

| 发现的现象 | 优先检查 |
|---|---|
| 伪距出现接近 300 km 的整倍数跳变 | 整数毫秒模糊、同步状态或时间回绕 |
| 多星同历元整体跳变 | `HardwareClockDiscontinuityCount`、公共钟偏、周号和长整数精度 |
| 单星 ADR 突变，其他星正常 | 复位、周跳、半周状态或同一频段的跟踪属性切换 |
| 相位差分与多普勒大小相近、符号相反 | 是否漏掉 `D = −PRR / λ` 的负号 |
| Raw 有 ADR，RINEX 的 L 列却为空 | ADR 有效位、半周策略、转换器频段支持、OBS 列顺序和 LLI |
| Status 上星很多，PPP 可用星很少 | 按卫星去重，再逐级检查完整卫星时间、有效相位、星历与偏差覆盖 |
| 手机静止时加速度存在约 9.8 m/s² | 当前记录是否为包含重力项的加速度计输出 |
| IMU 与 GNSS 时间差逐渐增大 | 系统 UTC 校时、开机时间映射斜率、时钟重置及各传感器时间戳来源 |

### MI 8、MI 11 与 GEO++ 如何公平比较

固定采集条件，尽量使用相同时间窗、天线朝向、星座、频段和跟踪属性。若无法同时采集，应单独说明场景与可见卫星的差异。先比较同一手机上不同导出路径，再比较不同手机，避免把硬件能力与软件筛选混在一起。

| 指标 | 建议口径 |
|---|---|
| 记录覆盖 | 按标签统计行数、起止时刻、采样间隔中位数、95% 分位和最大间隔。Raw 另报时钟事件数 |
| 码可用率 | 同一目标信号中，可形成有效伪距的记录数 / 该信号 Raw 记录数 |
| 相位有效率 | 同一信号中 `VALID` 置位且 ADR 为有限值的记录数 / 该信号 Raw 记录数 |
| 半周与弧段 | 分别报已解、未解和未知比例，另报连续弧段时长中位数及每卫星小时的断弧次数 |
| 转码保留率 | 对齐历元、卫星和属性后，RINEX 保留的有效 C/L/D/S 数 / 输入中满足相应转码条件的数量，逐项计算 |
| 定位表现 | 同一参考轨迹与杆臂基准下，统计水平与垂向 RMSE、P95、可用率和最长中断。区分共同历元精度和全程覆盖率 |

RINEX 对比时先读 `SYS / # / OBS TYPES`，按 16 字符字段解析观测值及 LLI、SSI。完整记录为空、字段为 0、有效位未置和转换器主动剔除，应分别计数。截图中的一个样本只能演示字段含义，无法证明 MI 8、MI 11 或某个应用的定位性能更好。

## 参考资料

- **日志格式与输出**　Google [LOGGING_FORMAT.md](https://github.com/google/gps-measurement-tools/blob/master/LOGGING_FORMAT.md) 给出行标签和示例字段。[GnssLogger 功能说明](https://developer.android.com/develop/sensors-and-location/sensors/gnss-about-latest) 与 [Android 原始 GNSS 观测](https://developer.android.com/develop/sensors-and-location/sensors/gnss) 说明应用及设备支持情况。
- **硬件钟与原始观测**　[GnssClock](https://developer.android.com/reference/android/location/GnssClock) · [GnssMeasurement](https://developer.android.com/reference/android/location/GnssMeasurement) · [卫星时间有效范围](https://developer.android.com/reference/android/location/GnssMeasurement#getReceivedSvTimeNanos()) · [各系统的时间基准](https://gssc.esa.int/navipedia/index.php/Time_References_in_GNSS) · [GPS 与 UTC 时差](https://maia.usno.navy.mil/information/eo-values)。
- **定位与电文**　[Location](https://developer.android.com/reference/android/location/Location) · [GnssStatus](https://developer.android.com/reference/android/location/GnssStatus) · [GnssNavigationMessage](https://developer.android.com/reference/android/location/GnssNavigationMessage) · [NMEA 语句参考](https://gpsd.gitlab.io/gpsd/NMEA.html)。
- **传感器与天线**　[SensorEvent](https://developer.android.com/reference/android/hardware/SensorEvent) · [GnssAutomaticGainControl](https://developer.android.com/reference/android/location/GnssAutomaticGainControl) · [GnssAntennaInfo](https://developer.android.com/reference/android/location/GnssAntennaInfo)。
- **交换格式**　[RINEX 4.02](https://files.igs.org/pub/data/format/rinex_4.02.pdf) 的多普勒符号、观测码和 LLI 定义。[RINEX 3.05](https://files.igs.org/pub/data/format/rinex305.pdf) 的时间系统与观测记录说明。
- **原始笔记**　OneNote「GNSSlogger → GNSS logger learning」和「PPP equations → MI 8 and MI11 comparison」。 [查看原始 G01 截图](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/GNSS-Fundamentals/assets/gnss-logger/onenote-g01.png)。
