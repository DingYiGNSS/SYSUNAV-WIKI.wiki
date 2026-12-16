# 手机原始观测与 GNSS Logger

[GNSS 定位基础](GNSS-Fundamentals#user-content-sidebar-gnss-fundamentals)

### 读 Raw 记录

根据日志开头的 `# Raw,...` 列名解析每行，以「星座 + SVID + 载频或信号码」标识同一条信号。日志版本和设备会影响列是否存在。空列应按缺测保留。

| 字段 | 用途 |
| --- | --- |
| `TimeNanos`、`FullBiasNanos`、`BiasNanos` | Android GNSS 硬件时钟及其偏差，用来估计 GPS 时间，单位为 ns |
| `TimeOffsetNanos`、`ReceivedSvTimeNanos`、`State` | 单条观测相对硬件时钟的时间偏移、卫星时间、同步状态。卫星时间的周期和时标随星座与同步状态而异 |
| `utcTimeMillis`、`HardwareClockDiscontinuityCount` | 前者用于日志时间对齐，后者发生变化时需检查时钟跳变并重建连续历元段 |
| `AccumulatedDeltaRangeMeters`、`AccumulatedDeltaRangeState` | 以米记录的累积相位距离（ADR）及其连续性状态 |
| `PseudorangeRateMetersPerSecond`、`CarrierFrequencyHz`、`Cn0DbHz` | 伪距率、载频和载噪比，可用于多普勒换算及质量检查 |
| `ReceivedSvTimeUncertaintyNanos`、`AccumulatedDeltaRangeUncertaintyMeters` | 卫星时间与 ADR 各自的不确定度。乘光速或除波长可转换单位 |

Android 将 `TimeOffsetNanos` 加到硬件时钟读数后形成当前测量时刻。已有 `FullBiasNanos` 时，可按下式估计自 GPS 时间起点起算的接收时刻。`BiasNanos` 缺失时应结合设备和处理策略决定是否使用 `FullBiasNanos` 单独估计。GPS 周内秒、其他星座的时间系统及按日或按周回绕，需要在计算时间差前对齐。时间差很小时，保留整纳秒的整数精度，待减法完成后再转换为浮点秒。[Android GnssClock](https://developer.android.com/reference/android/location/GnssClock) · [Android GnssMeasurement](https://developer.android.com/reference/android/location/GnssMeasurement)

```math
t_{\mathrm{rx},\mathrm{GPS,ns}}=\mathrm{TimeNanos}+\mathrm{TimeOffsetNanos}-\mathrm{FullBiasNanos}-\mathrm{BiasNanos}
```

### 用原稿的一条 GPS 记录手算

原稿的 `GNSS logger learning` 用了一条 SVID 1、载频约 1575.420030 MHz 的 GPS 记录。将原始时钟值代入并把接收时刻换到 GPS 周内，得到下列结果。

| 时间字段 | 数值（ns） |
| --- | ---: |
| TimeNanos | 4101917000000 |
| FullBiasNanos | −1322268838082589871 |
| BiasNanos 与 TimeOffsetNanos | 0 |
| 接收时刻（GPS 周内） | 180139999589871 |
| ReceivedSvTimeNanos | 180139927177794 |
| 接收时刻减发射时刻 | 72412077 |

这条记录的原始伪距约为 21 708 594.55 m。信号波长为 $`\lambda=c/f`$（本例约 0.190294 m）。将 ADR 除以波长可得到以周表示的相位量。ADR 与 RINEX `L` 的数值变化方向均与距离变化一致。若读取的是 Android 的 `CarrierPhase` 字段，则应按接口定义核对其与 ADR 的相反符号。RINEX `D` 规定接近时为正，安卓伪距率规定远离时为正，因此这里取负号换算。

```math
\begin{aligned}P&=c\left(t_{\mathrm{rx}}-t_{\mathrm{tx}}\right)\\L_{\mathrm{ADR}}&=\frac{\mathrm{ADR}}{\lambda},\qquad D_{\mathrm{RINEX}}=-\frac{\dot P_{\mathrm{Android}}}{\lambda}\\\sigma_{P,\mathrm{svtime}}&=c\,\sigma_{t,\mathrm{sv}},\qquad \sigma_{\mathrm{ADR,cycles}}=\frac{\sigma_{\mathrm{ADR,m}}}{\lambda}\end{aligned}
```

| 原始记录 | 换算结果 |
| --- | --- |
| `AccumulatedDeltaRangeMeters = -1606251.858915` | ADR 换算的相位量约 −8 440 910.65 周 |
| `AccumulatedDeltaRangeUncertaintyMeters = 0.002132589` | ADR 不确定度约 0.0112 周 |
| `ReceivedSvTimeUncertaintyNanos = 23` | 卫星时间不确定度约 6.90 m，仅为伪距误差预算的一项 |
| `PseudorangeRateMetersPerSecond = -523.941975` | RINEX 多普勒约 +2753.33 Hz |
| `AccumulatedDeltaRangeState = 17` | `VALID` 和 `HALF_CYCLE_REPORTED` 置位，`HALF_CYCLE_RESOLVED` 未置位。整周相位处理应按半周未解标记 |

比较 MI 8、MI 11 或不同日志应用时，先匹配同一星座、信号码和时间段，再统计实际存在的 `C`、`L`、`D`、`S` 观测，以及载波连续段和失锁次数。原稿的 GEO++ 与 GNSS Logger 对比用到了 RINEX 文件截图。读相位时须结合文件头、固定列宽和 LLI，以免将空字段或相邻标记误读为有效相位。

## 从 Android 时间戳得到可用伪距

以 API 的硬件钟与接收信号状态为起点。先对接收时间应用单条量测的偏移，再按星座把接收与发射时刻转换至相同时间基准和周期。GPS 的整周、GLONASS 的日内秒及 Galileo 的时标须分别识别。计算完传播时间后做合理距离检查，防止把跨周或跨日误差乘以光速。

码观测质量检查应打印 `ReceivedSvTimeUncertaintyNanos` 和同步状态位，相位质量检查用 `AccumulatedDeltaRangeState`。发生接收机硬件钟重置或 ADR 滑移时，切断对应时间序列或相位弧段。比较 MI8、MI11 或采集 App 时，同步记录 Android 版本、用到的星座、有效相位频点和连续历元数，避免把 App 转换损失归因于手机硬件。

## OneNote 来源

- **GNSSlogger** → 「GNSS logger learning」
- **PPP equations** → 「MI 8 and MI11 comparison」中的 GNSS 记录
