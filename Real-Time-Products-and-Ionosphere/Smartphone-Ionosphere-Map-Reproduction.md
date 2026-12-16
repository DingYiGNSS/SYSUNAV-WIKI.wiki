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

真实手机原始观测没有公开。Notebook 的 Phones 样例由 VTEC 地图、穿刺点、斜路径映射因子、人口模型、DCB 簇和测量噪声合成。OneNote 记录了合成观测的噪声标准差。运行时读取 Notebook 的实际参数。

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

## 从公开地图生成 Phones 样例

论文公开的 VTEC 图覆盖 2023 年 9 月至 2024 年 5 月，时间间隔为 10 分钟。Notebook 用公开的人口密度与当地时段确定模拟手机的分布，再从已公开的手机 DCB 聚类统计分配设备偏差。用卫星 ECEF 坐标确定视线与 350 km 薄壳的交点，从对应 S2 单元读 VTEC。先乘映射因子得到斜向含量，再叠加设备偏差和随机噪声。原笔记的合成噪声以 TECU 表示。

```math
\sigma_{\mathrm{sim}}=\frac{70}{\sqrt{60}}\,\mathrm{TECU}\approx 9.0\,\mathrm{TECU}.
```

设地球等效半径为 R、薄壳高度为 h、站端高度角为 E。在球形薄壳近似下，穿刺点处的天顶角给出映射因子 M。

```math
\begin{aligned}
M(E)&=\left[1-\left(\frac{R\cos E}{R+h}\right)^2\right]^{-1/2}, \\ \mathrm{STEC}_{\mathrm{pred}}&=M(E)\,\mathrm{VTEC}_{\mathrm{IPP}} .
\end{aligned}
```

天顶方向可用 M 等于 1 检查角度单位。低高度角下，同样的 VTEC 插值误差会放大为更大的斜向误差。

## Toulouse 对照的三类结果

| 输入或图层 | 用于复现 |
| --- | --- |
| `vtec_maps/vtec_YYYY_MM_DD.csv.gz` | 读取 S2 网格上的 VTEC 与不确定度，按 UTC 历元对齐。 |
| `TLSE00FRA` 的 2023-11-05 RINEX 与 CAS DCB | 用真实接收机的双频码及同日偏差解算斜向 TEC。 |
| `sat_xyz.csv.gz` | 2023-11-05 20:00 UTC 的卫星地心坐标，建立对应视线。 |
| Phones | 半透明散点，使用模拟观测拟合和演示。 |
| Monitoring Station | Toulouse 实测对照，按同一卫星和时段匹配。 |
| 黑色箱线 | 用公开地图与真实视线预测的 STEC。 |

验证时保存 PRN、信号码、地图历元、穿刺点和高度角。若安装的数据包包含三维视图和赤道异常动画，前者的观测视线来自地面站，后者逐帧显示地图。三组结果应按图例对应各自来源。

## OneNote 来源

- **Software.docx** → 「Google-GIM-Smartphones」
