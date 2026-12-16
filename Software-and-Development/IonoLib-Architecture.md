# IonoLib 代码结构与开发记录

[返回软件与开发](Software-and-Development)

OneNote 中 IonoLib 的规划涵盖实时/后处理电离层、网解/用户解、多种 VTEC 模型、DCB、IONEX 和 PPP 应用。此页区分功能路线图与已验证代码，并专门说明 DCB/电离层的基准约束。

## 模块职责

| 模块 | 职责 |
| --- | --- |
| ConfigurationsController | 输入路径、时间、处理模式、星座、频点和模型选项 |
| File_Reader / Corrections | RINEX、轨道钟差、ANTEX、DCB/OSB 和 GIM |
| Preprocessing | 信号映射、周跳、平滑、时间与坐标处理 |
| Filter / AmbiguityResolution | PPP 状态、电离层、偏差和模糊度估计 |
| Iono | 区域/全球 TEC 参数化、插值及时间更新 |
| Output | 位置、VTEC、DCB、协方差、IONEX 和诊断信息 |

能力清单中的实时/后处理、多星座多频、不同接收机等级、球谐/多层模型和 HAS/GDGPS 是设计目标。每个功能另标计划、原型或已验证版本。

## 电离层与偏差 datum

接收机 DCB、卫星 DCB 和电离层常数项可能互相吸收。实时逐历元模式缺乏后处理长时间窗提供的可观性，需要按产品定义加入显式 datum 约束，并为不同变化速度的状态设动态先验。

OneNote 的 issues 讨论了卫星 DCB 零和、参考站 RDCB 固定和跨历元随机游走。这是待验证的设计建议，不能直接写成 IonoLib 当前已实现功能。实现前检查观测矩阵的 rank、SVD 奇异值、正规阵条件数、模拟数据恢复误差和约束方差。

## 回归测试

为单星座/单信号生成已知 VTEC/DCB 的合成数据，检查单位、偏差符号、rank 和参数恢复。再分别测试多站后处理、逐历元实时和产品缺失重启；保存配置、commit、站网、观测数、输出协方差与数据来源。

## 验证矩阵而不是只检查求逆

将每条 GF 码观测对接收机 DCB、卫星 DCB 和 TEC 系数的偏导按卫星、接收机、历元记录。先用 SVD 检查加入约束前后的秩与近零方向，再计算参数残差和独立观测预测差。若用每星座卫星 DCB 零和基准，将其写成独立约束行；接收机参考站约束也单独构造。额外约束是否必要由实际矩阵决定，避免固定了物理上待估的电离层背景变化。

原配置结构列出 Configs、Docs、Src 与 IonoLib.sln，规划功能还含经验模型 Klobuchar、NeQuick-G、BDGIM 及 CCL/PPP 两路。验收时明确模型只作为先验、用于改正，还是被用于独立输出。网络实时模式还需测试缺星时列映射及参考站中断后 datum 的连续性。

## OneNote 来源

- **Software.docx** → 「IONOLIB」「github」「Functionality」「Structure」「ConfigurationsController」「issues」「Mosgim2」「Equations」「Regional」「GLOBAL」「Changes」「PPP method」
