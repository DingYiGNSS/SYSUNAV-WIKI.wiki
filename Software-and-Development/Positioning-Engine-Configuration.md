# YorkUPPP、Jaqen 与 SYSUNav 配置和排错

[返回软件与开发](Software-and-Development)

我按观测、产品和状态组织定位配置，供同一组解算复现。OneNote 中的旧路径、个人配置和历元 patch 用作历史诊断线索，通用配置以当前程序为准。

## 配置分层

| 部分 | 保存内容 |
| --- | --- |
| Input | OBS/NAV/IMU、轨道、钟差、DCB/OSB、ANTEX、真值 |
| Products | 星座产品、信号偏差基准、天线及对流层模型 |
| Processing | Static/Kinematic、SF/DF、组合/非组合、星座和截止高度角 |
| Preprocessing/Filter | 相位使用、周跳检测、预拟合剔除、IMU 松/紧组合 |
| Output | solution、model、postfit、cycleSlip、state/matrix 和日志级别 |

旧 Jaqen 配置例记录了 kinematic、双频、GREC、smartphone、loosely coupled 和多种调试输出。选项名会随版本变化，运行前对照当前解析代码并保存程序打印的有效配置。

## 排错步骤

1. 保存 commit、配置文件、输入清单与可复现命令。
2. 找到首个异常历元/卫星，对照信号码、频率、钟差和偏差产品。
3. 将几何距离、卫星钟、PCO/PCV、对流层、相位缠绕、码偏差分项打印。
4. 检查矩阵维度、状态索引、单位、创新和验后残差符号。
5. 用已知历元/卫星建立小测试，再跑完整数据。
6. 保留修复前后基线，不把单历元硬编码改状态当默认程序行为。

Jaqen 曾输出 gnsspos、prnInfoOutput、model/debug、matrix、cycleSlip、NMEA 等文件。不同版本可能增删字段；选择能够重现解算和故障定位的输出子集。

## 输出文件与状态索引

| 原稿文件 | 用来查什么 |
| --- | --- |
| gnsspos、NMEA、KML | 定位解、轨迹及解状态。转换前核对输出时间和坐标。 |
| prnInfoOutput、navsig、cycleSlip | 卫星和频点是否被选中、信号码、失锁和错误重置。 |
| gnssmodel、gnssdebug、afterFilterOutput | 逐项改正、验前/验后残差和更新后记录。 |
| matrix | 状态索引、设计矩阵、协方差和改正向量。 |

2024-08-14 的 Jaqen 状态调试页给出一个 54 维 deltaX 示例，包含位置/速度、钟漂移、对流层、分星座钟差与后续电离层、模糊度和接收机 DCB。部分索引原稿带问号，应对照 measIx2StatesIx 和实际日志判定，尤其应检验没有观测的星座是否还占槽位。另有 2022-09-28 的 SF-PPP 回归记录，可用相同卫星对照几何项与码观测日期，诊断旧版可跑而新版失败的问题。

## 旧版与新版定位差异的首个历元

原稿中一组 SF-PPP 回归对照显示，同一颗 PRN 的无电离层伪距只差数米，计算的几何距离却差约 465 万米。先核对两版是否实际读到同一周内秒、导航记录与卫星 ID，再核对发射时刻、钟差和轨道来源。比较值按同一历元和卫星列成表，避免将不同处理分支的数组索引直接等同。

输出文件名可沿用 YorkU 原记录，包含接收机、日期、权模型、滤波器、星座及组合模式。另存机器可读的实际配置，尤其注明发布版本和输入产品。排查 SYSUNav 时按 Todo List 分开记录接收机 DCB、速度估计与周跳，逐项收敛到最小可复现运行。

## OneNote 来源

- **Software.docx** → 「York U」「10.19 merge后的问题」「Jaqen」「ConfigurationsController」「潜在问题总结」「Todo List」
- **Jaqen.docx** → 「Jaqen (smartphone RTK/PPP/IMU) 代码研究」「Output 文件」「York Jaqen HAS深度debug总结」「2024-8-14 debug」
- **PPP equations.docx** → 「Jaqun 1028会议之前的一些程序」「2022/09/28 debug」
