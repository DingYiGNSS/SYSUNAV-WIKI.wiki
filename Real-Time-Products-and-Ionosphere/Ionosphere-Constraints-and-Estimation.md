# 电离层约束与估计

[返回实时产品与电离层](Real-Time-Products-and-Ionosphere)

本页介绍如何用双频观测估计电离层、如何把全球电离层图（GIM）作为 PPP 的外部约束，以及如何检查区域、全球和实时解的可观性。

- [GIM 电离层约束与观测质量检查](#gim-电离层约束与观测质量检查)
- [斜向 TEC 与 VTEC](#斜向-tec-与-vtec)
- [区域与全球电离层估计](#区域与全球电离层估计)
- [实时估计的可观性](#实时估计的可观性)

## GIM 电离层约束与观测质量检查

IF 组合已经消去一阶电离层项。UCUD 模型若保留逐星斜电离层状态，可用 GIM 提供带权伪观测。令 $`I_{\mathrm{GIM}}`$ 为 GIM 给出的斜路径延迟，$`I_s`$ 为该星电离层状态，$`\sigma_{\mathrm{GIM}}`$ 为对应标准差。使用约束前，要把 GIM 转换到状态采用的参考频率和偏差基准。

```math
I_s-I_{\mathrm{GIM}}=\varepsilon_{\mathrm{GIM}},\qquad
w_{\mathrm{GIM}}=\frac{1}{\sigma_{\mathrm{GIM}}^2}.
```

这条伪观测为电离层状态增加一行约束。若同一份 GIM 已用于修正观测或建立先验，应检查是否重复计权。要检查设计矩阵中的电离层列、约束残差、权值单位和卫星映射是否一致。权值过强会把 GIM 误差传到接收机钟差、位置及模糊度。原程序记录提到 formMisclosureMatrix 和 formDesignMatrixP1L1P2L2Measurements，应按运行版本确认残差、设计矩阵和 GIM2 选项是否走相同分支。

验收 UCUD、IF 与 GIM 约束时，用相同的码信号、产品、截止高度角、时段及参考解。记录每类观测行数、有效卫星、先验方差、GIM 权重、验前和验后残差、剔除与复位历元。对照结果时分开报告无约束 UCUD、GIM 约束 UCUD 和 IF 解，以辨认组合噪声与外部电离层先验的影响。

## 斜向 TEC 与 VTEC

双频几何无关码组合消去共同的几何距离和钟差。对于已经完成信号偏差处理的伪距 $`P_1`$ 和 $`P_2`$，观测差的一阶电离层项与斜向总电子含量（STEC）的关系为

```math
P_1-P_2=40.3\left(\frac{1}{f_1^2}-\frac{1}{f_2^2}\right)\mathrm{STEC}+\varepsilon.
```

频率以 Hz 表示，STEC 以 electrons/m² 表示，距离项以米表示。输入采用 TECU 时，先乘以 10¹⁶。若以第一频率的斜延迟作为 PPP 状态，GIM 的 STEC 按下式转成延迟后再入阵。

```math
I_{\mathrm{GIM}}=\frac{40.3}{f_1^2}\,\mathrm{STEC}_{\mathrm{GIM}}.
```

从 VTEC 地图得到 STEC 时，按时间与电离层穿刺点插值，再用薄壳映射因子转换到卫星视线方向。用相位平滑几何无关码组合可降低码噪声。平滑前检查两频观测的连续性，周跳后重新起弧。报告采用的高度角截止、格网和时间插值方式。 [手机电离层地图复现](Smartphone-Ionosphere-Map-Reproduction)

## 区域与全球电离层估计

OneNote 的 M_GIM 区域算例只使用 GPS。先读取 RINEX 和 SP3，以 `Get_P4.m` 形成平滑后的几何无关码，再由 `Get_nonSH_G.m` 组装区域电离层方程。每条有效 P4 对应一行。原稿的一天算例有 24,905 条有效观测，30 s 采样的 120 个历元对应一小时。删除缺观测卫星时，卫星坐标与 P4 必须按同一 PRN 映射同步调整。

| 场景 | 程序入口与核对项 |
| --- | --- |
| 区域估计 | `Get_nonSH_G.m`。核对站网范围、时间分块和非整数阶球谐基函数的参数定义。结果可在 `M_Results/nonSH.mat` 中检查。 |
| 全球估计 | `Main_SH.m`、`Get_SH_G.m`、`Plot_SH.m`。核对全球覆盖、球谐阶数及输出时间和地图格网。 |
| 输出检查 | 保存电离层系数 `IONC`、单位权标准差 `m0` 和协方差信息 `NN`，同时核对残差和格网。 |

完整保留到最高阶 $`L`$ 的实球谐模型中，每个时间层的系数个数为

```math
n_{\mathrm{SH}}=(L+1)^2.
```

## 实时估计的可观性

组装设计矩阵后，按观测覆盖检查秩和奇异值，明确每条伪观测约束的对象和权重。后处理可利用更长时间窗的时空信息。实时逐历元估计应分别检查用于定义参考基准的约束，以及描述电离层随时间变化的动态先验。星座、卫星或观测类型变化后，再核对活动状态列和先验协方差的对应关系。

对比实时和后处理结果时，使用相同的时段、穿刺点和地图格网。记录输入电离层估计的是平滑几何无关码，还是由 PPP 解算输出的斜电离层量。 [IonoLib 代码结构与开发记录](IonoLib-Architecture)

## OneNote 来源

- **PPP equations.docx** → 「PPP-IC 公式总结」「SF-DF现状（2021.12.29总结）」
- **Software.docx** → 「Mosgim2」「Equations」「Regional」「GLOBAL」「Changes」「Smoothed pesudorange」「PPP method」「issues」
