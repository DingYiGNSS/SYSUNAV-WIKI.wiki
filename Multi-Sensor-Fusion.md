# 多传感器融合

[Wiki 首页](Home)

IMU 机械编排、GNSS/INS 组合、航位推算与 FAST-LIVO2-RTK。

## 主题目录

- [IMU 坐标系、机械编排与杆臂](#topic-imu-frames-mechanization-and-lever-arm)
- [GNSS/INS 松组合与 RTK、PPP 紧组合](#topic-gnss-ins-integration)
- [GNSS 中断与航位推算](#topic-gnss-outages-and-dead-reckoning)
- [相机、激光雷达与 FAST-LIVO2-RTK](#topic-camera-lidar-and-fast-livo2-rtk)

<a name="topic-imu-frames-mechanization-and-lever-arm"></a>

## IMU 坐标系、机械编排与杆臂

统一 ECEF、NED、ENU 和载体坐标系的轴向与旋转约定，串联初始对准、姿态速度位置积分和杆臂补偿。

<a name="topic-gnss-ins-integration"></a>

## GNSS/INS 松组合与 RTK、PPP 紧组合

对照 GNSS/INS 松组合、RTK/INS 紧组合与 PPP/INS 紧组合的量测、状态和反馈，并梳理时间同步和残差排查。

<a name="topic-gnss-outages-and-dead-reckoning"></a>

## GNSS 中断与航位推算

以 GNSS 中断为场景，梳理航位推算所需的初始姿态、速度和零偏，以及中断区间的误差评估方式。

<a name="topic-camera-lidar-and-fast-livo2-rtk"></a>

## 相机、激光雷达与 FAST-LIVO2-RTK

梳理相机、激光雷达和 IMU 的坐标及时间关系，说明 FAST-LIVO2 局部里程计与后端 RTK 位置约束如何形成全局轨迹。
