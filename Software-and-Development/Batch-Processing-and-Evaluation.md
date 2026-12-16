# 批处理、坐标转换与结果评估

[返回软件与开发](Software-and-Development) · [GNSS 基础](GNSS-Fundamentals)

批处理需要让每张图、每组统计都能追溯到原始文件、配置、真值、软件版本和处理窗口。OneNote 的 functions 规划包含坐标/时间、数据阅读、真值、误差统计和绘图等可复用工具；论文专属脚本依赖旧版 debug 格式时要注明。

## 任务 manifest

每项运行保存数据路径与 hash、起止历元、接收机、天线/杆臂、RINEX 观测码、轨道钟差/DCB/IONEX 产品、程序 commit、配置、真值框架、输出路径和完成状态。不同参数组分别存档，不覆盖输出。

## 坐标、时间和指标

| 工具/指标 | 需要定义 |
| --- | --- |
| ECEF ↔ LLH | 椭球、经纬角单位、椭球高或正高 |
| ECEF → ENU | 参考点和轴序 |
| GPST/DOY/ToW | 时区、闰秒、周回绕及星座时标 |
| Horizontal RMS | 东/北误差与共同历元掩码 |
| 3D RMS / P95 | 垂向参考、不确定度和异常值规则 |

```math
\mathrm{RMS}_{H}=\sqrt{\frac{1}{N}\sum_{k=1}^{N}(e_{E,k}^2+e_{N,k}^2)}
```

对算法比较同时报告水平 RMS、中位数、P95、收敛时间、可用率、固定率和处理时长。使用同一真值框架和有效历元掩码。

## 绘图和结果阅读

York/PPP debug、prnInfoOutput 和 range-error 文件支持分析只有伪距的卫星：按高度角、SNR、验前/验后残差和双差距离误差绘图。Paper 专属脚本要求旧版 debug 输入，不能假设新版输出兼容。画图脚本需保存数据选择和误差定义，确保图中每个结果都可从原始 solution 复算。

## 实验脚本的对应关系

| 原稿入口 | 用途 |
| --- | --- |
| CoorAndTimeTrans.py | XYZ↔LLH、XYZ→ENU、日期→DOY、日期→GPS 时间、ToW→ToD。输出明确时标和椭球。 |
| Statistics.py | rms、per_rms 等。原函数的百分数截取口径需查代码，不能直接把 per_rms 当作 P95。 |
| process_pos_20210602、process_pos_ppp_IMU | 比较 MI8 起步段、EKF、PPP/IMU 或 OEM RTK。 |
| process_pos_ppp_differentApps | 对照不同 GNSS 日志应用，先核对共同星座、信号码和时段。 |
| HorizontalErrors_plot.py、Record_solutions、Find_files | 试验自动绘图、结果登记及索引。 |
| papers 中的 CEPPP 脚本 | 对仅有码观测的卫星绘制高度角、信号强度、预拟合/验后残差与双差距离误差。 |

如果速度由前后位置差分得出，单独记录差分区间、时间间隔和缺历元处理，不与程序直接估出的速度混用。同一组对照至少保存各算法原始可用率和共同掩码误差两种结果，避免共同历元筛选隐藏某算法频繁失效。

## 将历史脚本绑定到输入与结果

| 原脚本 | 对照内容 |
| --- | --- |
| `process_pos_ppp_IMU` | 2020-09-08 手机 PPP 和手机/Xsens PPP/INS，用 OEM7 RTK 比较整段、停车场与郊区的水平误差。 |
| `process_pos_ppp_differentApps` | 2021-04-09 对比 Geo++ 与 GNSS/IMU Logger，另可与 NET_DIFF 结果核对。 |
| `process_pos_smartphoneKinematicEKF` | 2021-04-09 对读 SLS 和 EKF 的水平误差，留存先验状态、验后状态和速度。历史记录将脚本标为未完成。 |
| `process_pos_20210602` | 比较有无静态起步段时 SLS、EKF-only 和 EKF-integration 的结果。 |

运行同一批试验时，为每条曲线另存绝对时标、轨迹参考点与掩码。按真值共同有效区间计算误差，同时报告各模式的有效率，避免丢失历元掩盖误差。标注遮挡、静态和运动区间后再算分段统计。

## OneNote 来源

- **Software.docx** → 「Matlab」「Static」「Kinematic」「Python (Ding)」「main」「functions」「papers」
- **PPP equations.docx** → 「其他数据处理」
