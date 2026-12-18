# 手机 PPP/INS 对照实验

[返回数据集与实验复现](Datasets-and-Reproduction) · [GNSS 中断与航位推算](GNSS-Outages-and-Dead-Reckoning)

我用 1130track3k 原稿整理手机 PPP、MI8 惯导与 Xsens 惯导的对照配置。该批次采用 GIM2 非组合模型，九组由三个 GNSS 模式和三种 IMU 条件交叉组成。

| GNSS 模式 | 无 IMU | MI8 IMU | Xsens IMU |
| --- | --- | --- | --- |
| SF | SF | SF/MI8 | SF/Xsens |
| DF | DF | DF/MI8 | DF/Xsens |
| SFDF | SFDF | SFDF/MI8 | SFDF/Xsens |

## 输入与处理

我以 MI8 1130track3k RINEX 为共同 GNSS 输入，将对应批次的 MI8 或 Xsens IMU、ANTEX、SP3、CLK、DCB/BSX 和 IONEX 放入实验清单。原稿列出观测文件 MI8_1130_track3k.21o、DOY 334 的 GBM 轨道/钟、CAS 偏差及 ESRG IONEX。使用前核对产品时间、钟/偏差信号、观测码和连续弧段。统一静态初始化、配置、解算时段及参考轨迹。

## Outage B

旧测试把处理历元 915–925 标作仅惯导传播，926 重置读入。MI8 日志另试约 2 秒的时间调整，Xsens 试过陀螺零偏。需从原始文件将处理历元号对应到 GPST；历元 915 不是统一的 GPS 时间。将手动时间、初始姿态或偏差调整单列为敏感性组，并保留同窗、无这些调整的基线。

按共同历元分别报告水平和三维误差、速度误差、恢复时间、观测数、拒绝数和参考解状态。定位误差的对照需将设备输出转换至同一参考点。[批处理、坐标转换与结果评估](Batch-Processing-and-Evaluation)

## 2021-11-30 Track 3 k 的九种组合

原稿的 RINEX 名称为 `MI8_1130_track3k.21o`。产品年份及年积日为 2021/334，包含 GBM 的 5 分钟 SP3 与 30 秒 CLK、CAS DCB、`esrg3340.21i` 和 IGS14 ANTEX。九种运行是 SF、DF、SFDF 各配 GNSS-only、MI8 IMU、Xsens IMU。原记录为 GIM2 非组合，保存各配置的实际观测频点，尤其区分 DF 与将单频卫星并入解算的 SFDF。

中断历史记录对 MI8 时间做过约 2 s 的调整，Xsens 另有姿态和零偏干预。按参考时钟对齐后再比较三种 IMU 条件，分别记录 GNSS 恢复、重置与数据截短。历史记录中的人工变更要随结果标注，以便区分基线与复盘分支。

## OneNote 来源

- **PPP equations.docx** → 「2021 RS投稿文章处理数据 （1130track3k）」「其他数据处理」「0630meeting」「0707 meeting」「0714 meeting」
- **Software.docx** → 「Kinematic」「papers」
