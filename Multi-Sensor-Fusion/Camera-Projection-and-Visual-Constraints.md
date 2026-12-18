# 3 相机

[多传感器融合](Multi-Sensor-Fusion) · [上一节 2.8 TDCP 在 PPP 与 PPP/IMU 中的应用](TDCP-PPP-IMU) · [下一章 4 激光雷达](LiDAR-Deskew-and-Point-to-Plane)

<a name="ms3"></a>

## 章节目录

- [3.1 相机坐标与像素投影](#camera-projection)
- [3.2 由平移视差估计深度](#camera-parallax)

<a name="camera-projection"></a>

## 3.1 相机坐标与像素投影

前两章已用 IMU 推算相机曝光时刻的车辆姿态和位置。假设路边有一根杆，在地图里的三维坐标为 $`P^w`$。相机能观测到的是这根杆在图像里的方向。为了把两者联系起来，先把它转到相机光心。

相机采用常见的光学坐标系，x 向右、y 向下、z 向前。令 $`C_b^w`$ 把车体系转到局部地图，$`\ell_{IC}^b`$ 从 IMU 指向光心，$`C_b^c`$ 是车体到相机的安装旋转。于是

```math
P^c=C_b^c\left[(C_b^w)^{\mathsf T}(P^w-p_I^w)-\ell_{IC}^b\right]
=[X,Y,Z]^{\mathsf T}.
```

光心与空间点连成一条射线，在距光心一个单位的平面上交于 $`(X/Z,Y/Z)`$。对去畸变图像，乘像素焦距并加上主点坐标，

```math
u=f_xX/Z+c_x,\qquad v=f_yY/Z+c_y,\qquad Z>0.
```

取 $`f_x=f_y=600`$ 像素，主点 $`(640,360)`$。空间点 $`(1,0.5,5)`$ m 投到 $`(760,420)`$。把点换成 $`(2,1,10)`$ m，像素仍是 $`(760,420)`$。深度不同的两个点可以落在同一条视线上。

![相机投影和雷达的点面残差](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Multi-Sensor-Fusion/assets/fusion/observations.png)

*图 16　左图中两个空间点落在同一像点。右图中，雷达点与已有墙面的法向距离可以直接用米表示。*

<a name="camera-parallax"></a>

## 3.2 由平移视差估计深度

假设相机水平向右平移 0.2 m，朝向不变，场景静止。近点的横坐标从 1 m 变为 0.8 m，像素从 760 变为 736。远点从 2 m 变为 1.8 m，像素从 760 变成 748。由两次投影相减，

```math
\Delta u=\frac{f_x B}{Z},\qquad Z=\frac{f_x B}{\Delta u}.
```

已知基线 $`B=0.2`$ m，24 像素视差对应 5 m，12 像素对应 10 m。这是横向平移且光轴平行的简化情形。纯旋转没有这种三角测量基线，单目相机若不知道平移长度，也不能单靠上述关系恢复米制尺度。

在实际图像里，可以用特征点的实测像素减去预测投影，得到重投影残差。也可以把一小块图像投到下一帧，比较对应像素的亮度。两种方法都依赖曝光时刻的姿态、相机内参和外参。若相机以 30°/s 转动，时间错开 10 ms，主点附近仅旋转就可能造成约 $`600\times(30\pi/180)\times0.01=3.14`$ 像素偏差。

把相机的初步实验定在同一根路灯杆上。先对静态图像核对投影，再比较直行和转弯时的误差。直线时基本正确、转弯时整片图像沿一个方向偏，值得回去查时间偏移和安装旋转。滚动快门还需要考虑不同行的曝光时间。

---

[多传感器融合](Multi-Sensor-Fusion) · [上一节 2.8 TDCP 在 PPP 与 PPP/IMU 中的应用](TDCP-PPP-IMU) · [下一章 4 激光雷达](LiDAR-Deskew-and-Point-to-Plane) · [资料与公式索引](Multi-Sensor-Fusion#fusion-references)
