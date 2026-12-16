# GNSS 接收机和天线配置

[返回实验设备与采集](Equipment-and-Data-Collection)

本页整理实验用接收机的日志配置、天线和输入输出检查。型号与菜单以实物及固件为准。

## mosaic-go AP55 自动采集

OneNote 记录的 AP55 为内置 mosaic-X5c 的单天线版本。用 RxControl 连接后，在 Communication → Output Settings → SBF Output 选择 DSK1，将测量消息设为固件提供的 RinexMeas3 或相应测量消息，并设定采样间隔。用 File → Copy Configuration 将 Current 复制到 Boot。重启后做一次短采集，查看设备是否自动开始写文件，验证存储卡余量、记录间隔和信号。要退出开机自动采集，在当前配置关闭对应输出流，再复制到 Boot 并重启验证；手动记录按设备支持的启动方式进行。

SBF 是二进制接收机日志。是否另外生成 RINEX，取决于消息、固件和转换器。采集 HAS 时另查日志是否包含解码所需的原始电文消息，测量日志能转换为 RINEX 不代表已记录了 HAS。

## 设备与天线

| 记录 | 核对项 |
| --- | --- |
| UM980 与 Tallysman 33-4721 系列天线 | 确认天线完整型号、频带和馈电，另用文件头及实测历元检查 GPS、北斗的实际观测频点。 |
| NovAtel SPAN 与 mosaic-X5 | 按实物区分 GNSS 接收机与 IMU，记录各通道、天线端口、时间标记和固件。 |
| mosaic-go AP55 | 记录 DSK1 文件格式、采样间隔、天线和持久化配置。 |

报告天线型号、罩、ARP、垂直高或斜距、PCO/PCV 文件、馈线和安装轴向。单次试验收到双频信号仅说明文件有相应观测，校准适用性还需按型号和频段核验。需要和另一设备比较时，先统一参考点和天线改正。[广播星历与观测改正](GNSS-Broadcast-Ephemeris-and-Corrections)

## 采集验收

1. 用原始日志核对起止历元、记录时间系统、各星座观测码和记录间隔。
2. 确认原始日志、RINEX 和产品各自的时标、转换器版本及覆盖区间。
3. 按信号统计载噪比、缺测和相位弧段，并记录设备重启和配置更改时刻。
4. 将设备配置随批次归档，使用独立试采文件验证重启后的配置。

## OneNote 来源

- **中大事务.docx** → 「Mosaic go AP55」「Unicore」「新羽科技(Novatel SPAN+Mosaic x5)」中的实验配置
- **Software.docx** → 「HASlib」
