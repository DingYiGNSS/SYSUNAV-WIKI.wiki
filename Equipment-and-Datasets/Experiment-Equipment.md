# 1 实验器材

[实验器材与数据集](Equipment-and-Datasets) · **1 实验器材** · [2 约克大学 YorkU 数据集](YorkU-Datasets) · [3 中山大学 SYSUNav 数据集](SYSUNav-Datasets)

<a name="equipment"></a>

## 章节目录

- [1.1 学院智能网联无人小车](#ugv)
- [1.2 NovAtel SPAN、天线与功分器](#span)
- [1.3 Septentrio mosaic-go 与 mosaic-X5](#mosaic)
- [1.4 Xsens MTi-7 与 MTi-670](#xsens)
- [1.5 手机和其他 GNSS 接收机](#phones)
- [1.6 中大楼顶基站](#base)

我把小车上的设备分成两组。第一组随车交付，负责车辆本身的感知和导航。第二组是我为了比较手机定位、独立接收机和组合导航加上去的。照片里同样是一个白色的天线罩，接到哪台接收机、最后输出哪个点的位置，会直接影响后面的误差计算。

<a name="ugv"></a>

## 1.1 学院智能网联无人小车

### 1.1.1 车体与安装位置

![学院无人小车侧面与中间设备舱](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Equipment-and-Datasets/assets/equipment/ugv-side.jpeg)

*学院无人小车。中间的设备舱用来放接收机、惯性传感器和采集电脑，手机与天线的相对位置见第三章。*

![学院无人小车各传感器位置示意](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Equipment-and-Datasets/assets/equipment/ugv-layout.png)

*随车系统的位置示意。图中标出车顶激光雷达和 GNSS 天线、前视相机、毫米波雷达、超声波雷达及线控底盘。*

我从《智能网联小车产品说明书》里摘出几项对轨迹分析有用的参数。阿克曼转向下，车头、后轴中心和车顶天线在弯道上各走一条弧。即便三个设备的定位都很准，画出的轨迹也未必重合。

| 项目 | 说明书标称值 | 处理数据时的用途 |
|---|---|---|
| 底盘 | 前轮阿克曼转向，后置后驱 | 车体运动方向和转弯分析 |
| 长 × 宽 × 高 | 1,993 × 964 × 1,657 mm | 了解安装空间。加装传感器后的高度另量 |
| 轴距、轮距 | 1.10 m、0.80 m | 建立车辆运动模型时的几何参数 |
| 最小转弯半径 | 2.5 m | 判断急弯附近各安装点的轨迹差异 |
| 整备质量、动力电池 | 200 kg，60 V / 67 Ah，约 4 kWh | 记录所用平台规格 |

### 1.1.2 随车传感器

| 设备 | 说明书数量 | 能提供的信息 |
|---|---:|---|
| 16 线激光雷达 | 1 | 360° 扫描点云。手册列出 5、10、20 Hz 三种转速设置 |
| 前视摄像头 | 1 | 前方道路、路标及周围场景图像 |
| 毫米波雷达 | 1 | 目标距离、相对速度和角度 |
| 超声波雷达 | 8 | 车身周围的近距离障碍物 |
| GNSS/惯性组合导航单元 | 1 | 车辆定位和定向，含主、辅天线接口 |

这张表对应说明书第 6～12 页。第 43～44 页还给出了相机与点云录包的例子。能在车上看到雷达，只能说明这台车有相应硬件。具体哪一趟保留了点云、图像或底盘数据，要回到那一趟的文件中查。

### 1.1.3 随车惯导的坐标轴

说明书第 23、26 页把随车惯导的三个正方向定义为 **X 向右、Y 向前、Z 向上**。按该手册的双天线布置，车尾主天线负责定位，车头辅助天线用于定向。这里的主辅关系只对应随车系统。实验加装的 GNSS-850 和功分器单独记录。

例如，我从随车定位天线向后轴中心量杆臂，假定后轴中心位于天线正前方 0.30 m、下方 1.20 m，坐标就是 $`(0, +0.30, -1.20)\,\mathrm{m}`$。如果软件要的是后轴中心指向天线，三个分量同时取反。这两个数字只是坐标符号的例子。

<a name="span"></a>

## 1.2 NovAtel SPAN、天线与功分器

### 1.2.1 SPAN 组合导航设备

中大的设备记录写的是 `PW7720E1-FDD-RZN-TBE-P1`。按 NovAtel 的型号对照，`PW7720E1` 对应 **PwrPak7D-E1**。我在清单里保留完整订货号，这样既可以按 SPAN 搜索，也可以回到具体设备核对型号。York 论文只在相应实验中注明 OEM7 或 SPAN，没有据此给每趟 York 实验补填中大这台设备的订货号。

| 名称 | 在实验中对应的内容 |
|---|---|
| SPAN | GNSS 与惯性组合导航。做参考轨迹时还需要核对数据质量、解状态和输出参考点 |
| PwrPak7D-E1 | 中大笔记所列的一体式设备。硬件支持双天线输入，实际接法由该次接线决定 |
| NovAtel GNSS-850 | 笔记记录配套 1 副。车顶天线与机舱中的惯性测量中心有一段距离 |
| 天线功分器 | 把同一副天线收到的信号分送到两台接收机，便于在相同天线条件下比较 |

### 1.2.2 设备舱里的连接关系（Payload）

![机舱中标注的 mosaic-go、天线功分器、SPAN、Xsens 和处理电脑](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Equipment-and-Datasets/assets/equipment/payload.jpeg)

*设备舱实拍。右上方是天线功分器，右侧是 SPAN，左上方是 mosaic-go，左下方是 MTi-670，右下方是采集电脑。*

顺着照片里的同轴线看，共用天线的两条支路分别通往 SPAN 和 mosaic-go。两台接收机看到的天线环境更接近，手机仍然通过各自的内置天线接收信号。这样做有一个好处，分析 GNSS 数据时，我可以先比较共天线的两个接收机，再把手机放进来比较。

我还会另记三个点，分别是 GNSS 天线参考点、SPAN 的惯性测量中心、最终输出位置对应的点。若后处理已把结果平移到手机位置，做误差统计时再加一次同样的杆臂，转弯处就会出现随车身方向变化的偏差。

<a name="mosaic"></a>

## 1.3 Septentrio mosaic-go 与 mosaic-X5

### 1.3.1 设备名称和接口

中大照片和采集笔记里写的是 **mosaic-go AP55**。我保留 AP55 作为查找原始记录的标记。机壳可以辨认出 mosaic-go，内部板卡型号还需要从设备信息核实。York 论文明确写到的 **mosaic-X5** 单独列在第二章。

| 天线与状态灯 | USB、存储卡与串口 |
|---|---|
| ![mosaic-go 正面和主天线接口](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Equipment-and-Datasets/assets/equipment/mosaic-front.png) | ![mosaic-go 的 USB 和 TF 卡槽](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Equipment-and-Datasets/assets/equipment/mosaic-ports.png) |

照片里 `RF_IN1` 有实际接头，`RF_IN2` 位置只有面板标注。仅凭这个标注无法判断设备有两路射频输入。

### 1.3.2 自动记录和手动记录

我把 RxControl 中改动的两件事分开记。一件决定此刻有没有往卡里写，另一件决定重启后是否沿用当前设置。

| 目的 | 原笔记中的设置 | 实际检查 |
|---|---|---|
| 将观测写到卡上 | `Communication → Output Settings → SBF Output`，选择 `DSK1` | 卡上有新文件，设备运行时文件持续增长 |
| 选记录内容 | 按固件中提供的 `RinexMeas3` 或 `Rinex` 等块组，设置输出间隔 | 导出一小段，检查历元间隔、星座、信号和载波相位字段 |
| 开机沿用 | `File → Copy Configuration`，`Current → Boot` | 重启后检查新文件是否自动生成 |
| 恢复按需启动 | 把对应磁盘输出流设为 `Off / Disabled`，再将当前配置复制到 Boot | 确认自动流已关闭。下一次手动开启记录后再核对文件 |

我把 `Current → Boot` 理解为保存一份当前配置。保存前也要看其他输出有没有临时改动。这里走的是 **SBF 输出**，块组名称含有 Rinex 也不能证明卡上已经生成 RINEX 文本。若拿到的是 SBF，我保留原文件，另外转换再处理。

<a name="xsens"></a>

## 1.4 Xsens MTi-7 与 MTi-670

| York 实验中的 MTi-7 | 中大平台上的 MTi-670 |
|---|---|
| ![笔记中的 MTi-7](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Equipment-and-Datasets/assets/equipment/mti7.png) | ![笔记中的 MTi-670 开发板](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Equipment-and-Datasets/assets/equipment/mti670.png) |
| 博士论文中与 Mi 8 的惯性数据比较，分析航位推算和短时失锁 | 设备舱照片中标为 IMU，与 SPAN、mosaic-go 和四部手机一起采集 |

两款设备都具备 GNSS/INS 相关能力。在我自己的组合算法里，最先查的是记录中有没有逐历元的三轴角速度和三轴加速度。若拿到的是设备已经融合过的姿态或位置，我会把它单独作为一种导航解。两类数据放进同一个滤波器时，还要考虑它们是否用了相同的观测。

同一段转弯是很好的检查片段。我把手机和 Xsens 的时间统一、坐标轴转到相同方向，再看角速度峰出现的时刻。如果每次都前后差一段固定时间，就先回到时间戳定义和记录延迟去查。

<a name="phones"></a>

## 1.5 手机和其他 GNSS 接收机

| 实验地点 | 设备 | 我用它来比较什么 |
|---|---|---|
| York | Xiaomi Mi 8、Samsung Galaxy S21+ | 手机 GNSS 原始观测和内置 IMU。2022 年 7 月 4 日 T1 还记有 Pixel 6 |
| York | NovAtel OEM7、SwiftNav Piksi、Septentrio mosaic-X5 | 论文不同实验中的测地级和低成本接收机，具体搭配见第二章 |
| 中大 | Mi 8、Redmi、华为 Mate 40、Samsung Galaxy S21+ | 同车、同时段的多手机观测，安装距离见第三章 |

<a name="base"></a>

## 1.6 中大楼顶基站

| 楼顶天线 | 楼顶接收机机柜 |
|---|---|
| ![楼顶固定天线安装位置](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Equipment-and-Datasets/assets/equipment/roof.jpeg) | ![机柜中的基站接收机](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Equipment-and-Datasets/assets/equipment/rack.jpeg) |

楼顶有天宝（Trimble）和华测（CHCNAV）的设备。天线和接收机都在楼顶，数据通过网线传到 **10 楼机房**保存。小车数据和基站数据分开存，所以做差分后处理时，我按同一时间段配对，再核对参考站坐标、天线高和观测是否连续。现有照片没有给出每一根天线和机柜端口的一一对应关系。

## 资料出处

- 《实验器材与数据集》中的设备清单、现场照片和 RxControl 操作记录。《智能网联小车产品说明书》V1.0 第 6～12、23、26、43～44 页。
- [NovAtel PwrPak7 型号对照](https://docs.novatel.com/OEM7/Content/PDFs/Translated_Docs/PwrPak7_Taiwan_D29743.pdf#page=2) · [SPAN 参考坐标系](https://docs.novatel.com/OEM7/Content/SPAN_Operation/Definition_Reference_Frames.htm) · [GNSS-850 与 PwrPak7 选件](https://docs.novatel.com/OEM7/Content/PDFs/PreviousVersions/PwrPak7_Installation_Operation_Manual_v5.pdf#page=152)
- [Septentrio mosaic-go](https://www.septentrio.com/en/products/gnss-receivers/gnss-receiver-modules/mosaic-go-evaluation-kit) · [RxTools 手册](https://www.septentrio.com/system/files/support/rxtools_v25.0.0_user_manual.pdf) · [Xsens MTi-7](https://www.xsens.com/sensor-modules/xsens-mti-7-gnss-ins) · [Xsens MTi-670](https://www.xsens.com/sensor-modules/xsens-mti-670-gnss-ins)

---

[返回实验器材与数据集](Equipment-and-Datasets) · [下一篇 2 约克大学 YorkU 数据集](YorkU-Datasets)
