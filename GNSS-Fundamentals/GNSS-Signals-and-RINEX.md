# 多星座 GNSS 信号与 RINEX 观测码

[返回 GNSS 定位基础](GNSS-Fundamentals#user-content-sidebar-gnss-fundamentals) · 2026-12-17 修订 · 观测码按 RINEX 4.02 编排，兼顾 3.05 与早期北斗数据

**读一条观测，先分清两个问题。** “哪颗卫星在发射”要用观测历元和卫星号查，“接收机跟踪了什么”要用 RINEX 版本、系统和完整观测码查。以 `C06 C1P` 为例，`C06` 是北斗卫星号，`C1P` 是 B1C 导频伪距。从 2026 年 4 月 10 日 16:00 UTC 起，原先使用 `C38` 的北斗三号 IGSO 卫星接替了 `C06`。用旧程序的 `PRN < 19` 条件筛选北斗二号，会把这条观测分错组。

**按系统查表**　[GPS](#gps) · [GLONASS](#glonass) · [Galileo](#galileo) · [北斗](#北斗) · [QZSS](#qzss) · [NavIC](#navic) · [SBAS](#sbas)

**按任务查阅**　[识别观测码](#识别观测码) · [北斗换号](#北斗换号) · [换号明细](#换号明细) · [版本差异](#版本差异) · [读文件与选观测](#读文件与选观测) · [参考资料](#参考资料)

## 识别观测码

### 从信号到观测量

卫星在特定载频上发射信号。一个信号可以有携带导航电文的数据分量（Data）和不承载导航数据的导频分量（Pilot）。接收机可以分别跟踪，也可以联合跟踪。**导频同样有测距码，可以产生伪距**，例如 Galileo E5a-Q 的 `C5Q`。

以 `E04 L5Q` 为例，这是便于说明的“卫星号 + 观测码”写法。实际 OBS 文件把 `L5Q` 写在头部的列定义中，把数值写在 `E04` 对应的卫星记录中。

| 位置 | 例子 | 含义 |
|---|---|---|
| 卫星标识 | `E04` | 系统 `E` 为 Galileo，PRN 为 04 |
| 第 1 位 `t` | `L` | 接收机输出的观测量为载波相位，单位为周 |
| 第 2 位 `n` | `5` | Galileo 频段 5 对应 E5a，载频 1176.450 MHz |
| 第 3 位 `a` | `Q` | E5a 的 Q 分量，即导频 |

同一个跟踪通道 `5Q` 可以对应四种常规观测。下文各表把伪距和相位并排列出，**同一行的通道、伪距、相位按从左到右的顺序一一对应**。多普勒和信号强度沿用相同的末两位。

| 观测量 | 例子 | 单位 | 处理时要点 |
|---|---|---|---|
| 伪距 Pseudorange | `C5Q` | m | 包含传播、钟差及码偏差等影响 |
| 载波相位 Carrier phase | `L5Q` | cycle | 乘波长换成米。一个连续弧段内仍含模糊度 |
| 多普勒 Doppler | `D5Q` | Hz | RINEX 约定接近为正，距离率近似为 `−λD`，还含钟漂等项 |
| 信号强度 Signal strength | `S5Q` | 依文件声明 | `SIGNAL STRENGTH UNIT` 为 `DBHZ` 时按 dB-Hz 读取，注意与一位的 SSI 区别 |

`I/Q` 表示同相和正交分量，具体是否带电文由信号设计决定。`X` 常表示联合跟踪，但组合对象随系统和频段变化。`E C1X` 是 E1-B+C，`G C2X` 是 L2C 的 CM+CL，`C C7X` 是传统 B2 的 I+Q。北斗 B2b 的数据与导频联合跟踪另用 `C7Z`。

> 这里的 code type 有两层含义。`C5Q` 是完整的 RINEX 观测码（observation type），`Q` 是跟踪属性（signal code）。后者必须和系统、频段一起解释。规范还定义了特殊用途的接收机通道号等伪观测，下表仅覆盖常规的 C、L、D、S。

![共用载频的卫星信号与伪距码示例](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/GNSS-Fundamentals/assets/gnss-signals-and-rinex/shared-carriers.svg)

*图 1　共用载频的卫星信号与伪距码示例。*

### 三组容易混淆的标记

| 写法 | 解释 | 对处理的影响 |
|---|---|---|
| `G10 C1C` 和 `E04 C1C` | 都在 1575.420 MHz，前者为 GPS L1 C/A，后者为 Galileo E1-C | 系统和偏差条目不同 |
| `G10 L1C` 和 GPS 信号名 L1C | 前者是 L1 C/A 的相位。现代化 L1C 信号的相位写作 `L1S`、`L1L`、`L1X` | 查表时先判断字符串是信号名还是观测码 |
| `C06 C1P` 和 `G10 C1P` | 前者是北斗 B1C 导频，后者是 GPS L1 P 码（AS 关） | 不能全局规定 `P` 都代表导频 |

## GPS

系统标识为 `G`。GPS L1 与 L2 的传统 P(Y) 信号可通过不同技术跟踪，RINEX 用不同的属性保留这些差别。AS 指 Anti-Spoofing。

| 信号 | 载频 (MHz) | 通道或跟踪方式 | 伪距 | 相位 |
|---|---:|---|---|---|
| L1 C/A | 1575.420 | C/A | `C1C` | `L1C` |
| L1C | 1575.420 | 数据 D / 导频 P / D+P | `C1S` `C1L` `C1X` | `L1S` `L1L` `L1X` |
| L1 P(Y) | 1575.420 | P（AS 关） / Z 跟踪等（AS 开） / Y | `C1P` `C1W` `C1Y` | `L1P` `L1W` `L1Y` |
| L1 M | 1575.420 | M / M（RMP 天线） | `C1M` `C1R` | `L1M` `L1R` |
| L1 无码 | 1575.420 | Codeless | — | `L1N` |
| L2 C/A | 1227.600 | C/A | `C2C` | `L2C` |
| L2 半无码 | 1227.600 | L1 C/A + (P2 − P1) | `C2D` | `L2D` |
| L2C | 1227.600 | CM / CL / CM+CL | `C2S` `C2L` `C2X` | `L2S` `L2L` `L2X` |
| L2 P(Y) | 1227.600 | P（AS 关） / Z 跟踪等（AS 开） / Y | `C2P` `C2W` `C2Y` | `L2P` `L2W` `L2Y` |
| L2 M | 1227.600 | M / M（RMP 天线） | `C2M` `C2R` | `L2M` `L2R` |
| L2 无码 | 1227.600 | Codeless | — | `L2N` |
| L5 | 1176.450 | I 数据 / Q 导频 / I+Q | `C5I` `C5Q` `C5X` | `L5I` `L5Q` `L5X` |

- **L1 C/A 与 L1C** 都在 L1。`C1C` 来自传统 C/A，现代化 L1C 数据、导频及联合伪距分别为 `C1S`、`C1L`、`C1X`。
- **L2C** 的 CM（Moderate）和 CL（Long）分别为 `2S`、`2L`，联合为 `2X`。`C2C` 表示 L2 C/A。`C2D` 表示半无码技术得到的伪距，末位 `D` 在这里并不代表普通数据分量。
- **P、W、Y、N** 分别区分 P 码、AS 开启时的 Z 跟踪及类似方法、Y 码跟踪、无码跟踪。`1N`、`2N` 只有相位、多普勒和信号强度，因此没有 `C1N` 或 `C2N`。使用 `C1W/C2W` 作为参考的产品时，要另查 `C1C` 等用户观测与参考信号之间的偏差。

## GLONASS

系统标识为 `R`。传统 G1/G2 采用频分多址（FDMA），现代信号还采用码分多址（CDMA）。名称中的 G1、G2、G3 都属于 GLONASS。

| 信号 | 载频 (MHz) | 通道或跟踪方式 | 伪距 | 相位 |
|---|---:|---|---|---|
| G1 FDMA | `1602 + 0.5625k` | C/A 码 / P 码 | `C1C` `C1P` | `L1C` `L1P` |
| G2 FDMA | `1246 + 0.4375k` | C/A 码 / P 码 | `C2C` `C2P` | `L2C` `L2P` |
| G1a CDMA | 1600.995 | L1OCd / L1OCp / 两者联合 | `C4A` `C4B` `C4X` | `L4A` `L4B` `L4X` |
| G2a CDMA | 1248.060 | L2CSI / L2OCp / 两者联合 | `C6A` `C6B` `C6X` | `L6A` `L6B` `L6X` |
| G3 CDMA | 1202.025 | I / Q / I+Q | `C3I` `C3Q` `C3X` | `L3I` `L3Q` `L3X` |

**实例**　假设文件头 `GLONASS SLOT / FRQ #` 给出 `R05` 的频率频道 `k = −4`。G1 为 `1602 − 4 × 0.5625 = 1599.750 MHz`，G2 为 `1246 − 4 × 0.4375 = 1244.250 MHz`。因此 G1 上 1 周约为 0.1874 m。`R05` 中的 05 是槽位编号，不能代入 `k`。

若文件头缺少频道，可查对应历元的广播星历。频道未知时应标记波长未定。G1a、G2a 与 G3 使用表中固定载频，其中 G1a 和 G2a 分别用频段号 4 和 6。

## Galileo

系统标识为 `E`。E1-B 和 E5b-I 承载 I/NAV，E5a-I 承载 F/NAV。E1-C、E5a-Q、E5b-Q 为相应的导频。PRS 指公共监管服务（Public Regulated Service）。

| 信号 | 载频 (MHz) | 通道或跟踪方式 | 伪距 | 相位 |
|---|---:|---|---|---|
| E1 | 1575.420 | B 数据 / C 导频 / B+C | `C1B` `C1C` `C1X` | `L1B` `L1C` `L1X` |
| E1 | 1575.420 | A（PRS） / A+B+C | `C1A` `C1Z` | `L1A` `L1Z` |
| E5a | 1176.450 | I 数据 / Q 导频 / I+Q | `C5I` `C5Q` `C5X` | `L5I` `L5Q` `L5X` |
| E5b | 1207.140 | I 数据 / Q 导频 / I+Q | `C7I` `C7Q` `C7X` | `L7I` `L7Q` `L7X` |
| E5 全带 | 1191.795 | I / Q / I+Q | `C8I` `C8Q` `C8X` | `L8I` `L8Q` `L8X` |
| E6 | 1278.750 | B 数据 / C 导频 / B+C | `C6B` `C6C` `C6X` | `L6B` `L6C` `L6X` |
| E6 | 1278.750 | A（PRS） / A+B+C | `C6A` `C6Z` | `L6A` `L6Z` |

![Galileo E5 的两个子带与全带跟踪](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/GNSS-Fundamentals/assets/gnss-signals-and-rinex/galileo-e5.svg)

*图 2　Galileo E5 的两个子带与全带跟踪。*

### E5a、E5b 与 E5 全带

E5a 与 E5b 的中心相距 30.690 MHz。接收机既可以分别跟踪两个子带，也可以跟踪完整的 E5 AltBOC 信号。全带中心为 `(1176.450 + 1207.140) / 2 = 1191.795 MHz`。**频率可以取中点，观测量不能照此取平均。** 文件只有 `C5Q` 和 `C7Q` 时，不能补造 `C8Q`。

| 信号 | 载频 (MHz) | 接收机参考带宽 (MHz) | 常见导频码 / 相位 | 常见联合码 / 相位 |
|---|---:|---:|---|---|
| E1 | 1575.420 | 24.552 | `C1C / L1C` | `C1X / L1X` |
| E5a | 1176.450 | 20.460 | `C5Q / L5Q` | `C5X / L5X` |
| E5b | 1207.140 | 20.460 | `C7Q / L7Q` | `C7X / L7X` |
| E5 全带 | 1191.795 | 51.150 | `C8Q / L8Q` | `C8X / L8X` |
| E6 | 1278.750 | 40.920 | `C6C / L6C` | `C6X / L6X` |

这里的带宽取自 [Galileo OS SIS ICD 2.1，表 2–3](https://www.gsc-europa.eu/sites/default/files/sites/all/files/Galileo_OS_SIS_ICD_v2.1.pdf#page=17)，用于规定参考接收条件。接收机的实际前端带宽和采样率需另查设备说明。

**与 HAS 的关系**　Galileo HAS 可经 E6-B 传输改正信息。`C6B` 是接收机对 E6-B 测得的伪距，`C6C` 是 E6-C 导频伪距。两者都不能证明接收机已解码 HAS，处理时还需检查改正电文及其有效期。

## 北斗

系统标识为 `C`。先按信号查码，再按日期核对发射卫星。下表保留历史信号和规范定义的其他分量，便于读取存档文件。**规范列有某个码，只说明格式有对应定义**，实际能否观测还取决于卫星、服务、接收机和转码软件。

| 信号 | 载频 (MHz) | 通道或跟踪方式 | 伪距 | 相位 |
|---|---:|---|---|---|
| B1（含 B1I） | 1561.098 | I / Q / I+Q | `C2I` `C2Q` `C2X` | `L2I` `L2Q` `L2X` |
| B1C | 1575.420 | 数据 / 导频 / 数据+导频 | `C1D` `C1P` `C1X` | `L1D` `L1P` `L1X` |
| B1A | 1575.420 | 数据 / 导频 / 数据+导频 | `C1S` `C1L` `C1Z` | `L1S` `L1L` `L1Z` |
| B2（含 B2I，历史） | 1207.140 | I / Q / I+Q | `C7I` `C7Q` `C7X` | `L7I` `L7Q` `L7X` |
| B2a | 1176.450 | 数据 / 导频 / 数据+导频 | `C5D` `C5P` `C5X` | `L5D` `L5P` `L5X` |
| B2b | 1207.140 | 数据 / 导频 / 数据+导频 | `C7D` `C7P` `C7Z` | `L7D` `L7P` `L7Z` |
| B2a+B2b 全带 | 1191.795 | 数据 / 导频 / 数据+导频 | `C8D` `C8P` `C8X` | `L8D` `L8P` `L8X` |
| B3（含 B3I） | 1268.520 | I / Q / I+Q | `C6I` `C6Q` `C6X` | `L6I` `L6Q` `L6X` |
| B3A | 1268.520 | 数据 / 导频 / 数据+导频 | `C6D` `C6P` `C6Z` | `L6D` `L6P` `L6Z` |

### 如何区分 B1、B2 和 B3 信号

| 查到的观测 | 信号与用途 | 解读要点 |
|---|---|---|
| `C2I / L2I` | B1I，北斗二号、三号共用 | “B1” 中的 1 与 RINEX 中的 2 不同，频率为 1561.098 MHz |
| `C1P / L1P` | B1C 导频 | 与 GPS L1、Galileo E1 同频，比 B1I 高 14.322 MHz |
| `C6I / L6I` | B3I，北斗二号、三号共用 | 1268.520 MHz，与 Galileo E6 相差 10.230 MHz |
| `C7I / L7I` | 传统 B2I | 旧数据常见，2026 年升级后停止播发，仍须保留历史解析能力 |
| `C5P / L5P` | B2a 导频 | 与 GPS L5、Galileo E5a 同频 |
| `C7D / L7D` | B2b 数据分量 | 与旧 B2I 同频。B2b 的联合属性为 `7Z`，传统 B2 则为 `7X` |
| `C8X / L8X` | B2a+B2b 全带联合观测 | 须由接收机提供，不能把两条单带相位简单相加 |

**信号与电文也要分开。** 按[北斗公开服务性能规范，表 5-1](https://www.beidou.gov.cn/xt/gfxz/202105/P020210526216231136238.pdf#page=18)，B1I、B3I 的传统导航电文在 MEO、IGSO 上为 D1，在 GEO 上为 D2。北斗三号 MEO、IGSO 的 B1C、B2a、B2b 分别对应 B-CNAV1、B-CNAV2、B-CNAV3。GEO 可利用 B2b 播发 [PPP-B2b 改正](https://www.beidou.gov.cn/xt/gfxz/202008/P020200803362062482940.pdf)。`C7D` 对应以米计的观测量，PPP-B2b 则是需要另行解码的服务。

### 哪些观测可用于判断代际

- 存档数据中的北斗二号通常可见 B1I、B2I、B3I。按[2026 年升级研究](https://www.mdpi.com/1424-8220/26/22/7343)，保留的两颗北斗二号 IGSO 升级后只播发 B1I 和 B3I。原来依赖 B1I+B2I 的算法需重新选频，并检查新组合的钟差和码偏差基准。
- 北斗三号 MEO、IGSO 可重点检查 B1C、B2a、B2b 以及 B1I、B3I。若实际记录中有有效的 `C1P` 和 `C5P`，可辅助识别现代信号。若只看到 `C2I` 和 `C6I`，两代都可能，尤其要查接收机的跟踪配置。
- 北斗三号 GEO 需区分传统测距信号和增强服务。不能把 MEO 的信号清单套给每颗 GEO，也不能从头部出现 `C7D` 推断全部北斗卫星都在提供 PPP-B2b。

## 北斗换号

**2026 年 3 月 31 日，C59 与 C62 先交换了编号。4 月 10 日至 21 日，北斗分批调整了多个 PRN。** PRN 是一段时间内分配给卫星的播发编号，SVN 是标识具体航天器的编号。`C06` 是 RINEX 卫星号，`C220` 是 IGS 的 SVN。一个 SVN 可以先后用不同 PRN，一个 PRN 也可以先后分给不同 SVN。

### 调整后的星座速查

以下按 [IGS 卫星元数据](https://files.igs.org/pub/station/general/igs_satellite_metadata.snx) 2026-12-11 版和 [IGS MGEX](https://rts.igs.org/mgex/constellations/) 整理，统计本次调整后的 37 颗组网卫星。GEO 为地球静止轨道，IGSO 为倾斜地球同步轨道，MEO 为中圆地球轨道。

| 代际 | 轨道 | 调整后的 PRN | 数量 | 调整前这些航天器使用的 PRN |
|---|---|---|---:|---|
| BDS-3 | GEO | **C01–C04** | 4 | 4 月换号前依次为 C59、C60、C61、C62 |
| BDS-3 | IGSO | **C06–C08** | 3 | C38、C39、C40 |
| BDS-2 | IGSO | **C09、C10** | 2 | C13、C16 |
| BDS-3 | MEO | **C11–C14、C19–C42** | 28 | C19–C30、C32–C37、C41–C50 |

`C05` 和 `C15–C18` 未列入这 37 颗。`C43–C50` 和 `C59–C62` 已让出原号。试验星的历史记录另查元数据。这里统计的是编号分配，不能据此推断某历元有 37 颗健康、可见或可用于定位的卫星。

![2026 年 4 月 C38 的两颗航天器与换号时间](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/GNSS-Fundamentals/assets/gnss-signals-and-rinex/beidou-c38.svg)

*图 3　2026 年 4 月 C38 的两颗航天器与换号时间。*

### 用 C38 检验程序

| 观测时刻 (UTC) | 查询 C38 应返回 | 处理建议 |
|---|---|---|
| 2026-04-09 00:00 | SVN C220，BDS-3 IGSO | 使用当时有效的星历和天线条目 |
| 2026-04-15 00:00 | 无有效分配 | 检查时间系统、数据源和元数据，不沿用上一次查到的 SVN |
| 2026-04-22 00:00 | SVN C226，BDS-3 MEO | 新建弧段，不能沿用 C220 的模糊度或几何模型 |

同理，`C09` 换号前后虽然都是 BDS-2 IGSO，航天器已从 `C009` 变成 `C017`。只比较代际或轨道类型也会漏掉身份变化。

### 换号明细

下表按**同一颗航天器**整理，共 17 颗卫星、19 次换号。每行的旧号与新号属于同一个 SVN。时间均为 2026 年，月日后为 UTC 时分，非整分时保留秒。截止时刻不包含在旧区间内，起始时刻包含在新区间内。中间空档表示表内没有给该 SVN 分配 PRN。仅退役而未换号的卫星不列入本表。

| SVN | 代际与轨道 | 原 PRN | 原号截止 (UTC) | 新 PRN | 新号起始 (UTC) |
|---|---|---|---|---|---|
| `C231` | BDS-3 GEO | C62 | 03-31 13:04 | **C59** | 03-31 13:04:30 |
| `C217` | BDS-3 GEO | C59 | 03-31 13:02 | **C62** | 03-31 13:20 |
| `C220` | BDS-3 IGSO | C38 | 04-10 12:00 | **C06** | 04-10 16:00 |
| `C221` | BDS-3 IGSO | C39 | 04-17 00:00 | **C07** | 04-17 04:00 |
| `C224` | BDS-3 IGSO | C40 | 04-17 06:00 | **C08** | 04-17 10:00 |
| `C229` | BDS-3 GEO | C60 | 04-17 13:00 | **C02** | 04-17 17:00 |
| `C017` | BDS-2 IGSO | C13 | 04-18 03:00 | **C09** | 04-18 07:00 |
| `C230` | BDS-3 GEO | C61 | 04-18 07:00 | **C03** | 04-18 11:00 |
| `C019` | BDS-2 IGSO | C16 | 04-18 11:00 | **C10** | 04-18 15:00 |
| `C223` | BDS-3 MEO | C45 | 04-18 22:00 | **C39** | 04-19 02:00 |
| `C232` | BDS-3 MEO | C50 | 04-19 04:00 | **C14** | 04-19 08:00 |
| `C235` | BDS-3 MEO | C49 | 04-19 08:00 | **C13** | 04-19 12:00 |
| `C234` | BDS-3 MEO | C47 | 04-19 23:00 | **C11** | 04-20 03:00 |
| `C225` | BDS-3 MEO | C44 | 04-20 04:00 | **C31** | 04-20 08:00 |
| `C226` | BDS-3 MEO | C43 | 04-20 08:00 | **C38** | 04-20 12:00 |
| `C231` | BDS-3 GEO | C59 | 04-20 12:00 | **C01** | 04-20 16:00 |
| `C222` | BDS-3 MEO | C46 | 04-20 23:00 | **C40** | 04-21 03:00 |
| `C233` | BDS-3 MEO | C48 | 04-21 04:00 | **C12** | 04-21 08:00 |
| `C217` | BDS-3 GEO | C62 | 04-21 08:00 | **C04** | 04-21 12:00 |

**如何查任意历元**　把观测时间转换到与分配表一致的时标。读取 `SATELLITE/PRN` 块，以 `PRN` 和 `start ≤ t < end` 选取唯一有效的 SVN。`0000:000:00000` 作为结束值表示尚未给出终止时刻。再用 `SATELLITE/IDENTIFIER` 和 MGEX 星座表核对卫星型号与轨道。若没有唯一匹配，记录异常并暂缓使用该星。

不要把存档 OBS 里的旧号直接批量替换成新号。匹配 SP3、CLK、ANTEX、BSX 等文件时，先保留观测历元和原 PRN，再核对产品适用期和卫星身份。对跨换号的滤波器，遇到同一 PRN 更换 SVN 要断开相位弧段，清除该星的模糊度、周跳检测历史和已缓存改正。旧固件还可能沿用按 PRN 区分代际的跟踪规则，例见 [IGSSTATION-9178](https://lists.igs.org/pipermail/igsstation/2026/008293.html)。

## QZSS

系统标识为 `J`。L1、L2、L5 的部分信号与 GPS 采用相同的频率和属性，但 L1S、L5S、L6 需要分别识别。

| 信号 | 载频 (MHz) | 通道或跟踪方式 | 伪距 | 相位 |
|---|---:|---|---|---|
| L1 | 1575.420 | C/A 码 / C/B 码 | `C1C` `C1E` | `L1C` `L1E` |
| L1C | 1575.420 | 数据 / 导频 / 数据+导频 | `C1S` `C1L` `C1X` | `L1S` `L1L` `L1X` |
| L1S | 1575.420 | L1S 或早期 L1-SAIF | `C1Z` | `L1Z` |
| L2C | 1227.600 | CM / CL / CM+CL | `C2S` `C2L` `C2X` | `L2S` `L2L` `L2X` |
| L5 | 1176.450 | I / Q / I+Q | `C5I` `C5Q` `C5X` | `L5I` `L5Q` `L5X` |
| L5S | 1176.450 | I / Q / I+Q | `C5D` `C5P` `C5Z` | `L5D` `L5P` `L5Z` |
| L6 | 1278.750 | L6D / L6P / L6D+P | `C6S` `C6L` `C6X` | `L6S` `L6L` `L6X` |
| L6 | 1278.750 | L6E / L6D+E | `C6E` `C6Z` | `L6E` `L6Z` |

`J C5X` 对应普通 L5 的 I+Q，`J C5Z` 对应 L5S 的 I+Q。L6 的 `6X` 表示 D+P，`6Z` 表示 D+E。RINEX 中的 QZSS 卫星号与播发 PRN 的转换另见 RINEX 4.02 第 4.5 节。

## NavIC

系统标识为 `I`，旧称 IRNSS。SPS 为标准定位服务，RS 为受限服务。S 波段在 RINEX 中使用频段号 9。

| 信号 | 载频 (MHz) | 通道或跟踪方式 | 伪距 | 相位 |
|---|---:|---|---|---|
| L1 | 1575.420 | 数据 / 导频 / 数据+导频 | `C1D` `C1P` `C1X` | `L1D` `L1P` `L1X` |
| L5 | 1176.450 | SPS / RS 数据 / RS 导频 / RS 联合 | `C5A` `C5B` `C5C` `C5X` | `L5A` `L5B` `L5C` `L5X` |
| S 波段 | 2492.028 | SPS / RS 数据 / RS 导频 / RS 联合 | `C9A` `C9B` `C9C` `C9X` | `L9A` `L9B` `L9C` `L9X` |

例如 `I C5A` 是 NavIC L5 SPS 伪距，`I C5X` 表示 RS 数据和导频联合跟踪。读取 3.05 文件时，注意该版 NavIC 表只列 L5 和 S 波段。

## SBAS

系统标识为 `S`，表示星基增强系统。`S` 出现在观测码第一位时才表示信号强度。例如 `S20 S5Q` 中前一个 `S` 标识系统，后一个 `S` 标识观测量。

| 信号 | 载频 (MHz) | 通道或跟踪方式 | 伪距 | 相位 |
|---|---:|---|---|---|
| L1 | 1575.420 | C/A 码 | `C1C` | `L1C` |
| L5 | 1176.450 | I / Q / I+Q | `C5I` `C5Q` `C5X` | `L5I` `L5Q` `L5X` |

## 版本差异

| 情形 | 读法 |
|---|---|
| RINEX 2.x | 常见 `C1`、`P1`、`L1` 等两字符码，通常无法从 `L1` 单独恢复现代三字符跟踪属性。转码需保留接收机及转换器说明 |
| RINEX 3.02 的北斗 1561.098 MHz | B1 的 I、Q、I+Q 使用 `1I / 1Q / 1X`。例如该版北斗 `C1I` 是 B1I |
| RINEX 3.03 的北斗 1561.098 MHz | B1 改回 `2I / 2Q / 2X`。在 3.05、4.02 中，北斗 `C1X` 已用于 1575.420 MHz 的 B1C 联合跟踪 |
| 早期 BDS-3e 试验数据 | 旧试验表可见把 `C1I`、`C5I`、`C7B` 分配给 B1C、B2a、B2b 的写法。不能脱离试验说明直接套用，更不能把未知分量统一改成导频 |
| RINEX 3.05 与 4.02 | 两版北斗映射一致。4.02 表中另有 GPS `1R / 2R`、QZSS `1E`、NavIC L1。3.05 的 QZSS L1Sb 列 `1B`，4.02 将其归入 SBAS 处理 |

### 如何使用 Orekit 10.1

[Orekit 10.1 的 ObservationType](https://www.orekit.org/site-orekit-10.1/apidocs/org/orekit/gnss/ObservationType.html)（[同版本镜像](https://test.orekit.org/site-orekit-10.1/apidocs/org/orekit/gnss/ObservationType.html)）把 `C1C`、`L5Q` 等表示为枚举。阅读代码时可按以下顺序排查。

| API | 能回答什么 | 还要核对什么 |
|---|---|---|
| `ObservationType.valueOf("C1C")` | 该字符串是否有对应枚举 | 找到枚举也不保证目标系统受支持 |
| `getMeasurementType()` | 是伪距、相位还是其他观测量 | 文件单位与缩放因子 |
| `getSignalCode()` | 该条目的跟踪属性 | 结合系统和频段解释字母 |
| `getFrequency(system)` | 指定系统下的频率定义，组合不兼容时可返回 `null` | GLONASS FDMA 仍要查频道 |

**旧库的边界**　10.1 文档中 `C1P` 只列 GPS 与 GLONASS，`C7` 系列的三字符伪距枚举列出 `C7I/Q/X`，没有现代北斗 B2b 的 `C7D/P/Z`。若程序遇到这些码，保留原码并报告版本不支持。可核对解析库版本或补充映射，不能把 `C7D` 静默改成 `C7I`。

## 读文件与选观测

### 从 Android 手机日志识别信号

[Android GnssMeasurement.getCodeType()](https://developer.android.com/reference/android/location/GnssMeasurement#getCodeType()) 给出的 CodeType 对应 RINEX 的跟踪属性。读取 GNSSLogger 的 Raw 记录时，把 `ConstellationType`、`CarrierFrequencyHz`、`CodeType` 一起看。先用系统与载频确定候选频段，再用属性确定分量，最后根据实际可用的观测量补上首字母。

| 星座 | 载频 (Hz) | CodeType | 信号 | 伪距 / 相位目标码 |
|---|---:|---|---|---|
| GPS | 1575420000 | `C` | L1 C/A | `C1C / L1C` |
| Galileo | 1575420000 | `C` | E1-C | `C1C / L1C` |
| Galileo | 1176450000 | `Q` | E5a-Q | `C5Q / L5Q` |
| 北斗 | 1561098000 | `I` | B1I | `C2I / L2I` |
| 北斗 | 1575420000 | `P` | B1C 导频 | `C1P / L1P` |
| 北斗 | 1176450000 | `P` | B2a 导频 | `C5P / L5P` |
| 北斗 | 1207140000 | `D` | B2b 数据 | `C7D / L7D` |

若 CodeType 缺失或为 `CODE_TYPE_UNKNOWN`，保留未知状态，不能只按频率猜成 `X`。目标码只说明列名。手机的累积距离变化量 ADR 以米记录，转换相位前还需检查有效、复位、周跳和半周状态，并统一符号与单位。

### 先按系统建列索引

OBS 记录接收机观测，NAV 记录导航电文和星历等信息。先查 `RINEX VERSION / TYPE`、`TIME OF FIRST OBS` 和时间系统，再查 `SYS / # / OBS TYPES`。同一文件中各系统独立排列，超过一行时要读到声明的项数为止。以下为教学示例。

```text
E    8 C1C L1C D1C S1C C5Q L5Q D5Q S5Q                      SYS / # / OBS TYPES
C   12 C2I L2I C6I L6I C1P L1P C5P L5P C7I L7I C7D L7D      SYS / # / OBS TYPES
```

- Galileo 有 8 列。第 1–4 列是 E1-C 的码、相位、多普勒和强度，第 5–8 列是 E5a-Q 的四种观测。
- 北斗有 12 列。第 1–4 列为 B1I、B3I 的码相位对，第 5–8 列为 B1C、B2a 导频的码相位对。第 9–10 列为传统 B2I，第 11–12 列为 B2b 数据分量。文件头是全系统的列定义，某颗星允许部分字段为空。

### 按固定宽度读一个缺相位的历元

以下是独立的四列示例，仅截取文件头和一条历元记录，数值为示意。第二个观测字段刻意留空。

```text
E    4 C1C L1C D1C S1C                                      SYS / # / OBS TYPES
> 2026 05 01 00 00  0.0000000  0  1
E04  23456789.125                       -1234.125          44.250
```

卫星记录开头 3 个字符为 `E04`，此后每项 16 个字符，前 14 位放数值，第 15 位为相位失锁指示 LLI，第 16 位为信号强度指示 SSI。末尾空白可省略。下表列号从 1 开始计算。

| 字符位置 | 观测码 | 读数 | 含义 |
|---|---|---:|---|
| 4–19 | `C1C` | 23456789.125 | E1-C 伪距，m |
| 20–35 | `L1C` | 空 | 此历元缺相位，不能延续该条相位差分 |
| 36–51 | `D1C` | −1234.125 | 多普勒，Hz |
| 52–67 | `S1C` | 44.250 | 若头部声明 DBHZ，则为 44.250 dB-Hz |

用空格分词会将多普勒错放到相位列。规范允许空白或 `0.0` 表示缺测，处理零值时还需结合观测类型和接收机约定，尤其要区分近零多普勒。LLI 最低位为 1 表示可能发生周跳，次低位为 1 表示可能存在半周问题。SSI 是单字符等级，不能直接当作 `S1C` 的数值。

### 非组合 PPP 的选码示例

假设上面的八列 Galileo 数据全部有效，而偏差产品只列出了 `C1X` 和 `C5X`。文件实际记录的是 `C1C` 和 `C5Q`。即使两个频率都匹配，也不能直接将 X 属性的偏差用于 C、Q 属性。

1. **按实测数据建立候选集。** 逐星逐历元确认伪距、相位是否有效，优先取同一跟踪属性的码相位对。切换属性时保留切换记录，并检查是否需要重新初始化相位弧段。
2. **核对波长和相位定义。** 用 `λ = 299792458 / f`（`f` 用 Hz）把相位换算成米。Galileo E1、E5a 的波长分别约为 0.1903 m 和 0.2548 m。查看 `SYS / SCALE FACTOR` 和 `SYS / PHASE SHIFT` 等记录，避免重复施加已完成的相位对齐。
3. **匹配产品。** 以系统、卫星、历元、完整观测码和钟差基准查找对应的 OSB（单观测量偏差）或可用的 DSB/DCB（差分偏差）。只有在偏差定义、方向和基准明确时才做转换。没有适用改正时应换用受支持的组合，或在模型中明确处理残余偏差。
4. **做连续性检查。** PPP-AR 还需确认相位偏差产品及其连续性。输出每个观测码的非空率、产品匹配率和剔除原因。对北斗跨换号数据，额外输出 `历元、PRN、SVN、轨道类型`，优先检查 `C06`、`C09`、`C38`。

## 参考资料

- **观测码定义**　[RINEX 4.02，表 10–16](https://files.igs.org/pub/data/format/rinex_4.02.pdf#page=30) 与 [RINEX 3.05，表 14–20](https://files.igs.org/pub/data/format/rinex305.pdf#page=30)。早期北斗对照 [3.02](https://files.igs.org/pub/data/format/rinex302.pdf#page=20) 和 [3.03](https://files.igs.org/pub/data/format/rinex303.pdf#page=24)。
- **Galileo**　[OS SIS ICD 2.1](https://www.gsc-europa.eu/sites/default/files/sites/all/files/Galileo_OS_SIS_ICD_v2.1.pdf) 说明频率、参考带宽及信号结构。[HAS 服务定义](https://www.gsc-europa.eu/sites/default/files/sites/all/files/Galileo-HAS-SDD_v1.0.pdf) 说明改正服务。
- **北斗信号与星座**　[北斗公开服务性能规范](https://www.beidou.gov.cn/xt/gfxz/202105/P020210526216231136238.pdf) · [北斗星座状态变化表（2026-03-20）](https://www.beidou.gov.cn/yw/xwzx/202603/t20260320_29266.html) · [北斗星座状态查询](https://www.csno-tarc.cn/system/constellation) · [2026 年 4 月在轨升级分析](https://doi.org/10.3390/s26227343)。
- **PRN 与 SVN 复核**　[IGS 卫星元数据文件](https://files.igs.org/pub/station/general/igs_satellite_metadata.snx) 与 [Metadata SINEX 1.10 格式说明](https://files.igs.org/pub/resource/working_groups/multi_gnss/Metadata_SINEX_1.10.pdf)。换号表按元数据有效区间整理，不能把更新日志的编辑日期当作卫星生效日期。参见 [IGSMAIL-8690](https://lists.igs.org/pipermail/igsmail/2026/008686.html)、[8691](https://lists.igs.org/pipermail/igsmail/2026/008687.html)、[8692](https://lists.igs.org/pipermail/igsmail/2026/008688.html)、[8693](https://lists.igs.org/pipermail/igsmail/2026/008689.html)。
- **笔记来源**　OneNote「PPP equations」中的「所有系统的 signal 和对应的 code types」「Galileo 系统学习」「BDS 系统学习」，以及「EU project」中的「Nav reader」。旧截图中的试验星码表和 PRN 分组仅用于回溯历史数据。

## 配套数据

- [RINEX 4.02 信号表](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/GNSS-Fundamentals/data/gnss-signals-and-rinex/RINEX-4.02-signals.csv) 按系统与跟踪属性逐行列出 118 项，含 C、L、D、S 和 3.05 收录标记。两个无码跟踪项的伪距字段留空。GLONASS 频道 `k` 需从数据文件读取。
- [北斗 2026 年 PRN 有效期](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/GNSS-Fundamentals/data/gnss-signals-and-rinex/BDS-2026-PRN.csv) 收录与 2026 年相交的组网星分配区间，包含退役星，不含试验星。较早的开始时间统一截到 2026-01-01 00:00 UTC。结束字段为空表示本次元数据快照中没有结束日期，后续数据应重新核对 IGS。
