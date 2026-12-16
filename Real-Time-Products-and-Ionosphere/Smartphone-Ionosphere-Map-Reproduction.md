# 手机电离层地图复现

[返回实时产品与电离层](Real-Time-Products-and-Ionosphere)

Google-GIM-Smartphones 资料包提供作者基于真实手机观测生成的全球 VTEC 地图及 Notebook，但不公开手机原始观测。Notebook 中的手机观测是根据公开地图、人口密度、DCB 统计和卫星位置合成的样例数据。

## 数据来源

| 数据 | 角色 |
| --- | --- |
| vtec_maps 逐时压缩 CSV | 公开的最终 VTEC 地图；OneNote 记录约 2023-09 至 2024-05、每 10 分钟一幅 |
| Toulouse RINEX | 真实地面监测站观测，用于独立验证地图预测 STEC |
| Bias-SINEX | 卫星和接收机码偏差产品 |
| sat_xyz | 示例历元卫星 ECEF 坐标 |
| 人口 S2 网格、DCB 聚类 | 生成模拟手机分布和设备偏差 |

真实手机原始观测没有公开。Notebook 的 Phones 样例由 VTEC 地图、穿刺点、斜路径映射因子、人口模型、DCB 簇和测量噪声合成。OneNote 记录示例噪声约为 70/√60 TECU；运行时应以当前 Notebook 参数为准。

## 复现流程

1. 读取 VTEC CSV 的时间、网格索引、VTEC 和标准差。
2. 使用同一 UTC 时刻的卫星坐标、接收机位置和穿刺点高度计算映射因子。
3. 对地面站码观测做一致的偏差改正并计算参考 STEC。
4. 分开绘制真实地面站验证、模拟 Phones 观测和地图预测。
5. 固定随机种子，保存人口/DCB/噪声/插值参数和输入文件清单。
6. 报告空间覆盖、时间分辨率、测量噪声和 VTEC 不确定度。

地图视频和三维图展示的是 VTEC 网格或地面站视线，不应标注成公开的真实手机轨迹。

## 可复核的 Toulouse 对照

原稿以 TLSE00FRA 2023-11-05 观测配合当日 CAS Bias-SINEX 和示例卫星位置。CSV 以 utc_sec 表示 10 分钟窗中心，vtec 与 vtec_stddev 分别为网格估计及其标准差，单位 TECU。用地面站观测构造同信号的 GF 码并校正 DCB，再跟地图的视线预测对比。绘图应区分真实 Monitoring Station 散点、合成 Phones 散点和地图预测箱线。

合成流程将视线与原记录中的 350 km 薄壳相交，取参考 VTEC 乘映射因子，加入从公开 DCB 聚类抽取的接收机偏差和测量噪声。按人口 S2 网格与当地时间模拟观测密度。重跑时保存薄壳高度、地图版本、随机种子和样本时间窗。仿真拟合用于做示例验证，独立一致性由地面站数据提供。

## OneNote 来源

- **Software.docx** → 「Google-GIM-Smartphones」
