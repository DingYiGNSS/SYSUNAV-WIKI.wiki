# GNSS 高精度增强服务与改正数获取指南

**Galileo HAS · JPL GDGPS · QZSS CLAS · MADOCA-PPP · 北斗 PPP-B2b · CNES / IGS RTS**

本章是实时产品目录第 3 项，汇总高精度增强服务的获取、解码、时间标签、卫星轨钟和实验回放，并纳入 Galileo HAS 接收与原始数据索引。

[返回实时产品与电离层](Real-Time-Products-and-Ionosphere) · [广播星历与改正](GNSS-Broadcast-Ephemeris-and-Corrections) · [UCUD、IF 与 DCB/OSB](PPP-UCUD-IF-and-DCB-OSB) · [GNSS 信号与 RINEX](GNSS-Signals-and-RINEX)

> **核查日期：2026-12-17**
>
> 本文对照服务规范、接口控制文件（ICD）、运营公告、产品流表和原始学习笔记。涉及实时挂载点时，区分官方目录、论文实例和本地观测。未用账号登录各 caster，也未现场接收卫星信号。实际在线状态、可用星座和延迟以采集当天的源表与报文为准。

**按实验目的选择入口**

| 实验任务 | 建议先看 | 首先确认 |
| --- | --- | --- |
| 珠海、香港或国内车载手机 PPP | [HAS](#3-galileo-has)、[GDGPS](#4-jpl-gdgps)、[PPP-B2b](#7-北斗-ppp-b2b) | 设备实际跟踪的码型、能否取得改正流、是否位于规范服务区 |
| 日本境内厘米级 PPP-RTK | [CLAS](#5-qzss-clas) | 区域网格与参考框架是否匹配 |
| 亚太区域海上、跨区域 PPP | [MADOCA-PPP](#6-qzss-madoca-ppp) | L6E 接收、北斗报文版本、是否另有试验电离层数据 |
| 多星座实时 PPP-AR、VTEC 对照 | [CNES 与 IGS RTS](#8-cnes-与-igs-rts) | 码/相位偏差、整数标志、天线参考点 |
| HAS、GDGPS 与事后精密产品互比 | [轨道和钟差统一](#9-轨道和钟差统一) | 匹配广播星历、统一 APC/CoM、信号基准与时间系统 |
| 复现实验并记录真实延迟 | [采集与回放](#10-采集与回放) | 同时保存原始报文、参考历元和本机接收时刻 |

## 1 原笔记逐项核查

| 原笔记中的判断 | 核查结果 | 建议采用的表述 |
| --- | --- | --- |
| 以上产品都属于星基增强 | **需分类** | HAS、CLAS、MADOCA-PPP、PPP-B2b 有卫星播发链路。本文讨论的 JPL、CNES 实时流通过互联网分发。它们可服务于相似的定位算法，但获取方式不同 |
| BNC 可接收 HAS IDD，挂载点为 `SSRA00EUH0` | **有实证，接入信息需复核** | 论文记录了该流。BNC 是客户端，GSC 提供服务与授权。以 GSC 授权邮件、相应 IDD ICD 和当日源表为准，见[第 3 节](#3-galileo-has) |
| JPL 11/12 为 GPS＋Galileo，21/22 为 GPS＋GLONASS，均为 1 Hz | **JPL 确认，目录有差异** | JPL 流表支持该说法。IGS 汇总表将 11/12 列为 GPS，需要按实际报文确定 Galileo 是否可用，见[第 4 节](#4-jpl-gdgps) |
| GDGPS 没有偏差改正 | **限于指定流** | 这四条 JPL 公开流列为轨道与钟差，未列配套码或相位偏差。不能据此概括全部 GDGPS 产品，也不能令实际硬件偏差为零 |
| HAS 支持 L2P，所以把 `C2P` 全部改为 `C2W` | **不成立** | HAS 接口信号标识、实际播发的偏差和 RINEX 跟踪属性分开核对。初始服务公开性能报告列出 GPS L1 C/A 与 L2 CL |
| GLONASS G1P 对应 `C1C` | **错误** | G1 C/A 对应 `C1C`，G1 P 对应 `C1P`，G2 P 对应 `C2P`。旧表的文字与代码冲突，不能靠改一个字符判定 JPL 实际钟基准 |
| HAS 与 CNES 轨道一律为 IF APC | **范围过宽** | HAS 按其接口处理 IF 天线相位中心。IGS 流名 `SSRA` 表示 APC，`SSRC` 表示 CoM。单凭 `SSRA` 不能推出具体参考信号对 |
| SP3 钟一律再加相对论项，OSB/DCB 很小可忽略 | **需纠正** | SP3 是文件格式。核对产品与函数是否已含周期相对论项，统一后只计一次。1 ns 已约为 0.30 m，做钟差互比、SISRE 或融合时要核查偏差基准 |
| JAXA 老 FTP 目录可作为 MADOCA-PPP 实时入口 | **已过时** | QZSS 的业务播发、互联网试验分发和 JAXA 分析产品是三条不同的数据路径。2026 年另有产品调整和北斗报文升级 |
| 截图里所有精度均可按动态 95% 排序 | **不可直接比较** | HAS 初始服务典型值、完整服务目标、CLAS 首次固定时间及其他 PPP 收敛时间定义不同，见[第 2 节](#2-改正内容与性能口径) |

## 2 改正内容与性能口径

### 2.1 哪颗星播发，改正哪些星

本文关注高精度 PPP、PPP-AR 和 PPP-RTK 使用的状态空间改正（SSR）。传统航空 SBAS（如 WAAS、EGNOS、BDSBAS）有独立的完好性与服务规范。**能接收到增强信号、能获得某颗星的有效改正、能在用户所在地达到规定性能，是三个不同条件。**

G、R、E、C、J 分别表示 GPS、GLONASS、Galileo、北斗、QZSS。以下频率指增强报文的下行载频，与参与定位的观测频率分开。

| 服务 | 报文从哪里来 | 主要改正对象 | 主要适用区域与定位方式 |
| --- | --- | --- | --- |
| Galileo HAS | Galileo E6-B，1278.75 MHz，或 GSC IDD | E、G | 全球分发，初始服务有性能适用区限制，PPP |
| JPL GDGPS 公开流 | IGS 产品 caster，Ntrip / RTCM 3 | 11/12 为 G、E，21/22 为 G、R，按 JPL 目录 | 全球互联网用户，实时 PPP |
| QZSS CLAS | QZSS L6D，1278.75 MHz | 业务规范列 G、J、E | 日本规定区域，区域 PPP-RTK |
| QZSS MADOCA-PPP | QZSS L6E，1278.75 MHz，另有 L6D 试验电离层信息 | G、R、E、J、C，依报文版本和掩码 | 亚太及周边海域，广域 PPP |
| 北斗 PPP-B2b | BDS-3 GEO，PPP-B2b I 分量，1207.14 MHz | C、G，依有效掩码 | 中国及周边，区域 PPP |
| CNES CNE00 | IGS RTS，Ntrip / RTCM SSR 或 IGS SSR | G、R、E、C，偏差覆盖另查 | 实时 PPP、PPP-AR 及电离层对照 |

### 2.2 可以直接送进解算器的改正数

“有”表示相应服务或流定义中提供该类改正。单星、单信号能否使用，要检查掩码、状态、有效期和星历匹配。“未列”表示本表对应的常规业务或流表没有列出，不代表不存在试验消息。

| 服务 | 轨道 / 钟差 | 码偏差 | 相位偏差 | 电离层 | 对流层 | 其他重要信息 |
| --- | --- | --- | --- | --- | --- | --- |
| HAS 初始服务 | 有 | 有 | ICD 有定义，常规初始服务不预设可用 | 未列常规区域改正 | 未列 | Mask ID、IOD Set ID、有效期、不可用标志 |
| JPL 四条 SSRA 流 | 有 | 未列 | 未列 | 未列 | 未列 | RTCM SSR 的星历关联、解编号和更新间隔 |
| CLAS | 有 | 有 | 有 | 区域 STEC、格网或大气消息 | 区域改正 | 网络 ID、网格、URA、相位不连续指示 |
| MADOCA-PPP | 有 | 有 | 有 | 另有广域试验信息 | 不预设 CLAS 式格网 | 掩码、URA、改正历元及版本 |
| PPP-B2b v1.0 | 有 | 按信号提供 DCB | 未列 | 未列 | 未列 | 卫星掩码、IOD、URAI |
| CNES CNE00 | 有 | 有 | IGS 表列 G、E、C | 全球 VTEC 球谐模型 | 未列 | 卫星偏航、整数与宽巷一致性标志 |

**怎样理解这些差别？** 只有轨道与钟差时，仍需解决观测信号与卫星钟之间的码基准问题。有相位偏差时，还要核对相位连续性、钟产品配套关系及整数基准，方可尝试固定模糊度。区域 STEC 和对流层改正依赖用户位置，不能直接移用到另一国家或远离原网格的地点。

### 2.3 更新间隔、有效期和实际延迟

| 服务 | 轨道 / 钟差 | 其他信息 | 数字的适用范围 |
| --- | --- | --- | --- |
| HAS | 约 50 s / 10 s | 所引实测中掩码、轨道和偏差块约 50 s | [实测文献](https://doi.org/10.1007/s10291-023-01555-w)的播发模式。实时读取消息中的有效期，不把 E6-B 每秒一页当成每秒一套轨钟 |
| JPL 11/12/21/22 | 1 s / 1 s | 配套 BCEP 流标称每 5 s | [JPL 源表](https://sideshow.jpl.nasa.gov/pub/JPL_GNSS_Products/README/RealTimeStreamIDs.html)列出的流更新率。星历重发不代表每 5 s 换一次星历 |
| CLAS | 30 s / 5 s | 通常码、相位和大气项 30 s | [L6-008](https://qzss.go.jp/en/technical/download/pdf/ps-is-qzss/is-qzss-l6-008.pdf) 表 4.1.1-2、3 中，独立轨道、钟消息标称有效期分别为 60 s、10 s |
| MADOCA-PPP | 30 s / 5 s | 码、相位偏差 30 s | [MDC-003](https://qzss.go.jp/en/technical/download/pdf/ps-is-qzss/is-qzss-mdc-003.pdf) 的历史配置，供旧数据复现。新数据查 MDC-005 与实收字段 |
| PPP-B2b | 常见 48 s / 6 s | 轨道、钟差、DCB、URAI 标称有效期依次为 96、12、86400、96 s | [播发实例](https://www.mdpi.com/2072-4292/17/21/3522)与 [ICD 表 6-12](https://www.beidou.gov.cn/xt/gfxz/202008/P020200803362062482940.pdf) 分列。86400 s 是有效期 |
| CNES CNE00 | IGS 表列流更新 5 s | VTEC 60 s | [IGS RTS 产品表](https://rts.igs.org/rts/products/)列出该流的更新信息，各子消息另查 |

### 2.4 截图中的精度和收敛时间应该怎样引用

| 服务与依据 | 水平 / 垂直 | 时间指标及前提 |
| --- | --- | --- |
| [HAS SDD v1.0 附录 E，表 12–13](https://www.gsc-europa.eu/sites/default/files/sites/all/files/Galileo-HAS-SDD_v1.0.pdf#page=44) | E 单系统 ≤25 / 30 cm，E＋G ≤15 / 20 cm | **静态典型值，第 68 百分位**，规定的开阔环境、用户算法及服务区统计。旧图的 20 / 40 cm、300 s 属于[完整服务 SL1 的 95% 精度与收敛目标](https://www.gsc-europa.eu/sites/default/files/sites/all/files/Galileo-HAS-SDD_v1.0.pdf#page=12)，不能当作当前各地动态保证 |
| [CLAS，PS-QZSS-003 第 6 章](https://qzss.go.jp/en/technical/download/pdf/ps-is-qzss/ps-qzss-003.pdf?t=1676424083242#page=31) | 动态 ≤12 / 24 cm，95% | TTFF ≤60 s（95%），从接收增强信号到第一次整周固定解 |
| [MADOCA-PPP，PS-QZSS-003 第 10 章](https://qzss.go.jp/en/technical/download/pdf/ps-is-qzss/ps-qzss-003.pdf?t=1676424083242) | 水平 ≤30 cm、垂直 ≤50 cm（95%）作为收敛判据 | 规定条件下收敛时间 ≤1800 s。按[规范页](https://qzss.go.jp/en/technical/ps-is-qzss/ps-is-qzss.html)确认所测日期适用的章节与星座阶段 |
| [北斗公开服务性能规范 v3.0 表 6-2](https://www.beidou.gov.cn/xt/gfxz/202105/P020210526216231136238.pdf#page=31) | C 单系统 ≤30 / 60 cm，C＋G ≤20 / 40 cm，95% | 分别 ≤30 min 和 ≤20 min。双频、10° 截止高度角等规定条件，首次达标后须持续 5 min |
| [GDGPS 轨钟产品说明](https://gdgps.jpl.nasa.gov/products/orbit-clock-corrections.html) | 官方给出的卫星轨道精度与用户定位精度属于不同指标 | 不将卫星轨道 3D RMS 填入用户水平或垂直精度栏 |

**原图中的 1695、448 和 462 bit/s 怎样理解？** 这些数字统计的字段不同。按各自接口文件拆开后，更容易确定解码器该取哪些位。

| 链路 | 帧或页中的位数 | 对截图的判读 |
| --- | --- | --- |
| QZSS CLAS / MADOCA-PPP | L6 每条消息 2000 bit，含 49 bit 头、1695 bit 数据区、256 bit 纠错码 | 1695 为数据区长度，仍包含消息结构开销 |
| Galileo HAS | E6-B 每秒最多 448 bit HAS 页，其中页头 24 bit、页内容 424 bit | 448 为单颗播发星的 HAS 页速率，恢复完整消息还受分块与丢页影响 |
| 北斗 PPP-B2b | 每秒 1000 个信道符号。纠错编码前 486 bit，含 6 bit 类型、456 bit 消息数据和 24 bit CRC | 462 为类型加消息数据，包括类型字段，真正消息数据区为 456 bit |

评估链路时另报完整改正首次可用时间、实际接收字节数与中断时间，不能从载荷位数直接推算 PPP 收敛速度。

## 3 Galileo HAS

**Galileo High Accuracy Service** 提供对 Galileo 和 GPS 广播星历的精密改正。使用者可以从卫星 E6-B 接收，也可以通过互联网数据分发接口（Internet Data Distribution，IDD）取得改正。两种途径面向同一服务，但传输格式、丢包和到达时间可能不同。可用来研究传输链路差异，不宜作为两个独立分析中心参与融合。

### 3.1 实时接收和历史数据

| 方式 | 获取步骤 | 需要保存的内容 |
| --- | --- | --- |
| E6-B 星播 | 使用能跟踪 E6-B 并导出 HAS 页或解码结果的接收机。先检查设备是否开放原始页输出，再按 SIS ICD 恢复完整消息 | 接收时间、播发卫星、原始页、页恢复状态、Mask ID、IOD Set ID |
| IDD 互联网 | 注册 GSC 账号，在 [HAS IDD 页面](https://www.gsc-europa.eu/galileo/services/galileo-high-accuracy-service-has/internet-data-distribution)单独申请服务。获批后按邮件配置 Ntrip v2 客户端、TLS、主机、端口和挂载点 | 原始 RTCM 数据、消息类型、卫星号、参考历元及解码完成时间 |
| 实验回放 | [GSC 参考用户算法与测试数据](https://www.gsc-europa.eu/news/galileo-has-reference-user-algorithm-sw-its-user-manual-and-test-data-now-available)可用于算法核验。[Zenodo 的 2024 年欧洲样本](https://zenodo.org/records/13784904)的索引列有配套 RINEX 与 HAS 文件，未实际下载核验 | 核对覆盖日期、采样间隔和时间标签。样本不保证覆盖任意指定实验日 |

原笔记中的 `ntrip.gsc-europa.eu` / `SSRA00EUH0` 有[公开研究实例](https://www.mdpi.com/2072-4292/16/21/4008)支持。BNC 是一种可选客户端。GSC 账号与 IGS 产品 caster 账号独立。不要把 BKG 的端口设置直接复制给 GSC。

### 3.2 改正目标与码偏差

按 [HAS SIS ICD v1.0](https://www.gsc-europa.eu/sites/default/files/sites/all/files/Galileo_HAS_SIS_ICD_v1.0.pdf) 第 7 章、[初始服务说明](https://www.gsc-europa.eu/galileo/services/galileo-high-accuracy-service-has)和 [2026 年第三季度性能报告](https://www.gsc-europa.eu/sites/default/files/sites/all/files/Galileo-HAS-Quarterly-Performance_Report-Q3-2026.pdf)分开读取以下三类信息。

| 系统 | 目标广播星历及匹配标识 | 广播参考组合的常用表述 | 初始服务公开报告中的码偏差 |
| --- | --- | --- | --- |
| GPS | LNAV，按 IODref 核对 IODE / IODC | L1 C/A 与 L2 P(Y) | L1 C/A（`C1C`）、L2 CL（`C2L`） |
| Galileo | I/NAV，核对 IODnav | E1 与 E5b | E1-C（`C1C`）、E5a-Q（`C5Q`）、E5b-Q（`C7Q`）、E6-C（`C6C`） |

**读表时分清三个问题。** 广播星历类型决定从哪条导航电文起算。轨道参考组合决定用哪组天线偏移。消息内的信号掩码决定当前能改正哪一条观测。文献中对 GPS 参考组合的 `C1C/C2P` 写法，并不能证明每个 IDD 历元都含 `C2P` 偏差。接口中能编码的信号也可能多于常规服务的考核信号。

针对手机 GPS L1/L5，若实收只有 `C1C` 和 `C2L` 码偏差，不能把 L2 偏差套到 `C5Q`。可用配套的外部有序 DSB 转换到 L5，先核验钟基准与不确定度，或单独对缺少偏差的观测作处理。对 Galileo `C5X` 也不能默认套用 `C5Q`。



### 3.3 覆盖与珠海车载应用

[HAS SDD v1.0 第 3.1 节](https://www.gsc-europa.eu/sites/default/files/sites/all/files/Galileo-HAS-SDD_v1.0.pdf#page=27)将南纬 60° 至北纬 60° 之间、东经 90°–180° 和西经 125°–180° 两个经度带内的区域排除在初始服务最低性能承诺之外。**珠海和香港位于该排除区。** 当地仍可接收或使用有效改正。IDD 可解决设备不支持 E6-B 的问题，不能改变用户所在地的最低性能适用范围。

做本地实验时，逐历元统计可跟踪卫星、轨钟均有效卫星、具有匹配码偏差的信号及最终参与解算的卫星。这样可以分辨定位中断源于遮挡、改正缺失还是信号不匹配。

### 3.4 接收机日志解码与 HASlib 检查

接收机路线保留原始 SBF（或设备实际输出格式）、导航记录和接收机固件信息。先确认设备能输出 E6-B 原始页或已解码的 HAS 消息；若只提供最终 PVT，无法核对逐星轨钟改正。

原有 HASlib 学习记录采用 Python wheel 和 HAS_Converter.py，将 SBF 转成 RTCM，再通过本机 TCP 端口送入 BNC。旧环境曾使用 HASlib 1.0.2 和端口 6947，这些仅作为历史复现线索。使用前记录包版本、输入/输出格式、监听方向及客户端配置，并以当前版本短段试运行确认数据流向。导出的文件时间或文件修改时间可能反映转换时刻，应从消息字段读取 GNSS 时间和产品参考历元。

转换后逐消息检查原始日志与 RTCM 的卫星号、产品历元、IOD、轨道/钟差改正及偏差字段。分别记录接收时刻、解码完成时刻和首次可用时刻。对 E6-B 采集，另统计页接收数、消息 ID、组装成功数、缺页与掩码覆盖。校验通过且字段可解析之后，再接入 PPP 用户算法。

### 3.5 IDD 与 E6-B 两条路线的对照

同一试验若同时接收 IDD 与 E6-B，按产品参考历元和卫星集合配对，比较报文完整率、组装完成时刻、改正龄期、IOD 与逐星数值。文件落盘时刻不作为产品时间。两条路线可能有不同丢包和到达时延；来自同一 HAS 服务的两份流是传输路径对照，不能视为两个独立产品中心做融合。

解码后任选一颗 GPS 和一颗 Galileo 卫星，核对所用导航电文族、IOD、HAS 掩码、轨道钟差更新时间和码偏差。先比较恢复的卫星位置和钟差，再比较用户观测残差，可以区分传输解码问题和 PPP 建模问题。

### 3.6 HAS 接收机与数据批次索引

OneNote 记录了 2022 年 7—11 月、2023 年 7 月 19 日至 8 月 15 日、2024 年 5 月 7 日至 14 日附近的低成本接收机日志，以及其他 HAS IDD 批次。批次日期只是查找线索，不能推定每个文件完整。索引每个文件的接收机和天线型号、固件、首末观测历元、采样间隔、SBF/观测文件、HAS 来源、解码器版本、有效产品覆盖与中断区间。

已有候选对照包括 OEM7 Track 2、OEM7 Track 3 和 Mosaic Track 3。确认它们是否为同日、同轨迹且时段重叠后，再做接收机对照。比较应先固定同一套观测和解算配置换产品，再固定产品换接收机；需要时按[低成本接收机 HAS 实验索引](HAS-Low-Cost-Receiver-Experiment)核对文件时间和条件。

## 4 JPL GDGPS

GDGPS（Global Differential GPS）由 JPL 提供实时 GNSS 产品。其[系统产品说明](https://gdgps.jpl.nasa.gov/products/orbit-clock-corrections.html)覆盖多个星座，科研中常用的 IGS 公开挂载点仅是其中一部分。下表依据 [JPL 实时流目录](https://sideshow.jpl.nasa.gov/pub/JPL_GNSS_Products/README/RealTimeStreamIDs.html)，并与 [IGS RTS 汇总表](https://rts.igs.org/rts/products/)交叉核对。

| 完整挂载点 | JPL 说明 | 标称更新 | 实验用途 |
| --- | --- | --- | --- |
| `SSRA11JPL0`、`SSRA12JPL0` | GPS＋Galileo 轨道及钟差 | 1 s | 与 HAS 做 G/E 同星比较。IGS 汇总表只标 G，须解码确认 E |
| `SSRA21JPL0`、`SSRA22JPL0` | GPS＋GLONASS 轨道及钟差 | 1 s | 验证 R 系统及多星座扩展。与第一组的 GPS 有重叠 |
| `BCEP01JPL0`、`BCEP02JPL0` | GPS、GLONASS、Galileo F/NAV 与 I/NAV 广播星历 | 5 s | 为 SSR 恢复提供候选星历，逐星按 IOD 和导航消息类型匹配 |

**实时获取。** 从 [IGS RTS 用户入口](https://www.igs.org/rts/user-access/)进入 [BKG 注册页](https://register.rtcm-ntrip.org/cgi-bin/registration.cgi?mod=register)，选择 IGS Products 产品 caster。使用 [BNC](https://igs.bkg.bund.de/ntrip/bnc) 或其他 Ntrip 客户端连接 `products.igs-ip.net`。BKG 公布端口 2101 和 443（TLS）。先获取源表，再按完整名称选择轨钟流和广播星历流。

**冗余与独立性。** JPL 将 11/12、21/22、01/02 分别说明为名义等价、独立生产的冗余对。同一产品体系的冗余输出可能共享观测和模型。建议指定主流、备流，保存切换时间和钟跳。未经相关性分析，不将两路当作统计独立的观测重复加权。

**如何实测星座。** 对 `…JPL0` 的 RTCM SSR 可先查以下消息号。应读取实际卫星体和改正历元，不能仅用是否收到某个消息头判断整星座可用。

| 系统 | 轨道 / 钟差 / 轨钟合并 | 码偏差消息 | 额外检查 |
| --- | --- | --- | --- |
| GPS | 1057 / 1058 / 1060 | 1059 | 对比 11 与 21 的同星同历元改正 |
| GLONASS | 1063 / 1064 / 1066 | 1065 | 21/22 核查时间系统、星历与 FDMA 频率通道 |
| Galileo | 1240 / 1241 / 1243 | 1242 | 检查 11/12 是否实际包含 E 星，以及这些星是否能匹配广播星历 |

JPL 产品说明给出 4–6 s 的延迟规格。通过第三方 caster、无线网络和本地解码后，用户实测可能更长。对指定日期的历史 JPL 流，本文未确认覆盖全部时段的公开逐包归档，复现实验宜优先使用当时自录数据。

若某段 11/12 仅有 GPS，按该时段的 GPS 结果统计并标记 Galileo 缺测。源表显示星座与程序未解出星座时，还应排查解码器是否支持合并消息。上述消息号不能直接用于判定 IGS SSR 4076 子类型。

**原笔记的参考码如何保留？** GPS `C1W/C2W`、Galileo `C1X/C7X` 可作为原实验的待核假设。JPL 公开挂载点目录没有完整列出这些信号码。GLONASS 行应保留“G1 C/A 或 G1 P 待核”的标记。[RINEX 4.02](https://files.igs.org/pub/data/format/rinex_4.02.pdf#page=30)可解释每个码的含义，但不能单凭 RINEX 标签推断产品采用了哪组钟参考信号。

## 5 QZSS CLAS

CLAS（Centimeter Level Augmentation Service）主要面向日本境内的 PPP-RTK。日本区域参考站网提供大气与偏差约束。对于处于有效区域的用户，这些信息能帮助分离电离层、对流层和模糊度，缩短首次固定时间。

**获取与使用**

1. 实时使用支持 CLAS 解码的 QZSS L6D 接收机。若要自行解算，确认设备能导出原始 L6 帧或完整 Compact SSR 消息，只输出 NMEA 坐标不足以复算。
2. 后处理进入 [QZSS CLAS 公开归档](https://sys.qzss.go.jp/dod/en/archives/clas.html)，选择日期及对应卫星数据。将同时间段的用户观测、广播星历和 L6 文件配齐。
3. 根据用户近似位置选择有效网络与网格，检查区域掩码、参考历元和质量指标，再作空间插值。跨网络边界时记录网络编号、偏差与相位连续性。

| Compact SSR 消息 | 关键内容 |
| --- | --- |
| MT4073 子类型 1 | GNSS、卫星、信号与单元掩码 |
| 子类型 2、3、11 | 轨道、钟差及组合改正 |
| 子类型 4、5、6 | 码偏差、相位偏差或两者合并 |
| 子类型 7 | 用户测距精度指标 URA |
| 子类型 8、9、12 | 斜电离层、格网及大气改正。不同播发配置可能采用不同组合 |
| 子类型 10 | 服务信息 |

[CLAS 2026 年公告](https://qzss.go.jp/en/overview/notices/is-qzss_260327.html)列出 4 月 1 日的框架切换安排，由 GEONET F5 的 ITRF2014（IGb14）转向 F5.1 的 ITRF2020（IGb20），提示约 1–2 cm 系统差异。跨期评估须统一坐标框架和历元。在中国即使能跟踪某颗 QZSS 卫星，也不能直接将日本网格用于当地 PPP-RTK。

## 6 QZSS MADOCA-PPP

MADOCA 是多星座轨道和钟差确定技术及相关产品系列。MADOCA-PPP 指 QZSS 提供的广域增强服务。实际找数据时，先确定需要**当时用户收到的增强报文**，还是事后生产的精密轨钟与偏差文件。

| 数据来源 | 获取入口 | 具体内容与限制 |
| --- | --- | --- |
| 卫星实时接收 | 支持 MADOCA-PPP 的 QZSS L6 接收机 | L6E 提供广域轨钟与偏差。另有指定 L6D 的广域试验电离层消息，按服务区与 PRN 选择 |
| 互联网实时试验 | [官方申请说明](https://qzss.go.jp/en/technical/dod/madoca/madoca_internet_distribution.html) | 面向研发测试的单位、研究机构及高校。经官网联系表提交单位、国家、地址、联系人、机构邮箱和用途，获批后使用 Ntrip。原则上每机构一个账号，按财年续期 |
| 历史播发报文 | [MADOCA-PPP 官方 L6 归档](https://l6msg.go.gnss.go.jp/) | 按卫星分小时提供二进制文件。归档页列 L6E PRN 204–207、209–211，L6D PRN 200、201。L6D 的不同 PRN 对应区域可能不同 |
| JAXA 分析产品 | [JAXA MADOCA 产品页](https://ssl.tksc.jaxa.jp/madoca/public/public_index_en.html)与[产品归档](https://mgmds01.tksc.jaxa.jp/) | 按产品系列与 GPS 周查询精密轨道、钟及偏差。此类数据可作事后对照，不能恢复当时链路延迟 |

### 6.1 2026 年版本与产品调整

- **北斗增强报文。** [QZSS 11 月 20 日公告](https://qzss.go.jp/en/overview/notices/madoca_261120.html)及[11 月 30 日实施确认](https://qzss.go.jp/info/information/madoca_261130.html)说明，**从 2026 年 11 月 27 日起**，L6E 与互联网分发切换到 IS-QZSS-MDC-005 的北斗增强格式。旧图只列 G、R、E、J 已不完整。处理跨切换日数据，按新旧规范检查卫星掩码、卫星编号和解码器支持。该事件描述的是增强消息格式，不能由此推断北斗全星座统一更换 PRN。
- **广域电离层。** [QZSS 规范页](https://qzss.go.jp/en/technical/ps-is-qzss/ps-is-qzss.html)仍将相关数据列为试验服务，正式业务及覆盖以公告为准。L6D 上的 CLAS 与 MADOCA-PPP 试验消息需按播发卫星和服务标识区分。
- **JAXA 旧产品。** [JAXA 新闻页](https://ssl.tksc.jaxa.jp/madoca/public/public_news_en.html)说明原实时推流已于 2021 年 3 月底停止，2026 年 4 月起调整 Rapid（jxr）、Ultra-rapid（jxu）及原实时产品归档供应，旧档仍可查。自 GPS 周 2430（2026-08-02）起，JAXA Final 偏差改用 Bias-SINEX OSB，原 FCB 产品停发。旧 FTP 树只宜作为历史检索线索。

### 6.2 怎样避免把 CLAS 与 MADOCA-PPP 混用

两者都使用 QZSS L6 和紧凑型 SSR 消息。识别时同时检查 L6D/L6E、PRN、消息服务标识与规范版本。CLAS 的网络号和网格与日本区域数据绑定。MADOCA-PPP 主要使用广域改正，区域电离层可用性需另判定。若只拿到 L6E 轨钟与偏差，应按实际输入处理，不能为其自动补上 CLAS 的大气改正。

## 7 北斗 PPP-B2b

北斗三号 PPP-B2b 通过 GEO 卫星播发精密单点定位改正。依据[北斗公开服务性能规范 v3.0 第 6 章](https://www.beidou.gov.cn/xt/gfxz/202105/P020210526216231136238.pdf#page=29)，服务区域为北纬 10°–55°、东经 75°–135° 的中国及周边区域，珠海位于该范围内。接收机规格中的“支持 B2b 测距”还不足以判断能否输出 PPP-B2b 增强消息，采购或搭建实验前应核对厂商的原始导航电文、PPP-B2b 日志及解码接口。

### 7.1 实时和离线获取

- **实时。** 选择支持 PPP-B2b 增强解码或原始电文导出的板卡与天线。记录 GEO 消息来源、服务状态、接收时刻和原始帧，同时记录 BDS B1C 的 CNAV1 与 GPS LNAV 广播星历。手机缺少对应链路时，可用外接板卡将改正转发给手机端算法。
- **离线。** [BDSet 数据集](https://doi.org/10.57760/sciencedb.cast.00009)及其[数据说明论文](https://doi.org/10.1038/s41597-026-07032-6)提供自 2023 年起的研究数据，具体日期以仓库为准。若要验证自己的解码器，取 Level 0 或 1。若要复核 IOD 与轨钟恢复，取 Level 2 并配广播星历。若只比较恢复后的轨道、钟和偏差，可直接读 Level 3 的 SP3、CLK、BSX。
- **回放限制。** Level 3 已恢复了产品。不能再把其中的轨钟当作增量叠加一次，也不能据产品历元反推某台接收机的真实到达延迟。

### 7.2 消息类型与配对条件

按 [PPP-B2b SIS ICD v1.0](https://www.beidou.gov.cn/xt/gfxz/202008/P020200803362062482940.pdf) 第 6–7 章整理。

| 类型 | 内容 | 关键检查 |
| --- | --- | --- |
| MT1 | 卫星掩码 | 建立卫星槽号、掩码序号与实际卫星的映射，跟踪 IODP |
| MT2 | 轨道改正、URAI | 按卫星读取 IODN、IOD Corr 及径向、沿轨、法向改正 |
| MT3 | 分信号差分码偏差 DCB | 检查信号标识与实际掩码。不能假设所有有轨钟的 GPS 和北斗信号都有对应 DCB |
| MT4 | 钟差改正 | 结合当前掩码确定卫星，按 IOD Corr 关联轨道 |
| MT5 | URAI | 精度分级与质量筛选 |
| MT6、MT7 | 轨钟组合消息 | 同样逐星检查 IOD、时间和不可用标志 |

**配对顺序。** 先确认服务状态、CRC、IOD SSR 与相关掩码版本有效。再用 IODN 找到对应广播星历，按同星的 IOD Corr 配对轨道与钟差。轨道和钟差可以来自不同历元，但各自都要在有效期内，且关联版本必须匹配。例如钟差只老了 2 s、轨道老了 30 s，两者都在标称有效期内，若 IOD Corr 不同，仍不能拼接。

### 7.3 与 HAS 最易混淆的三个符号

以下使用各自**原生电文**的定义。设 $`\mathbf r_b,\delta t_b`$ 是各自规范要求的广播星历位置和钟差，$`c`$ 为光速。钟差以秒表示，轨道和钟改正字段解码为米。不同协议中同名变量的物理方向可能不同。

| 对象 | Galileo HAS SIS ICD 式（22）–（25） | PPP-B2b ICD 式（7-1）、（7-5）、（7-10） |
| --- | --- | --- |
| 轨道 | $`\mathbf r_H=\mathbf r_b+R_{NTW}\,\delta\mathbf R_H`$ | $`\mathbf r_B=\mathbf r_b-R_{RAC}\,\delta\mathbf O_B`$ |
| 卫星钟 | $`\delta t_H=\delta t_{\rm poly}+\Delta t_{\rm rel}+\delta C_H/c`$ | $`\delta t_B=\delta t_b-C_0/c`$ |
| 码观测 | $`P^c=P+\mathrm{CB}_{\rm HAS}`$ | $`P^c=P-\mathrm{DCB}_{\rm sig}`$ |

旋转矩阵也不同。设 $`\hat{\mathbf w}=(\mathbf r_b\times\mathbf v_b)/\|\mathbf r_b\times\mathbf v_b\|`$。HAS 先以速度方向定义切向，PPP-B2b 先以位置方向定义径向。

```math
\begin{aligned}
\hat{\mathbf t}&=\mathbf v_b/\|\mathbf v_b\|,\quad
R_{NTW}=[\,\hat{\mathbf t}\times\hat{\mathbf w},\ \hat{\mathbf t},\ \hat{\mathbf w}\,],\\ \hat{\mathbf r}&=\mathbf r_b/\|\mathbf r_b\|,\quad
R_{RAC}=[\,\hat{\mathbf r},\ \hat{\mathbf w}\times\hat{\mathbf r},\ \hat{\mathbf w}\,].
\end{aligned}
```

例如两个解码器均输出数值 +0.30 m 的原生钟改正字段，HAS 的增量约为 +1.001 ns，PPP-B2b 的增量约为 −1.001 ns。这里假设 HAS 已应用钟差倍率。若程序入口接收的是 IDD 的 RTCM SSR、已转换的 BSX 或解码器内部统一的加法改正数，应从该接口的约定出发，不能再按原生电文反一次符号。

## 8 CNES 与 IGS RTS

IGS RTS 汇集多个分析中心的实时产品。CNES 为其中一个提供方。可复用第 4 节的 BKG 账号申请与源表获取流程，具体产品以 [IGS 流表](https://rts.igs.org/rts/products/)及[流命名说明](https://www.igs.org/rts/formats/)为准。

| CNES 挂载点 | 轨道参考点 | 封装 | 适合的用途 |
| --- | --- | --- | --- |
| `SSRA00CNE0` | APC | RTCM SSR | 与使用 APC 的实时产品比较，仍需核对频率基准 |
| `SSRA00CNE1` | APC | IGS SSR | 支持 4076 子消息的解码器 |
| `SSRC00CNE0` | CoM | RTCM SSR | 与质心参考的事后轨道比较 |
| `SSRC00CNE1` | CoM | IGS SSR | 使用 IGS SSR 的质心轨道处理 |
| `IONO00CNE1` | 不适用 | 见当日流表 | 单独读取 CNES 全球 VTEC 信息 |

IGS 汇总表将 CNE00 列为 G/R/E/C 轨钟与码偏差流，另列 G/E/C 相位偏差、偏航信息及 VTEC。其 VTEC 模型为 450 km 单层、12 阶次球谐表示，更新约 60 s。RTCM 分发可检查 1264，IGS SSR 分发检查 4076 的子类型 201。**全球 VTEC 与 CLAS 区域 STEC 的空间含义不同。** 用 VTEC 约束逐星电离层时还需计算穿刺点、映射函数、频率尺度和偏差基准。

旧笔记中的 CNES GPS `C1W/C2W`、Galileo `C1C/C5Q` 需按具体解和日期核对。产品表中列出的全部可用信号码并不等于钟的两个参考码。`SSRA00CNE0` 和 `SSRC00CNE0` 同属 CNE00，也不应作为两家独立分析中心参与加权。

## 9 轨道和钟差统一

### 9.1 HAS、GDGPS 与 SP3 如何比较

先按目标历元恢复各来源的位置和钟，再分开处理参考点、相对论、钟参考码和共同钟基准。SP3、CLK 是存储格式，只有确认产品说明后，才能把某一份轨道标成质心轨道或把某组钟标成特定参考码钟。

**第一步，统一轨道参考点。** [HAS 参考用户算法第 3.2.4 节式（10）](https://www.gsc-europa.eu/sites/default/files/sites/all/files/Galileo_HAS_Reference_User_Algorithm_TN.pdf)先得到 HAS 改正后的 APC，再利用卫星姿态和 PCO 转为 CoM。令 $`\mathbf p_i`$ 为卫星本体系中由质心指向第 $`i`$ 个频率平均相位中心的偏移，$`A_s`$ 为本体系到地固系的姿态旋转矩阵。

```math
\begin{aligned}
\mathbf p_{\rm IF}
&=\frac{f_1^2\mathbf p_1-f_2^2\mathbf p_2}{f_1^2-f_2^2},\\ \mathbf r_{\rm CoM}
&=\mathbf r_{\rm APC,IF}-A_s\mathbf p_{\rm IF},\\ \mathbf r_{\rm APC,i}
&=\mathbf r_{\rm CoM}+A_s\mathbf p_i.
\end{aligned}
```

例如同一颗 Galileo 卫星，HAS 的轨道参考组合与用户实际使用的 E1/E5a 观测对可以不同。先由参考组合回到 CoM，再转到各频率 APC，或在距离模型中投影等效偏移，两种方式选一种。PCV 随方向变化，在观测模型中处理，不能当作固定三维向量加到轨道上。各产品应使用相容的天线模型和姿态。

**第二步，统一钟与周期相对论项。** HAS 原生算法从不含轨道偏心率相对论项的广播钟多项式起算，再加入

```math
\Delta t_{\rm rel}=-\frac{2\,\mathbf r^s\cdot\mathbf v^s}{c^2},
\qquad
\delta C_H=\mathrm{DCC}\times\mathrm{DCM}.
```

比较前先决定输出的是用于定位的完整钟，还是去掉周期项的产品钟。若精密钟未含此项，而 HAS 函数输出已经包含，可在同一约定下给前者加一次，或从后者减一次。GLONASS 广播钟另有处理约定，参见 [ESA 相对论钟改正说明](https://gssc.esa.int/navipedia/index.php/Relativistic_Clock_Correction)。把 HAS 轨道与精密钟交叉使用时还应记录轨钟配套变化。

**第三步，统一参考信号与偏差。** 将卫星钟换成米 $`T_s=c\,\delta t_s`$，令 $`O_x`$ 为信号 $`x`$ 的观测侧卫星 OSB。只改变钟基准且保持相同轨道时，原始观测计算值中的组合应不变。

```math
-T_{s,A}+O_{x,A}=-T_{s,B}+O_{x,B},\qquad
T_{s,B}-T_{s,A}=O_{x,B}-O_{x,A}.
```

该式只处理共同信号基准的转换。两中心独立估计的轨钟误差和系统时间偏移仍然存在。若 A、B 两套钟已换算到同一参考点和信号基准，可按星座逐历元用共同健康卫星去除一个公共偏移。

```math
d_s=T_{s,A}-T_{s,B},\qquad
d_s^{\rm aligned}=d_s-\mathrm{median}_{j\in\mathcal S_k}(d_j).
```

$`\mathcal S_k`$ 为该星座同一历元的共同健康卫星集。保留原始钟差、去掉的公共偏移和共同星数。若研究钟漂、实时融合或参考星切换，还要保留跨历元连续性，不能用逐历元去中值后的曲线替代原始钟序列。

**第四步，核查轨钟耦合。** 以接收机指向卫星的单位向量 $`\mathbf e`$ 为正，单条视线的几何距离减卫星钟项的变化近似为

```math
\Delta(\rho-c\delta t_s)\simeq
\mathbf e^{\mathsf T}\Delta\mathbf r_s-c\,\Delta\delta t_s.
```

这解释了为什么换轨道或 APC 后必须复查配套钟。该式是单视线的一阶检查。计算区域或全球 SISRE 时，还要按星座、轨道类型选定径向与横向权重及钟基准。

### 9.2 HAS 与 JPL 融合的最低检查项

- **相同的卫星与时刻。** 分别统计各流的原始覆盖、共同星和可用于解算的信号交集。JPL 21/22 的 R 星不能计入 HAS＋JPL 的双源共同星。
- **相同的钟与码基准。** 某条 JPL 流未给偏差时，不能直接把 HAS 的码偏差移给 JPL 钟。若使用外部 DSB，先验证参考码、卫星身份、时段和符号，详见 [DCB 与 OSB 推导](PPP-UCUD-IF-and-DCB-OSB)。
- **相同的可用时间。** 在线实验只允许使用当时已经完整接收、可解码且版本匹配的改正。把未来到达的消息按参考历元提前放进滤波器，会高估实时效果。
- **切换有记录。** 断流、恢复、卫星换源或备流接替时保存切换前后的轨钟差、信号偏差和相位连续性。信号仍在跟踪时，也可能出现产品基准变化造成的残差跳变。


### 9.3 多产品基准与单星输出核对

跨来源比较或融合前，为每个产品记录其轨道参考点（质心 CoM 或天线相位中心 APC）、坐标框架、轨道历元、卫星钟参考信号、相对论处理、天线姿态模型及码/相位偏差的信号、单位和符号。格式名 SP3、CLK 或 SSR 本身不能决定这些基准。HAS 与 SP3、CNES 或 GDGPS 的定义应按其产品版本文档确认，不能把某个历史 YorkU/Jaqen 版本中的 APC 或钟参考组合推广到所有产品。

统一时间后，把轨道变换到同一 ECEF 框架和参考点，分别计算径向、沿轨、法向差。钟差先转换到米并换到共同的信号基准；若比较独立中心，再按星座、历元和共同健康卫星估计公共钟偏移，同时保留未对齐序列和去除的偏移量。比较结果至少列共同卫星数、IOD、产品龄期和所用参考信号。

逐星逐历元还应对照最终伪距/相位模型中的几何距离、Sagnac、卫星钟、相对论、PCO/PCV、相位缠绕、对流层和码偏差，标注每项在哪个模块处理，避免重复改正。原 York/Jaqen 记录举例约 23,730 km 的几何距离、2.15 m 的 Sagnac、2.55 m 的对流层和 0.049 m 的相对论项。这些是指定历史历元的量级检查，不是通用常数。尤其要确认几何距离函数是否已经含地球自转或频率相关 PCO，并辨明钟差究竟以秒还是米传入观测模型。

多源用户解共享同一份接收机观测时，源间残差相关，不能默认所有来源都是独立观测。先完成单源解，再使用共同卫星与统一基准做双源对照，最后试多源组合。逐级保存状态定义、权阵、共享观测协方差、偏差约束和产品切换记录。

## 10 采集与回放

### 10.1 最小可复现实验

以手机搭配外部改正源为例。手机不必自己具备 E6-B、L6 或 B2b 增强解码能力，但要能提供解算需要的原始观测。记录手机 `ConstellationType`、`Svid`、`CarrierFrequencyHz`、`CodeType`、相位有效性和时钟状态，见 [GNSSLogger](GNSS-Logger)。同步采集广播星历和增强数据。仅保存增强服务已经计算出的 PVT 坐标，无法复核每颗卫星使用了什么改正。

```mermaid
flowchart TD
    A["卫星原始页或 Ntrip 数据"] --> B["保留原始帧和接收时刻"]
    B --> C["解码并检查掩码、版本和有效期"]
    D["广播星历与导航消息类型"] --> E{"星历和改正版本匹配？"}
    C --> E
    E -->|否| F["记录缺失原因，待配对或降级"]
    E -->|是| G["还原轨钟并统一参考点"]
    H["手机观测与跟踪码"] --> I{"码偏差与相位状态可用？"}
    G --> I
    I -->|部分可用| J["保留合格观测并标记处理方式"]
    I -->|可用| K["加入有效区域或全球大气信息"]
    J --> L["解算并保存逐星残差与状态"]
    K --> L
```

**用 BNC 记录 JPL 或 HAS 的建议顺序**

1. 先同步采集主机时钟，记录时间系统。区分卫星消息参考时刻、接收机输出时刻和主机收到完整报文的时刻。
2. 在 BNC 的 Ntrip 连接设置中分别配置 GSC 与 BKG 账号，读取各自源表。保存源表快照与客户端版本，公开笔记中移除用户名、密码和授权头。
3. 选择目标轨钟流和广播星历流。JPL 可把 `SSRA11JPL0` 与 `BCEP01JPL0` 作为第一组，把 `SSRA12JPL0` 与 `BCEP02JPL0` 作冗余记录。HAS 需检查匹配 GPS LNAV 和 Galileo I/NAV 的星历是否齐全。
4. 分流记录原始字节，并额外保存带接收时间戳的索引。采集开始后，先以一小段数据检查消息号、每星轨钟时间、卫星数量与偏差覆盖，再进行整段实验。
5. 同一批输入至少生成三类统计，分别为报文接收率、可与星历配对的轨钟比例、用户实际用到的观测比例。不要把 Ntrip 连接不断线等同于定位全程可用。

### 10.2 时间标签与延迟

对每颗星、每类改正分别记录参考时刻 $`t_0`$、接收完成时刻 $`t_{\rm rx}`$、解码可用时刻 $`t_{\rm ready}`$ 和解算应用时刻 $`t_{\rm use}`$。所有时刻都要换到同一连续时间轴，特别注意 GPST、GST、BDT、QZSST 和 UTC 的差异及周/日边界。

```math
\begin{aligned}
\text{到达时的改正龄期}&=t_{\rm rx}-t_0,\\ \text{本机处理耗时}&=t_{\rm ready}-t_{\rm rx},\\ \text{使用时的改正龄期}&=t_{\rm use}-t_0.
\end{aligned}
```

第一项包含分析中心生成、排队和链路传输等影响。缺少源端发送时间，无法单独求出纯网络延迟。例如某条 1 Hz 钟改正的参考时刻为 12:00:00，在 12:00:07.2 才收齐，12:00:08 首次用于解算。到达龄期为 7.2 s，使用龄期为 8 s，尽管流仍可能每秒都有新包。这是演算示例，实际应按各流统计中位数、P95、P99 和最大连续中断时长。

做实时回放时还要区分**观测历元**和**处理截止时刻**。在规定处理截止时刻之后才解码完成的数据不能用于该次实时输出。若允许固定缓冲，应同时报告缓冲长度、输出延迟和定位结果。只有参考历元、没有接收时间戳的历史文件适于评估改正质量，不能单独证明实时延迟。

### 10.3 建议保存的字段

| 类别 | 最少保留的字段 | 能回答的问题 |
| --- | --- | --- |
| 数据来源 | 服务、挂载点或播发 PRN、格式、ICD 版本、解码器版本、文件校验值 | 该结果使用哪一路数据，切换格式后能否复现 |
| 卫星与观测 | 被改正的星座、PRN、SVN（可得时）、信号、频率、实际观测码 | 码偏差是否应用到了正确的信号 |
| 时间与关联 | 时间系统、原始历元、接收与解码时间、IOD、掩码、有效期、拒用原因 | 轨钟是否过期或配错星历 |
| 轨道与钟 | 广播轨钟、原始改正、恢复轨钟、单位、参考点、相对论标记、钟参考信号 | 改正方向、天线偏移、钟基准是否一致 |
| 偏差与大气 | 原始偏差值、最终观测加数、相位不连续指示、网络号、网格、STEC/VTEC、质量指数 | 是否重复改正，是否误用了其他地区的模型 |
| 解算结果 | 可见星、轨钟有效星、实际用星、码与相位行数、残差、解状态、重收敛时间 | 轨钟覆盖和观测质量如何分别影响定位 |

### 10.4 面向珠海、香港与多伦多数据的对照方案

| 场景 | 第一组对照 | 需要额外报告的限制 |
| --- | --- | --- |
| 珠海、香港开阔及车载 | 同一原始数据分别用 BRDC、HAS、JPL、PPP-B2b。MADOCA-PPP 有合格 L6 数据时另加 | HAS 初始性能承诺区、北斗服务区、各自星座与观测码覆盖不一致 |
| 多伦多既有车载数据 | HAS、JPL 11/12、CNES、事后精密轨钟 | 若没有原始接收时间戳，将事后回放与真实时结果分列。日本区域 CLAS 与中国区域 PPP-B2b 不作为当地业务基线 |
| 日本境内开阔与城市 | CLAS 与 MADOCA-PPP，另配相同接收机的浮点基线 | 报告框架、是否启用试验电离层、首次固定与失锁后重新固定时间 |

先做**共同星、共同信号、共同时间窗**对照，控制观测集合，以查看产品本身的影响。再做**各产品使用全部合格观测**的对照，体现实际覆盖优势。两组均报告位置误差、有效历元分母、改正龄期和失锁后重收敛。比较轨钟时另给出沿轨、径向、法向及对齐前后的钟差统计。

## 11 常用入口与资料

| 用途 | 入口 |
| --- | --- |
| HAS 在用服务文件、IDD 申请、测试数据 | [GSC 在用文件目录](https://www.gsc-europa.eu/electronic-library/programme-reference-documents/galileo-in-force/has) · [IDD 申请](https://www.gsc-europa.eu/galileo/services/galileo-high-accuracy-service-has/internet-data-distribution) · [参考算法与测试包](https://www.gsc-europa.eu/news/galileo-has-reference-user-algorithm-sw-its-user-manual-and-test-data-now-available) |
| JPL、CNES 与 IGS 实时流 | [JPL 流名](https://sideshow.jpl.nasa.gov/pub/JPL_GNSS_Products/README/RealTimeStreamIDs.html) · [IGS 产品表](https://rts.igs.org/rts/products/) · [注册入口](https://www.igs.org/rts/user-access/) · [BNC](https://igs.bkg.bund.de/ntrip/bnc) · [BNC 消息说明](https://software.rtcm-ntrip.org/export/7484/ntrip/trunk/BNC/src/bnchelp.html) |
| QZSS 接口与程序 | [现行规范和切换说明](https://qzss.go.jp/en/technical/ps-is-qzss/ps-is-qzss.html) · [CLASLIB](https://qzss.go.jp/en/technical/dod/clas/clas_test-library.html) · [MADOCA-PPP 申请](https://qzss.go.jp/en/technical/dod/madoca/madoca_internet_distribution.html) |
| QZSS 和 JAXA 历史文件 | [CLAS 归档](https://sys.qzss.go.jp/dod/en/archives/clas.html) · [MADOCA-PPP L6 归档](https://l6msg.go.gnss.go.jp/) · [JAXA 精密产品](https://mgmds01.tksc.jaxa.jp/) |
| 北斗规范和历史数据 | [北斗公开服务性能规范](https://www.beidou.gov.cn/xt/gfxz/202105/P020210526216231136238.pdf#page=29) · [PPP-B2b ICD](https://www.beidou.gov.cn/xt/gfxz/202008/P020200803362062482940.pdf) · [BDSet 数据集](https://doi.org/10.57760/sciencedb.cast.00009) |
| 多产品解码、回放学习 | [CSSRlib](https://github.com/hirokawa/cssrlib) · [配套样例和数据](https://github.com/hirokawa/cssrlib-data)。两个仓库使用相容分支，处理新格式时先用已知样本核对 PRN、消息类型、IOD、单位和改正方向 |

**维护建议**　保存每次实验使用的规范版本、源表截图及一小段可复算报文。遇到产品迁移或 ICD 改版时，将新旧配置分开记录，保留历史实验的真实输入条件。
