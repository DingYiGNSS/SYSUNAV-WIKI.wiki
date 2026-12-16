# PPP-AR 解耦钟模型与 YorkU 实现

[返回 PPP 与参数估计](PPP-and-Estimation) · [GNSS 模糊度固定与 LAMBDA](AR)

PPP-AR 的整数固定依赖一致的相位钟、码偏差、信号和整数模糊度基准。解耦钟模型（DCM）把码钟与相位钟相关项分开，以便相位偏差产品支持整数模糊度估计。YorkU 页面记录配置、SLS Float 和 AR 的代码顺序，本页以该记录建立复现路线。

## 输入与信号分配

OneNote 的 YorkUPPP 配置列出 GPS L1/L2/L5、Galileo E1/E5a/E5b/E6 和北斗 B1I/B2I/B3I 等信号，具体信号优先级取决于 RINEX 文件和产品偏差基准。

| 输入 | 核对重点 |
| --- | --- |
| OBS | 信号码、相位单位、LLI、频率映射和每历元可用观测 |
| 轨道/钟差 | 产品参考点、时标、卫星钟参考信号及改正龄期 |
| DCB/OSB | 卫星/接收机、信号顺序、单位、时间区间和基准 |
| 天线 | ANTEX 型号、PCO/PCV、频率和坐标轴 |
| AR 选项 | 相位弧段、参考星、候选数、Ratio/其他检验与失败策略 |

OSB 是信号相关改正。不同产品即使同为 GPS L1，也可能分别以 C1C、C1W 或 C1P 为参考。码信号与偏差不一致时，浮点解可能正常而整数性质失效。

## YorkUPPP 处理顺序

1. 读取配置、观测和产品，按星座与信号映射频率。
2. 执行码/相位质量控制、频率组合及偏差改正。
3. 形成残差、设计矩阵和观测权。
4. 运行顺序最小二乘，迭代状态、计算验后残差并拒绝异常观测。
5. 输出 PPP Float 位置和模糊度协方差。
6. 在构造可固定的模糊度前应用与相位钟匹配的相位偏差，并核对参考星与基准约束。
7. 搜索整数候选，验收通过后用整数约束更新位置并标记固定解。

原稿中 LAMBDA 变换矩阵 Z 是当时未解决的问题；现有 [AR 教程](AR) 补上该推导。

## 参考星、组合与固定接口

同一星座的一条相位钟基准可吸收参考星模糊度中的公共项。对其他卫星形成相对于参考星的模糊度时，设计矩阵和协方差要随变换一并更新。更换参考星前保存旧基准、共视弧段和新旧状态映射。若参考星发生周跳且无法安全重参数化，重新初始化受影响弧段。

```math
\lambda_{\mathrm{WL}}=c/(f_1-f_2),\qquad \lambda_{\mathrm{NL}}=c/(f_1+f_2)
```

这些波长用于各自定义的宽巷和窄巷整数。IF 相位中的浮点偏差不能直接除以任意波长后取整。原学习记录涉及 applySinexbiascorrection、FilterPRwithCP、selectReferenceSatellite、constrainReferenceSatellite 和 fixAmbiguitiesV3，可依次检查产品读取、信号筛选、Float 状态及固定接口。以程序日志确认各步实际顺序与适用模式。

| 星座 | 原稿常见查找顺序或参考例 |
| --- | --- |
| GPS | L1 优先表含 C1C/C1W；L2 含 C2L/C2P/C2W；L5 含 C5X/C5Q/C5I。CODE IF 示例为 C1W/C2W。 |
| Galileo | E1 含 C1X/C1C，E5b 含 C7X/C7Q，E5a 含 C5X/C5Q，E6 记录 C6X。CODE IF 示例为 C1C/C5Q。 |
| GLONASS | 原记录为 C1P/C1C 与 C2P/C2C，还需匹配实际频道及接收机偏差。 |
| 北斗 | 区分 BDS-2、BDS-3 的信号码和波长。B2b 的现代信号码按 RINEX 版本核验，不沿用旧实验映射。 |

对固定失败保留 Float，报告候选维数、参考星和最佳/次佳距离；分别看错误固定率与固定率。示例搜索与验证过程见 [LAMBDA 完整算例](AR-LAMBDA-Example)。

## OneNote 来源

- **PPP equations.docx** → 「PPP-AR(DCM)公式学习」「PPP-AR YORK程序学习」
- **GNSS 定位基础** → 「多星座信号与 RINEX」「广播星历与观测改正」
