# 多传感器融合

[Wiki 首页](Home)

York 手机车载实验可对照两类路段的结果。同样是把手机 IMU 加到 PPP 里，在社区街道上，水平 RMS 从 1.6 m 到 1.6 m。在高架遮挡段，却从 9.0 m 降到了 6.3 m。两组数据来自同一张表，惯导算法也没有换。

从 IMU 原始读数开始推导。手机放在仪表台上，车还没动，加速度计已经有一个接近 9.8 的读数。车匀速右转时，车速表没变，加速度计又多了一个水平分量。等车开到桥下，GNSS 暂时给不出位置，恰好要靠这些读数把车的位置往前推。

![手机车载采集与参考系统](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Multi-Sensor-Fusion/assets/fusion/yi-setup.png)

*图 1　车载实验配置。手机记录待处理的数据，NovAtel SPAN 经后处理得到参考轨迹。原图取自博士论文图 2.8，第 50 页。*

> 论文中的图、表和式号均来自 2024 年 4 月在 York University 完成的博士论文 *Smartphone Precise Positioning in Urban Environments Using Internal GNSS and IMU Sensors*。图注中注明“算例”的数值由本文给定条件计算。涉及程序的部分沿用 OneNote 的历史记录。

## 主题目录

1. <a name="ms1"></a><a name="topic-imu-frames-mechanization-and-lever-arm"></a>[坐标系与 IMU 航位推算](IMU-Frames-Mechanization-and-Lever-Arm)
   - <a name="frames"></a>[1.1 坐标系](IMU-Frames-Mechanization-and-Lever-Arm#frames)
   - <a name="imu"></a>[1.2 IMU 测量、对准与机械编排](IMU-Frames-Mechanization-and-Lever-Arm#imu)
     - <a name="turn"></a>[1.2.9 匀速右转算例](IMU-Frames-Mechanization-and-Lever-Arm#turn)
     - <a name="drift"></a>[1.2.10 航位推算误差增长](IMU-Frames-Mechanization-and-Lever-Arm#drift)
2. <a name="ms2"></a><a name="topic-gnss-ins-integration"></a><a name="topic-gnss-outages-and-dead-reckoning"></a>[GNSS 与 IMU 组合导航](GNSS-INS-Integration)
   - <a name="sync"></a>[2.1 时间同步与杆臂](GNSS-INS-Integration#sync)
   - <a name="error"></a>[2.2 误差状态与协方差传播](GNSS-INS-Integration#error)
   - <a name="lc"></a>[2.3 GNSS/INS 松组合](GNSS-INS-Integration#lc)
   - <a name="ppptc"></a>[2.4 PPP/IMU 紧组合](GNSS-INS-Integration#ppptc)
   - <a name="rtktc"></a>[2.5 RTK/IMU 紧组合与 PPP/RTK 混合解](GNSS-INS-Integration#rtktc)
   - <a name="feedback"></a>[2.6 EKF 更新与反馈](GNSS-INS-Integration#feedback)
   - <a name="tests"></a>[2.7 手机车载实验](GNSS-INS-Integration#tests)
   - <a name="tdcp-ppp-imu"></a>[2.8 TDCP 在 PPP 与 PPP/IMU 中的应用](TDCP-PPP-IMU)
3. <a name="ms3"></a>[相机](Camera-Projection-and-Visual-Constraints)
   - <a name="camera-projection"></a>[3.1 相机坐标与像素投影](Camera-Projection-and-Visual-Constraints#camera-projection)
   - <a name="camera-parallax"></a>[3.2 由平移视差估计深度](Camera-Projection-and-Visual-Constraints#camera-parallax)
4. <a name="ms4"></a>[激光雷达](LiDAR-Deskew-and-Point-to-Plane)
   - <a name="lidar-deskew"></a>[4.1 帧内运动与点云去畸变](LiDAR-Deskew-and-Point-to-Plane#lidar-deskew)
   - <a name="lidar-plane"></a>[4.2 点到平面残差与可观方向](LiDAR-Deskew-and-Point-to-Plane#lidar-plane)
5. <a name="ms5"></a><a name="topic-camera-lidar-and-fast-livo2-rtk"></a>[FAST-LIO2 与 RTK](Camera-Lidar-FAST-LIVO2-RTK)
   - <a name="lio-odometry"></a>[5.1 点云配准与局部里程计](Camera-Lidar-FAST-LIVO2-RTK#lio-odometry)
   - <a name="lio-alignment"></a>[5.2 局部轨迹到固定 ENU 的对齐](Camera-Lidar-FAST-LIVO2-RTK#lio-alignment)
   - <a name="lio-rtk"></a>[5.3 初始对齐与持续 RTK 位置约束](Camera-Lidar-FAST-LIVO2-RTK#lio-rtk)
   - <a name="lio-variants"></a>[5.4 FAST-LIO2、FAST-LIVO2 与 RTK 的观测分工](Camera-Lidar-FAST-LIVO2-RTK#lio-variants)
   - <a name="lio-tests"></a>[5.5 同一段小车数据的对照](Camera-Lidar-FAST-LIVO2-RTK#lio-tests)

---

<a name="fusion-references"></a>

## 资料与公式索引

| 来源 | 对应内容 |
|---|---|
| OneNote 整理稿 `IMU.docx` | 坐标系变化、DCM、11 月的设备轴向更正、比力、对准、机械编排、松紧组合、YorkU 调试片段、`TOR_s` 和杆臂 |
| 博士论文第 2.3 节，第 32–43 页 | 式（2.14）至（2.19）初始对准，式（2.20）至（2.36）机械编排，式（2.37）至（2.46）紧组合与 EKF |
| 论文第 2.5 节和第 5 章 | 表 2.2、图 2.8、图 5.1–5.7、表 5.1–5.6、图 5.18。含论文中的实验图和本文重绘结果 |
| 论文第 6.4.4 节，第 140–142 页 | HAS 与广播产品结合的手机 PPP/IMU 实验，图 6.15 |
| 既有多传感器笔记 | 早期杆臂记录、CTRV、Outage B、SYSUNav 流程及小车 FAST-LIVO2 与 RTK 方案 |

**延伸资料**

- [Android SensorEvent](https://developer.android.com/reference/android/hardware/SensorEvent) 与 [Motion sensors](https://developer.android.com/develop/sensors-and-location/sensors/sensors_motion) 用于核对手机轴向、输出单位和比力口径。
- [OpenCV 相机模型](https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html) 给出相机投影、内参和畸变模型。
- [FAST-LIO2 原论文](https://arxiv.org/abs/2107.06829) 和 [FAST_LIO 项目](https://github.com/hku-mars/FAST_LIO) 用于对照直接点云配准与增量地图。
- [FAST-LIVO2 项目](https://github.com/hku-mars/FAST-LIVO2) 用于区分加入图像后的前端与本地另加的 RTK 约束。

[第 1 章 坐标系与 IMU 航位推算](IMU-Frames-Mechanization-and-Lever-Arm) · [GNSS 原始观测与 Logger](GNSS-Logger) · [PPP/IMU 的因子图例子](FGO-05-PPP-IMU-Example) · [IMU 预积分](FGO-06-IMU-Preintegration)
