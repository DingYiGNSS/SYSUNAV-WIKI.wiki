# DCB、OSB 与电离层估计

[返回实时产品与电离层](Real-Time-Products-and-Ionosphere)

伪距码偏差和电离层延迟共同影响观测残差。Bias-SINEX 中 DSB/OSB 的信号码与符号必须结合产品钟差基准解释，不能只依据“偏差文件可读”就将其直接从任意伪距减去。

## DCB、DSB 与 OSB

| 名称 | 含义 | 使用检查 |
| --- | --- | --- |
| DCB | 两个指定码信号间的差分偏差 | 信号顺序、单位、对象和时间区间 |
| DSB | SINEX Bias 中的差分信号偏差记录 | 卫星/接收机标志、观测码对 |
| OSB | 单个观测信号的偏差 | 单信号码、钟产品参考和码/相位类型 |

OneNote 提到 MGEX Bias-SINEX DSB 与 CNES OSB。GPS C1C 转到 C1W、使用 C1W/C2W IF 产品，以及 HAS/GDGPS 的其他参考信号是不同转换路径。例：若产品定义为 DCB(C1C−C1W)，必须按该次序和产品符号改正。先用已知偏差构造单元测试，再用于跨产品比较。

## 电离层观测与 VTEC 估计

双频几何无关码组合提供斜向 TEC 信息，平滑码可降低码噪声。使用薄壳映射或球谐/多层基函数，将穿刺点的 VTEC 映射到观测方向。OneNote 的 M_GIM 流程包括 RINEX、SP3、DCB、P4/L4 平滑、观测矩阵、权阵、卫星 DCB 约束和法方程。

非整数阶球谐的参数个数由模型最高阶、最低阶和实现定义决定。区域/全球解的站网、经纬覆盖、时间窗和参数维数不同。输出保存 VTEC 系数、接收机/卫星 DCB、协方差、残差、时间和地图格网。

## datum 与实时可观性

接收机 DCB 和电离层常数项可能互相吸收，卫星 DCB 也需选 datum。OneNote 的 issues 页面讨论了卫星 DCB 零和、参考站 RDCB 固定和跨历元随机游走。这些是开发方案，不是所有产品必须统一的基准。

实施前检查设计矩阵秩和奇异值，明确伪观测约束的目标与权重。后处理长时间窗约束和实时逐历元模型的可观性不同。将秩亏约束与动态平滑先验分别设计并分别报告。

## 偏差数值检查与 M_GIM 入口

令 b_i 为加到伪距的硬件项。若 DSB 定义为 D₁₂=b₁−b₂，且实际观测是 P₁，那么 P₁−D₁₂ 落在第二个偏差基准。在只考虑硬件项的例子中，若条目为 +2 ns，应减约 0.600 m。两观测码频率不同的时候，频率相关物理项仍按实际观测值建模。不能把 DSB 换基准等同于替换整个码观测。

```math
P_1-P_2=40.3(1/f_1^2-1/f_2^2)\,\mathrm{STEC}+D_{r,12}-D_{s,12}+\varepsilon
```

上式假设卫星偏差在观测方程中取负号。频率用 Hz、STEC 用 electrons/m²；若输入 TECU，需乘 10¹⁶。平滑时按同频组合检查 P4 和 L4，周跳后重置平滑弧段。用仰角截止、MW 检查和穿刺点映射再组装设计矩阵。

| 原稿入口 | 用途 |
| --- | --- |
| read_rinex、read_sp3、read_dcb | 加载观测、星位置与接收机/卫星偏差。读取 BSX 时按站号、信号对和有效日期索引。 |
| Get_P4、Get_nonSH_G | 区域模式平滑 GF 码，估计接收机/卫星 DCB 与区域 VTEC 系数，另存不确定度。 |
| Main_SH、Get_SH_G、Plot_SH | 全球球谐模式。若完整保留至阶数 n 的实系数，系数个数为 (n+1)²。 |

Changes 原页记录过缺星删列和 C1C/C1W 偏差读入。验证时用 PRN 映射，而非将删列后位置当卫星号。Ginan 的 Smoothed pesudorange 与 PPP method 应分别记录输入给电离层估计的是平滑 GF 码还是来自定位解的电离层量，并明确 RDCB 基准。

## OneNote 来源

- **PPP equations.docx** → 「DCB」「PPP-IC 公式总结」「HAS 和 SP3 对比总结」
- **Software.docx** → 「Mosgim2」「Equations」「Regional」「GLOBAL」「Changes」「Smoothed pesudorange」「PPP method」
