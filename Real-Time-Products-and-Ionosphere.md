# 实时产品与电离层

[Wiki 首页](Home)

RTCM 与 SSR 数据流、Galileo HAS、产品基准、码偏差和电离层建模。

## 主题目录

- [实时 PPP 数据流与 RTCM](#topic-real-time-ppp-and-rtcm)
- [SSRZ 解码与 SSI 读入](#topic-ssrz-and-ssi)
- [Galileo HAS 接收、解码与数据索引](#topic-galileo-has-decoding)
- [HAS、SP3 与多源 SSR 一致性](#topic-has-sp3-and-ssr-consistency)
- [DCB、OSB 与电离层估计](#topic-code-biases-and-ionosphere)
- [手机电离层地图复现](#topic-smartphone-ionosphere-map-reproduction)

<a name="topic-real-time-ppp-and-rtcm"></a>

## 实时 PPP 数据流与 RTCM

说明观测、广播星历和实时改正流的角色，以及 GETSTREAM 实时接收与回放调试所需的输入和配置。

<a name="topic-ssrz-and-ssi"></a>

## SSRZ 解码与 SSI 读入

按卫星组、元数据、格网和高低速改正组织 SSRZ 消息，并梳理 SSI 文件读取、数据转换和接入处理链的接口。

<a name="topic-galileo-has-decoding"></a>

## Galileo HAS 接收、解码与数据索引

对照 Galileo HAS 的网络分发与接收机 SBF 记录，整理 HASlib 解码、输出格式和数据覆盖时间。

<a name="topic-has-sp3-and-ssr-consistency"></a>

## HAS、SP3 与多源 SSR 一致性

比较 HAS、SP3 与其他 SSR 产品的轨道参考点、卫星钟基准和信号偏差，给出逐星逐历元比较所需的对齐条件。

<a name="topic-code-biases-and-ionosphere"></a>

## DCB、OSB 与电离层估计

整理 DCB、DSB、OSB 与电离层状态的关系，再对照区域、全球电离层建模和各处理链中的估计基准。

<a name="topic-smartphone-ionosphere-map-reproduction"></a>

## 手机电离层地图复现

索引手机电离层地图的复现材料，说明如何读取 VTEC、计算视线 STEC、运行 Notebook 和理解示例使用的合成观测。
