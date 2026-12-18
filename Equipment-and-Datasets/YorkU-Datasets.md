# 2 约克大学 YorkU 数据集

[实验器材与数据集](Equipment-and-Datasets) · [1 实验器材](Experiment-Equipment) · **2 约克大学 YorkU 数据集** · [3 中山大学 SYSUNav 数据集](SYSUNav-Datasets)

<a name="york"></a>

## 章节目录

- [2.1 楼顶静态实验与车载实验](#york-setup)
- [2.2 同一条路上的四类环境](#york-road)
- [2.3 2021 至 2024 年采集记录](#york-log)
- [2.4 从博士论文回查实验](#york-thesis)
- [2.5 与路测配套的 HAS 日志](#has)

在 York 做手机定位时，我有一组很直观的对照。2021 年 8 月 8 日，第一趟手机放在车顶，第二趟移到了仪表台。手机没换，天线周围的遮挡和反射已经变了。后来我看 PPP 结果，除了日期和手机型号，也会把当时手机放在哪里一起查出来。

<a name="york-setup"></a>

## 2.1 楼顶静态实验与车载实验

### 2.1.1 Petrie 楼顶的静态对照

![约克大学楼顶静态实验架设](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Equipment-and-Datasets/assets/equipment/york-static.png)

*博士论文图 2.7，第 49 页。A 是两台外接接收机，B 是共用天线，C 是单独放置的 Xiaomi Mi 8。*

论文第三章的早期静态和动态实验在 **2020 年 9 月**完成。静态实验位于多伦多 York University 的 Petrie Science and Engineering Building 楼顶，手机在固定位置连续观测约 3 小时。NovAtel OEM7 和 SwiftNav Piksi 通过功分器共用一副天线，Mi 8 使用自己的天线。

这一组用 Inertial Explorer 解算 OEM7 的短基线 RTK 作为位置参考。比较手机前，我把外接天线与手机之间的水平距离和高差算进去。这个实验可以比较三类接收设备在相同时间段内的 PPP 表现，也对应论文第三章的电离层约束实验。

### 2.1.2 多伦多道路上的动态对照

![York 车载实验配置、手机记录与 SPAN 参考轨迹](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Equipment-and-Datasets/assets/equipment/york-car.png)

*博士论文图 2.8，第 50 页。图的左侧是手机数据处理，右侧是独立的参考轨迹处理。*

| 记录 | 仪器与软件 | 在实验里的作用 |
|---|---|---|
| 手机观测 | Mi 8、S21+，Geo++ RINEX Logger 与 Google GnssLogger | 论文这套流程分别记录 GNSS 观测与惯性数据，送进自己的定位程序 |
| 外接接收机 | 部分批次使用 Septentrio mosaic-X5，早期实验还有 SwiftNav Piksi | 对照手机能跟踪到哪些信号，以及码、相位是否连续 |
| 外接惯性数据 | Xsens MTi-7 | 与手机 IMU 对照，尤其是 GNSS 短时中断后的位置漂移 |
| 动态参考 | 车载 NovAtel SPAN、测地天线、楼顶 NovAtel 基站 | 论文所述基线在 5 km 以内。Inertial Explorer 后处理并平滑 RTK/IMU 紧组合轨迹，再根据杆臂换到比较点 |

车载台账只单列了 Mi 8、S21+、Xsens 和 Mosaic 四列。具体某趟的 SPAN 文件是否完整，还要结合备注和实际文件判断。

<a name="york-road"></a>

## 2.2 同一条路上的四类环境

![约克大学周边道路与四类环境分区](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Equipment-and-Datasets/assets/equipment/york-road.png)

*博士论文图 2.9，第 51 页。字母和黄色箭头沿用论文原图。*

| 区段 | 路况 | 我在数据里关注的现象 |
|---|---|---|
| A | 开阔高速路 | 连续跟踪时可用卫星数和定位误差的基线水平 |
| B | 植被遮挡 | 信号强度变化、相位断续和周跳 |
| C | 郊区与社区道路 | 建筑物反射、转弯、停车与低速段 |
| D1 | 铁路桥下，桥跨约 10 m | 短时遮挡前后能否接着使用原有观测 |
| D2 | 高架桥下的主干路，完全失锁路段超过 100 m | 惯导独立推算及卫星重捕后的恢复过程 |

D1 和 D2 在总表里同属桥下路段，失锁条件差别却很大。这里的 10 m 和 100 m 是空间尺度。论文第五章另外做的两段 60 s 中断，是处理时人为停用 GNSS 观测的对照实验。

<a name="york-log"></a>

## 2.3 2021 至 2024 年采集记录

下表按采集台账列出 35 条记录。时段沿用原记法，标有 UTC 的行采用世界时，其余为约克当地时间。设备列的 1 和 0 沿用原表，空白表示未填写。中断和失败记录见备注。

| Date | Local time / UTC | Mi 8 | S21+ | Xsens | Mosaic | Note |
| --- | --- | :---: | :---: | :---: | :---: | --- |
| 2021/07/23 | T1: 4.04 pm - 4.48 pm<br>T2: 5.00 pm - 5.16 pm<br>T3: 5.20 pm - | 1 | 0 | 1 | 1 | T1: SPAN crushed MI11 failed<br>T2: SPAN crushed and restarted<br>Car top |
| 2021/07/25 | T1: 1.54 pm - 2.17 pm<br>T2: 3.00 pm -3.24 pm<br>T3: 3.31 pm - 4.10 pm | 1 | 0 | 1 | 1 | T1: MI11 failed<br>T2: vehicle stop once in the midway<br>Car top |
| 2021/07/30 | T1: 8.48 pm - 9.12 pm<br>T2: 9.22 -9.45 pm | 1 | 1 | 1 | 1 | T1: Xsens failed<br>Car top |
| 2021/08/08 | T1: 9.15 pm - 9.40 pm<br>T2: 9.50 pm - | 1 | 1 | 1 | 1 | T1:<br>car top<br>T2: dashboard |
| 2021/08/20 | T1: 8.08 pm - 8.33 pm<br>T2: 8.35 pm - | 1 | 1 | 1 | 1 | From this on, all dashboard |
| 2021/09/23 | T1: 10.00 am - 10.50 am | 1 | 1 | 1 | 1 | T1: 10.15 am started moving |
| 2021/09/28 | T1: 8.02 pm -8.29 pm | 1 | 1 | 1 | 1 |  |
| 2021/09/29 | T1: 8.58 am - 9.29 am<br>T2: 9.31 am -10.00 am | 1 | 1 | 1 | 1 | T1: MI 8 gnsslogger failed |
| 2021/10/12 | T1: 8.18 pm - 8.42 pm<br>T2: 8.44 pm -9.01 pm<br>T3: 9.03 pm -9.19 pm<br>Urban<br>T1: 9.37 pm - 9.47 pm<br>Urban<br>T2: 9.54 pm - 10.03 pm<br>Urban<br>T3: 10.04 pm -10.13 pm | 1 | 1 | 1 | 1 | T1: 8.23 pm- 8.25 pm: stop to tie the cord<br>Urban test: in North York short test |
| 2021/11/05 | T1: 8.25 pm - 9.23 pm<br>T2: 9.25 pm -9.46 pm | 1 | 1 | 1 | 1 | T1: long track including north york area 8.33 pm highway 8.38 pm out of highway into urban 8.51 pm xsens failed 8.53 stop and restart xsens |
| 2021/11/27 | Static: 4.33 pm - 5.20 pm<br>T1: 5.26 pm - 6.10 pm<br>T2: 6.23 pm - 6.52 pm | 1 | 1 | 1 | 1 | T2: mi8 imufailed<br>Data stored in Nov29_2021 |
| 2021/11/28 | Urban<br>T1: 7.15 pm -7.31 pm | 1 | 1 | 1 | 1 | Data stored in Nov29_2021 |
| 2021/11/29 | T1: 11.26 am - 11.53 am<br>T2: 11.55 am - 12.26 am<br>Urban<br>T1: 12.49 pm - 13.07 pm | 1 | 1 | 1 | 1 | T1: mi8 imu failed |
| 2021/11/30 | T1: 7.55 pm - 8.23 pm<br>T2: 8.26 pm - 8.58 pm<br>T3: 9.03 pm - 9.28 pm | 1 | 1 | 1 | 1 | T1: xsens failed<br>T2: last 4 mins crushed |
| 2022/04/26 | T1: 4.45 pm - 5.25 pm<br>T2: 5.26 pm - 5.57 pm | 1 |  | 1 | 1 | T1: moving at 4.52 pm Data missing (probably april 11?) |
| 2022/04/28 | T1: 10.42 am - 11.14 am<br>T2: 11.15 am- 11.35 am<br>Urban<br>T1 : 12.05 am -12.53 am | 1 | 0 | 1 | 1 | Urban T1 的 am 标注待核 |
| 2022/07/04 | T1: 20.49 pm -21.17 pm<br>T2: 21.24 pm - 21.46 pm | 1 | 1 | 1 | 1 | T1: three phones (Pixel 6) |
| 2022/08/05 | T1: 12.00 pm - 12.52 pm<br>T2: 1.06 pm - 1.52 pm | 1 | 1 | 1 | 1 |  |
| 2022/10/09 | T1: 20.56 pm -21.36 pm<br>T2: 21.39 pm -22.01 pm<br>T3: 22.02 pm - 22.24 pm | 1 | 1 | 1 | 1 | Static: 20.37 pm - 20.55 pm with parking lots<br>T1: kinematic north york<br>T2: highway mi8 gnsslogger failed<br>T3: mosaic failed |
| 2022/10/10 | T1: 15.52 pm - 16.20 pm<br>T2: 16.20 pm - 16.43 pm | 1 | 1 | 1 | 1 | Lever arm: total 43 inches vertical 20.5 inches |
| 2022/11/08 | T1: 19.54 pm - 20.51 pm<br>T2: 20.54 pm - 21.17 pm<br>T3: 21.18 pm - 21.41 pm | 1 | 1 | 1 | 1 | T1: static and north york 19.54 pm - 20.07 pm static |
| 2022/11/08 | T1: 1.48 pm - 3.18 pm<br>T2: 3.22 pm -4.00 pm | 1 | 1 | 1 | 1 | T1: static and north york 1.48 pm - 2.05 pm issues happen with Mosaic 2.10 pm - 2.20 pm static 2.20 pm - 3.18 pm moving |
| 2023/07/22 | T1: 16.56 pm - 17.29 pm<br>T2: 17.30 pm - 18.00 pm<br>T3: 18.01 pm - 18.50 pm | 1 | 0 | 1 | 1 | T1: only MI8 MOSAIC XSENS SPAN 17.06 pm xsens failed 17.13 pm restart everything, only short outage<br>T2: have more outage than T1 17.35 pm moving<br>T3: north york 18.06 pm moving |
| 2023/07/25 | Static: 18.18 pm - 18.50 pm<br>T1: 19.12 pm - 19. 39 pm<br>T2: 19.39 pm - 20. 00 pm | 1 | 1 | 1 | 1 | T1: moving at 19.18 pm<br>T2: no static environments |
| 2023/07/26 | T1: 14.18 pm - 14.54 pm<br>T2: 15.10 pm - 15.50 pm | 1 | 1 | 1 | 1 | T1: 14.24 pm moving<br>T2: 15.15 pm moving |
| 2023/07/27 | T1: 19.02 pm - 19.25 pm<br>T2: 19.29 pm -19.50 pm | 1 | 1 | 1 | 1 | T1: 19.08 pm moving<br>T2: 19.34 pm moving Xsens crushed Mosaic crushed<br>Lever arm: total: 54 inches<br>right: 21 inches<br>Forward: 35.5 inches<br>down: 33 inches S21 is on the right 5 inches of MI8 |
| 2023/07/31 | T1: 1.22 pm- 1.52 pm<br>T2: 1.53 pm - | 1 | 1 | 1 | 1 | T1: 1.27 pm moving 1.40 pm xsens crushed<br>T2: 1.58 pm moving Xsens crushed |
| 2023/11/03 | 3.02 am - 3.24 am (UTC) | 1 | 1 | 1 | 1 | Sihan collected |
| 2023/11/13 | (UTC) | 1 | 1 | 1 | 1 | Sihan collected |
| 2023/11/14 | (UTC) | 1 | 1 | 1 | 1 | Sihan collected |
| 2023/11/16 | T1: 1.27 am - 1.55 am (UTC)<br>T2: 1.56 am - 02.41 am (UTC) | 1 | 1 | 1 | 1 | Sihan collected |
| 2023/11/17 | T1: 1.57 am - 2.22 am (UTC)<br>T2: 2.23 am - 2.55 am (UTC) | 1 | 1 | 1 | 1 | Sihan collected IDD HAS midway failed for T1 T2 没有xsens |
| 2024/04/22 | T1: 17.17 pm - 17.42 pm (UTC)<br>T2: 17.43 pm - 18.07 pm (UTC) | 1 | 1 | 1 | 1 | S21 failed Both T1 and T2 MI8 horrible reset |
| 2024/05/12 | Static: 20.09 pm - 21.45 pm (UTC) | 1 | 1 | 0 | 1 | S21 did not have C |
| 2024/08/14 | T1: 17.56 pm - 18.44 pm (UTC)<br>T2: 19.10 pm - 19.53 pm (UTC) | 1 | 1 | 0 | 1 | Sandesh collected S21 did not have C<br>Lever arm: total: 1.55 m<br>Right: 0.4 m,<br>down: 1.0 m,<br>forward: 1.3 m |

### 2.3.1 按实验目的找数据

- 2021 年 8 月 8 日的 T1、T2 分别在车顶和仪表台采集。2022 年 10 月 9 日包含停车场静态、城区和高速路段。
- 2021 年 6 月 2 日 Mi 8 的原始版 `MI8_210602_track1.21o` 保留约 2–3 分钟静止起步，`MI8_210602_track1_k.21o` 则去掉了这段。两版可用来对照初始化。

### 2.3.2 杆臂记录

表中保留了 2022 年 10 月 10 日、2023 年 7 月 27 日和 2024 年 8 月 14 日的原始测量值。最后一次记录的三个分量合成约为 1.69 m，原表总长为 1.55 m，应用前要核对测量端点。

<a name="york-thesis"></a>

## 2.4 从博士论文回查实验

论文里同一天的同一趟车，可能按两部手机拆成两组结果，也可能只截取其中一段。三个表里的编号各自独立。

| 论文位置 | 样本 | 对应的研究问题 |
|---|---|---|
| 第四章表 4.2，第 84 页 | 10 条手机路测样本，含同一时段的不同手机 | 原始观测特性与手机增强 PPP |
| 第五章表 5.1，第 105 页 | 2021 年 11 月 30 日、8 月 8 日、10 月 12 日，按表中顺序为 24、27、23 分钟，采用 GPS 时 | RTK、PPP、混合 PPP/RTK 与 IMU 紧组合 |
| 第六章表 6.4，第 130 页 | 下表列出的 4 段 | Galileo HAS 与广播产品辅助手机定位 |

| 表 6.4 数据编号 | 日期 | 手机 | 分析时长 |
|---|---|---|---:|
| 1 | 2022-10-09 | S21+ | 21 分钟 |
| 2 | 2022-10-10 | Mi 8 | 28 分钟 |
| 3 | 2023-07-26 | S21+ | 36 分钟 |
| 4 | 2023-07-31 | S21+ | 25 分钟 |

例如表 6.4 的第 3 组正好和 7 月 26 日 T1 的总时长一致，T1 可以作为优先查找的候选。最后仍要核对手机文件的起止历元。采集表混有当地时间和 UTC，表 5.1 用 GPS 时，跨午夜时单凭日期很容易配错。表 4.2 的个别日期和台账也有出入，其中第 7、8 行结束时刻早于开始时刻，我没有据此改写台账。

<a name="has"></a>

## 2.5 与路测配套的 HAS 日志

我把 HAS 改正数据单独建索引。手机在路上跑了半小时，改正数却可能连续记录了几周。它们按实际时间交集配对。

| 来源 | 原笔记列出的覆盖日期 |
|---|---|
| NovAtel Decoder，2022 | 10 月 5～11 日。目录名含 `278285`，其中 2022 年第 285 天为 10 月 12 日，末日以文件时间戳为准 |
| NovAtel Decoder，2023 | 7 月 19 日至 8 月 15 日 |
| NovAtel Decoder，2024 | 5 月 7～14 日 |
| HAS IDD，2023 | 11 月 2、13、15、16 日 |
| HAS IDD，2024 | 2 月 3 日、4 月 22 日、7 月 12 日、7 月 18 日至 8 月 15 日 |

11 月 17 日的路测备注提到 IDD 中断，但独立的 IDD 清单没有列出当天。我会先按时间戳检查相邻日期的文件，再决定有没有可用区间。论文第六章评估改正产品时，2023 年取的是 7 月 26 日至 8 月 1 日这一周，范围小于整个归档时段。

低成本接收机对照的旧记录还列出 2022-08-05、08-10 和 09-03 三个候选日期，以及 OEM7 Track 2、OEM7 Track 3 和 Mosaic Track 3。配对时我先按日期、轨迹和有效历元逐一核对，再固定同一套产品比较接收机。

## 资料出处

《实验器材与数据集》中的 York Uni datasets 和 HAS dataset。Ding Yi，*Smartphone Precise Positioning in Urban Environments Using Internal GNSS and IMU Sensors*，York University，2024 年 4 月。设备与布设见第 48～52 页，2020 年实验见第 58 页，图表编号和页码沿用论文印刷页。

---

[返回实验器材与数据集](Equipment-and-Datasets) · [上一篇 1 实验器材](Experiment-Equipment) · [下一篇 3 中山大学 SYSUNav 数据集](SYSUNav-Datasets)
