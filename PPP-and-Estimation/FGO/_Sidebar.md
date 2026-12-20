### SYSUNAV-WIKI

[首页](Home)

<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/GNSS-Fundamentals">GNSS 定位基础</a></summary>
<a name="sidebar-gnss-fundamentals"></a>
<ol>
<li><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/GNSS-Signals-and-RINEX">多星座信号与 RINEX</a></li>
<li><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/GNSS-Broadcast-Ephemeris-and-Corrections">广播星历与观测改正</a></li>
<li><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/GNSS-Logger">手机原始观测与 GNSS Logger</a></li>
<li><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/GNSS-Cycle-Slips">GNSS 周跳</a></li>
</ol>
</details>

<details open>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/PPP-and-Estimation">PPP 与参数估计</a></summary>
<a name="sidebar-ppp-and-estimation"></a>
<ol>
<li><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/PPP-UCUD-IF-and-DCB-OSB">UCUD PPP 与 IF PPP、DCB 与 OSB</a></li>
<li><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/SLS-Matrix-Assembly-YorkU-PPP-and-Jaqen">SLS 矩阵组装与历元更新</a></li>
<li>
<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/EKF-01-KF-and-EKF-Derivation">EKF、自适应估计与粒子滤波</a></summary>
<a name="ekf-chapters"></a>
<p>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/EKF-01-KF-and-EKF-Derivation">3.1 KF 与 EKF 推导</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/EKF-02-SLS-and-YorkU-PPP">3.2 SLS 与 YorkU PPP</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/EKF-03-IAE-and-Diagnostics">3.3 IAE 与随机模型诊断</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/EKF-04-Particle-Filter-vs-EKF">3.4 粒子滤波与 EKF</a>
</p>
</details>
</li>
<li>
<details open>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/FGO-Home">因子图优化（FGO）</a></summary>
<a name="sidebar-fgo-chapters"></a>
<p>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/FGO-01-LS-SLS-EKF">4.1 从 LS、SLS 和 EKF 到 FGO</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/FGO-02-Two-Epoch-PPP">4.2 两个历元手算 PPP</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/FGO-03-Factors-and-Equations">4.3 因子图与数学推导</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/FGO-04-Uncombined-PPP">4.4 PPP 因子与设计矩阵</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/FGO-05-PPP-IMU-Example">4.5 PPP/IMU 手算与 KF 对照</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/FGO-06-IMU-Preintegration">4.6 IMU 预积分与紧组合</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/FGO-07-Sliding-Window">4.7 滑动窗口与边缘化</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/FGO-08-Implementation">4.8 EKF 对照、代码与学习路线</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/FGO-09-Multi-Epoch-Estimation">4.9 多历元联合平差与卡尔曼滤波</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/FGO-10-Relinearization-and-Experiments">4.10 重新线性化与对照实验</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/FGO-11-iSAM-and-iSAM2">4.11 滑动窗口、iSAM 与 iSAM2</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/FGO-12-GTSAM-and-PPP-IMU">4.12 GTSAM 与 PPP/IMU 求解器</a>
</p>
</details>
</li>
<li>
<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/AR">GNSS 模糊度固定与 LAMBDA</a></summary>
<a name="ar-chapters"></a>
<p>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/AR-Integer-Estimation#chapter-01">5.1 模糊度固定的基本原理与经典方法</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/AR-Integer-Estimation#chapter-02">5.2 ILS 整数搜索与搜索范围确定</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/AR-Conditional-Search#chapter-03">5.3 条件估计与加权平方距离的严格推导</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/AR-Conditional-Search#chapter-04">5.4 逐层搜索、剪枝与搜索顺序</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/AR-LAMBDA-Reduction#chapter-05">5.5 LAMBDA 整数去相关的数学原理</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/AR-LAMBDA-Reduction#chapter-06">5.6 LDL 分解与高维条件距离的数学基础</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/AR-LAMBDA-Reduction#chapter-07">5.7 Z 矩阵的构造：Integer Gauss 与 Permutation</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/AR-LAMBDA-Example#chapter-08">5.8 LAMBDA 完整数值算例：Reduction 到 Search</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/AR-Validation#chapter-09">5.9 模糊度检验：Ratio、GLR 与 VSD</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/AR-Validation#chapter-10">5.10 PAR、BIE 与固定后位置更新</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/AR-RTKLIB#chapter-11">5.11 RTKLIB 源码学习与参考资料</a>
</p>
</details>
</li>
<li><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/PPP-AR-Decoupled-Clock">PPP-AR 解耦钟模型与 YorkU 实现</a></li>

</ol>
</details>

<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Real-Time-Products-and-Ionosphere">实时产品与电离层</a></summary>
<a name="sidebar-real-time-products-and-ionosphere"></a>
<ol>
<li><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Real-Time-PPP-and-RTCM">实时 PPP 数据流与 RTCM</a></li>
<li>
<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Ionosphere-Constraints-and-Estimation">电离层约束与估计</a></summary>
<a name="ionosphere-methods"></a>
<p>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Ionosphere-Constraints-and-Estimation">2.1 PPP-IC 电离层约束定位</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/M-GIM-CCL-and-VTEC">2.2 M_GIM 的 CCL 与 VTEC 建图</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/PPP-AR-and-STEC-Estimation">2.3 PPP-AR 与 STEC 提取</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/VTEC-Mapping-SH-nonSH-and-POLY">2.4 VTEC 建图（SH、nonSH 与 POLY）</a>
</p>
</details>
</li>
<li><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/GNSS-Augmentation-HAS-GDGPS-CLAS-MADOCA-PPP-B2b">GNSS 高精度增强服务与改正数获取指南</a></li>

</ol>
</details>

<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Multi-Sensor-Fusion">多传感器融合</a></summary>
<a name="sidebar-multi-sensor-fusion"></a>
<ol>
<li>
<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/IMU-Frames-Mechanization-and-Lever-Arm">坐标系与 IMU 航位推算</a></summary>
<a name="fusion-1-chapters"></a>
<p>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/IMU-Frames-Mechanization-and-Lever-Arm#frames">1.1 坐标系</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/IMU-Frames-Mechanization-and-Lever-Arm#imu">1.2 IMU 测量、对准与机械编排</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/IMU-Frames-Mechanization-and-Lever-Arm#turn">1.2.9 匀速右转算例</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/IMU-Frames-Mechanization-and-Lever-Arm#drift">1.2.10 航位推算误差增长</a>
</p>
</details>
</li>
<li>
<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/GNSS-INS-Integration">GNSS 与 IMU 组合导航</a></summary>
<a name="fusion-2-chapters"></a>
<p>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/GNSS-INS-Integration#sync">2.1 时间同步与杆臂</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/GNSS-INS-Integration#error">2.2 误差状态与协方差传播</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/GNSS-INS-Integration#lc">2.3 GNSS/INS 松组合</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/GNSS-INS-Integration#ppptc">2.4 PPP/IMU 紧组合</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/GNSS-INS-Integration#rtktc">2.5 RTK/IMU 紧组合与 PPP/RTK 混合解</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/GNSS-INS-Integration#feedback">2.6 EKF 更新与反馈</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/GNSS-INS-Integration#tests">2.7 手机车载实验</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/TDCP-PPP-IMU">2.8 TDCP 在 PPP 与 PPP/IMU 中的应用</a>
</p>
</details>
</li>
<li>
<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Camera-Projection-and-Visual-Constraints">相机</a></summary>
<a name="fusion-3-chapters"></a>
<p>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Camera-Projection-and-Visual-Constraints#camera-projection">3.1 相机坐标与像素投影</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Camera-Projection-and-Visual-Constraints#camera-parallax">3.2 由平移视差估计深度</a>
</p>
</details>
</li>
<li>
<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/LiDAR-Deskew-and-Point-to-Plane">激光雷达</a></summary>
<a name="fusion-4-chapters"></a>
<p>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/LiDAR-Deskew-and-Point-to-Plane#lidar-deskew">4.1 帧内运动与点云去畸变</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/LiDAR-Deskew-and-Point-to-Plane#lidar-plane">4.2 点到平面残差与可观方向</a>
</p>
</details>
</li>
<li>
<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Camera-Lidar-FAST-LIVO2-RTK">FAST-LIO2 与 RTK</a></summary>
<a name="fusion-5-chapters"></a>
<p>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Camera-Lidar-FAST-LIVO2-RTK#lio-odometry">5.1 点云配准与局部里程计</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Camera-Lidar-FAST-LIVO2-RTK#lio-alignment">5.2 局部轨迹到固定 ENU 的对齐</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Camera-Lidar-FAST-LIVO2-RTK#lio-rtk">5.3 初始对齐与持续 RTK 位置约束</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Camera-Lidar-FAST-LIVO2-RTK#lio-variants">5.4 FAST-LIO2、FAST-LIVO2 与 RTK 的观测分工</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Camera-Lidar-FAST-LIVO2-RTK#lio-tests">5.5 同一段小车数据的对照</a>
</p>
</details>
</li>
</ol>
</details>

<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-and-Development">软件与开发</a></summary>
<a name="sidebar-software-and-development"></a>
<ol>
<li>
<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-VS-Code">VS Code 调试 IonoLib 与 AI 辅助开发</a></summary>
<p>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-VS-Code#dev-code-1">1.1 IonoLib 启动命令与工作目录</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-VS-Code#dev-code-2">1.2 工程与编译环境</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-VS-Code#dev-code-3">1.3 构建任务与调试配置</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-VS-Code#dev-code-4">1.4 从 main 到卫星筛选</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-VS-Code#dev-code-5">1.5 Linux 与远程调试</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-VS-Code#dev-code-6">1.6 VS Code 中的 Codex 与 ChatGPT</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-VS-Code#dev-code-7">1.7 Source Control 分支合并</a>
</p>
</details>
</li>
<li>
<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-Visual-Studio">Visual Studio 里的 IonoLib 工程</a></summary>
<p>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-Visual-Studio#dev-vs-1">2.1 解决方案与三个项目</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-Visual-Studio#dev-vs-2">2.2 LIB 和 EXE 项目的创建</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-Visual-Studio#dev-vs-3">2.3 头文件、库目录和库名</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-Visual-Studio#dev-vs-4">2.4 静态库、导入库与 DLL</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-Visual-Studio#dev-vs-5">2.5 项目宏与最终输出路径</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-Visual-Studio#dev-vs-6">2.6 F5 启动配置</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-Visual-Studio#dev-vs-7">2.7 Visual Studio 分支合并</a>
</p>
</details>
</li>
<li>
<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-Git-Extensions">Git Extensions 分支合并与 KDiff3</a></summary>
<p>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-Git-Extensions#dev-git-1">3.1 工作区、暂存区与提交</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-Git-Extensions#dev-git-2">3.2 master 与 origin/master</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-Git-Extensions#dev-git-3">3.3 A 和 B 修改同一行的复现</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-Git-Extensions#dev-git-4">3.4 KDiff3 的 A、B、C 与分支对应</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-Git-Extensions#dev-git-5">3.5 三种筛选条件的输出对照</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-Git-Extensions#dev-git-6">3.6 完成合并、回到主分支与推送</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-Git-Extensions#dev-git-7">3.7 合并错误的恢复</a>
</p>
</details>
</li>
</ol>
<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Software-and-Development#software-existing-notes">已有工程与数据处理笔记</a></summary>
<ul>
<li><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Positioning-Engine-Configuration">YorkUPPP、Jaqen 与 SYSUNav 配置和排错</a></li>
<li><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/GNSS-Processing-Tools">Ginan、NET_DIFF、Inertial Explorer 与 RTKLIB</a></li>
<li><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/IonoLib-Architecture">IonoLib 代码结构与开发记录</a></li>
<li><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Build-and-Collaboration">工程构建与协作</a></li>
<li><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Batch-Processing-and-Evaluation">批处理、坐标转换与结果评估</a></li>
</ul>
</details>
</details>

<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Equipment-and-Datasets">实验器材与数据集</a></summary>
<a name="sidebar-equipment-and-datasets"></a>
<ol>
<li>
<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Experiment-Equipment">实验器材</a></summary>
<p>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Experiment-Equipment#ugv">1.1 学院智能网联无人小车</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Experiment-Equipment#span">1.2 NovAtel SPAN、天线与功分器</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Experiment-Equipment#mosaic">1.3 Septentrio mosaic-go 与 mosaic-X5</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Experiment-Equipment#xsens">1.4 Xsens MTi-7 与 MTi-670</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Experiment-Equipment#phones">1.5 手机和其他 GNSS 接收机</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/Experiment-Equipment#base">1.6 中大楼顶基站</a>
</p>
</details>
</li>
<li>
<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/YorkU-Datasets">约克大学 YorkU 数据集</a></summary>
<p>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/YorkU-Datasets#york-setup">2.1 楼顶静态实验与车载实验</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/YorkU-Datasets#york-road">2.2 同一条路上的四类环境</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/YorkU-Datasets#york-log">2.3 2021 至 2024 年采集记录</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/YorkU-Datasets#has">2.4 与路测配套的 HAS 日志</a>
</p>
</details>
</li>
<li>
<details>
<summary><a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/SYSUNav-Datasets">中山大学 SYSUNav 数据集</a></summary>
<p>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/SYSUNav-Datasets#route">3.1 校园测试路线</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/SYSUNav-Datasets#sysunav-rig">3.2 同一辆小车上的四部手机</a><br>
<a href="https://github.com/DingYiGNSS/SYSUNAV-WIKI/wiki/SYSUNav-Datasets#sysunav-data">3.3 一次采集里有哪些数据</a>
</p>
</details>
</li>
</ol>
</details>
