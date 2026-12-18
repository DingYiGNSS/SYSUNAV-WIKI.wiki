# Ginan、NET_DIFF、Inertial Explorer 与 RTKLIB

[返回软件与开发](Software-and-Development) · [RTKLIB LAMBDA](AR-RTKLIB#chapter-11)

我把 OneNote 里的 Ginan/PEA、NET_DIFF、Inertial Explorer 和 RTKLIB 使用与调试入口汇总在这里。跨工具比较用相同的观测、产品、处理模式、坐标框架和参考点。

## 工具入口

| 工具 | OneNote 使用场景 | 复现记录 |
| --- | --- | --- |
| Ginan/PEA | Linux、CMake、Boost、YAML、VS Code 和 gdb | release、YAML、产品、build 与完整运行日志 |
| NET_DIFF | 网页选择 OBS 和产品、Static/Kinematic 后提交处理 | 页面选项、滤波器、输出和网页版本 |
| Inertial Explorer | GNSS/INS 处理及 Geographic 结果输出 | base 坐标/高、天线、广播星历、模式和真值 |
| RTKLIB | RINEX、RTK/PPP 与 LAMBDA | commit、配置、观测码、基准站和解状态 |

OneNote 的 NET_DIFF 静/动态对比只代表当时页面、软件版本和数据，不能概括当前服务能力。

## Ginan / PEA 调试顺序

1. 按项目版本准备 Linux、CMake、Boost 和 YAML 等依赖。
2. 使用 VS Code 执行 CMake configure/build，保存配置和编译日志。
3. 按 YAML 指定程序选项、输入产品和工作目录。
4. 用 gdb/launch 配置传入运行参数并设置断点。
5. 从入口跟踪每历元、每卫星和每站处理，保存输出与 release 说明。

定位结果的精密产品和时间系统需在所有工具间对齐。RTKLIB 的 Reduction 与 Search 映射见 AR 第 11 章。

## 从界面和日志复核实际配置

NET_DIFF 旧笔记在 Obs Type/Path 选择 RINEX 所在目录，再指定 rover 文件。注意其 L1/L3 等界面标签需由实际配置和信号码解释。IE 旧流程在 Tools → Download Service Data 选择处理时段及广播星历，结果可用 Geographic 模式导出。我从一小段数据核对输入、输出高程类型和基准，之后再扩大测试范围。

Ginan 旧记录中 PEA 接收 --config 参数，使用样例 YAML 检查电离层开关，然后从 mainOncePerEpoch 跟踪到逐星与逐站处理。项目配置键以运行版本为准。记录二进制、YAML 和工作目录，确认读取的是真正用于当前测试的产品与配置。

## 外部程序的对照配置

NET_DIFF 原记录的 Obs type/path 选择 RINEX 所在目录，再在 Rover 项选择文件。对照试验需明确 Static/Kinematic、使用的双频码及加载的 ORBIT/CLOCK/BSX。历史记录中 KF 可运行，LS 没有形成同等对照。比较多个软件时，记下实际生效的滤波器。

Ginan 的 PEA 原稿从 YAML 的 Ionosphere 开关进入，随后沿每历元、每卫星、每站的入口核对观测行与状态。Inertial Explorer 的对照先固定基站坐标、IMU 格式和杆臂，再挑出真值可用历元。RTKLIB 对照保存基线站、所用频段、固定模式和结果的质量标志。

## OneNote 来源

- **Software.docx** → 「GINAN」「PEA」「NET_DIFF」「IE」「Modified RTKlib」
