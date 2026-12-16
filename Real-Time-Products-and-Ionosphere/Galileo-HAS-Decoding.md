# Galileo HAS 接收、解码与数据索引

[返回实时产品与电离层](Real-Time-Products-and-Ionosphere)

Galileo HAS 改正可通过 IDD 网络数据流获取，也可从接收机 SBF 日志解码。两种输入要分别记录。转换工具导出的文件时间不一定是产品历元，必须从消息内时间字段解析有效时间。

## 数据路线

| 路线 | 输入 | 输出和检查 |
| --- | --- | --- |
| IDD | NTRIP HAS mountpoint | 保存连接日志、消息时间、掉线区间、当前有效卫星与改正 |
| 接收机 | SBF 原始日志 | 记录接收机/固件、文件区间、消息可用率 |
| 转换 | HASlib 读取 SBF 并输出所选格式 | 记录解码器版本、输出格式、端口和转换产品时间 |

OneNote 记录的测试 mountpoint 为 SSRA00EUH0，此字符串只作为历史配置例子。运行前应从公开服务资料确认当前 mountpoint、连接参数和授权条件。不要把账号或密码放入公开 Wiki。

## HASlib 本地转换的复现

旧笔记通过 Python wheel 安装转换器，将 SBF 转为 RTCM 输出，再用 BNC 的 TCP/IP Port 输入。此流程依赖具体转换器和 BNC 版本。新系统先在隔离环境检查包版本/依赖，再核验启动日志、监听端口和第一条有效产品。转换成功后对照原 SBF 中的消息与输出 RTCM：时间、卫星、轨道/钟差改正及偏差应匹配。

原稿发现某些导出文件时间戳表示转换时刻而不是 GNSS TOW。处理时禁止用文件修改时间代替卫星时间。

## HAS 低成本接收机数据索引

OneNote 记录的批次包含 2022 年 7—11 月、2023 年 7 月 19 日至 8 月 15 日、2024 年 5 月 7—14 日附近日志。逐文件读取首末历元，不以批次范围推断每个文件完整。索引至少保存接收机型号、天线、固件、日期、观测率、HAS 数据来源、解码版本、有效产品覆盖和故障区间。

## 初次解码检查

原 IDD 记录使用 ntrip.gsc-europa.eu、443 和 NTRIP 2.0 over TLS，挂载点为 SSRA00EUH0。这是历史服务信息。测试前确认 [Galileo HAS 服务](https://www.gsc-europa.eu/galileo/services/galileo-high-accuracy-service-has) 当前分发说明。原软件记录的 HASlib wheel 版本为 1.0.2，曾用 HAS_Converter.py 选择 SBF 与 RTCM 输出模式，在本地端口 6947 接 BNC。端口与数据格式分开设置，BNC 另指定 Broadcast Corrections 输出目录。若旧配置只显示等待连接，先确认服务端和客户端监听方向，随后对照一条实际消息。

区分接收时刻、文件导出时刻和产品适用时刻。按星座及改正类型记录解码后的首末有效历元、间隔、丢失和重复。接入定位前另查 IOD、改正掩码及偏差对应信号。按试验批次的覆盖索引见 [HAS 产品和低成本接收机对照实验](HAS-Low-Cost-Receiver-Experiment)。

## 对照两条采集路线

接收机路线保留原始 SBF 或其他日志以及可用于匹配的导航记录。HASlib 读取消息后输出已解码的改正。对 E6-B，记录接收到的页面、消息 ID、成功组装的历元、掩码及缺页率。互联网路线记录 IDD 下载起止、断流和重连，NTRIP 连接按官方服务配置。两条路线按产品历元和卫星集合比较，日志的写盘时间不能代替产品历元。

每次比较至少抽一颗 GPS 和一颗 Galileo 卫星，核对广播星历 IOD、状态改正 IOD、钟轨更新时间和码偏差。恢复广播加改正后的卫星位置及钟差后，再进入定位，能把解码故障与定位模型故障分开定位。

## OneNote 来源

- **EU project.docx** → 「HAS IDD」「HAS LOW-COST PAPER」
- **Software.docx** → 「HASlib」
- **Multi-sensors.docx** → 「HAS dataset」
