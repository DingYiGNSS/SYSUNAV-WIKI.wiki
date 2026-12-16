# 多星座信号与 RINEX

[GNSS 定位基础](GNSS-Fundamentals#user-content-sidebar-gnss-fundamentals)

### 从观测码找到对应的信号

RINEX 3 的观测码由三位组成。第一位给出观测量，`C` 为伪距（m），`L` 为载波相位（周），`D` 为多普勒（Hz），`S` 为信号强度（文件声明 `DBHZ` 时按 dB-Hz 读取）。第二位是频段编号，第三位是跟踪属性。频段编号和跟踪属性要与卫星系统一起解释。

例如，GPS 的 `G10 C1C` 指 GPS 10 号卫星的 L1 C/A 伪距，而 `E04 C1C` 指 Galileo 04 号卫星的 E1-C 导频伪距。两者都在 1575.420 MHz，但信号定义和偏差产品各自独立。下表给出按 RINEX 3.05 可查到的常见组合。[RINEX 3.05 规范，第 4 节和第 5.2.17 节](https://files.igs.org/pub/data/format/rinex305.pdf)

| 系统 | 信号 | 载频 MHz | 伪距和相位示例 |
| --- | --- | ---: | --- |
| GPS（G） | L1 C/A、L2 P(Y) 的 Z-tracking、L5 Q | 1575.420 / 1227.600 / 1176.450 | `C1C / L1C`、`C2W / L2W`、`C5Q / L5Q` |
| GLONASS（R） | G1、G2 FDMA | `1602 + k × 0.5625` / `1246 + k × 0.4375` | `C1C / L1C`、`C2C / L2C` |
| Galileo（E） | E1、E5a、E5b | 1575.420 / 1176.450 / 1207.140 | `C1C / L1C`、`C5Q / L5Q`、`C7Q / L7Q` |
| Galileo（E） | E5 AltBOC、E6 | 1191.795 / 1278.750 | `C8X / L8X`、`C6C / L6C` |
| 北斗（C） | B1I、B2I、B3I | 1561.098 / 1207.140 / 1268.520 | `C2I / L2I`、`C7I / L7I`、`C6I / L6I` |
| 北斗（C） | B1C、B2a、B2b | 1575.420 / 1176.450 / 1207.140 | `C1P / L1P`、`C5P / L5P`、`C7D / L7D` |

GLONASS FDMA 的波长随频率频道 `k` 变化，可从 `GLONASS SLOT / FRQ #` 或星历读取。北斗 B2I 与 B2b 同为 1207.140 MHz，可结合 RINEX 版本、完整观测码和数据批次识别。OneNote 的 BDS-3 实验星截图采用了当时的观测码，表格统一按 RINEX 3.05 列示。历史 PRN 表适合回看对应实验批次，当前星座和信号以实际文件头及卫星信息为准。

### 按文件头解读历元

1. **先读版本和记录类型。** `RINEX VERSION / TYPE` 指明版本及文件种类。OBS 存放接收机观测，NAV 存放广播星历、钟差和导航电文参数。
2. **按系统建立字段索引。** `SYS / # / OBS TYPES` 声明各系统的列顺序。原稿中的手机对比有一份 Galileo 记录按 `C1C L1C D1C S1C C5Q L5Q D5Q S5Q` 排列。前四列是 E1-C，后四列是 E5a-Q。
3. **按固定列宽读数据。** 每条观测包括数值、失锁指示 LLI 和信号强度指示 SSI。空白代表缺测，解析时保留空位，避免把后面的多普勒或信号强度读进相位列。再检查 `TIME OF FIRST OBS` 的时间系统和可选的 `SYS / PHASE SHIFT` 记录。
4. **对齐观测码与产品。** 进入非组合 PPP 时，轨道、钟差和 DCB/OSB 要使用一致的信号定义和基准。两个频段相同或同名的观测码仍须按星座和跟踪属性分别匹配。

## 从 RINEX 文件头选观测对

先按星座读取 `SYS / # / OBS TYPES` 的观测列表，再用完整的三字符码筛选数据。`C1C` 与 `L1C` 是同一跟踪属性的码和相位，分别以米和周记录。`C1W` 与 `C1C` 即使处于同一频率，仍需分别核对硬件偏差和产品的参考信号。不要拿某星座的数字频段直接解释另一星座。Galileo 的 `C7Q` 对应 E5b，`C5Q` 对应 E5a。

将文件头列出的码、实际非空的码和产品支持的码依次取交集。保留原始观测码以供诊断，避免预处理时将同频跟踪属性折合为一个标签。对于 GLONASS FDMA，还要读取频率频道才能正确换算波长。转码后检查相位失锁标志、时间系统和 RINEX 版本。

## OneNote 来源

- **PPP equations** → 「所有系统的signal和对应的code types」「Galileo 系统学习」「BDS 系统学习」
- **EU project** → 「Nav reader」
