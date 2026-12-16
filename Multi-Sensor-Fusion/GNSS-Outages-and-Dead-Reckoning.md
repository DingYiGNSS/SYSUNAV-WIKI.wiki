# GNSS 中断与航位推算

[返回多传感器融合](Multi-Sensor-Fusion)

GNSS 中断时，INS 使用最近的位置、速度、姿态和 IMU 零偏继续传播，误差随中断时长和运动状态积累。受控试验需明确断流历元及恢复策略，并保留无人工调整的基线。

## Outage 测试流程

1. 从连续观测确定断流区间，并检查期间是否仍有有效 GNSS 更新。
2. 在统一历元保存中断前的状态与协方差。
3. 中断内只运行 INS 预测，传播过程噪声，不引入伪 GNSS 量测。
4. 恢复 GNSS 后检查时间、卫星、周跳和模糊度弧段，按程序规则重初始化。
5. 与连续 GNSS 结果按共同历元对齐，绘制水平、高程、速度和姿态误差随时间变化。

短时定位误差对初始航向、速度和零偏敏感。手机和低等级 IMU 还需检查时间对齐与轴向。

## OneNote outage B

1130track3k 的调试笔记曾对 processed epoch 915–925 跳过融合，并在 926 重置 IMU reader。MI8 还尝试约 2 秒时间调整；Xsens 笔记则尝试不同陀螺偏差。这是特定文件的诊断步骤，不是通用 outage 算法。正式试验应通过配置生成同一 outage 窗口，保持所有算法起始状态一致。

## CTRV 运动模型

Constant Turn Rate and Velocity 模型假设水平速度和转弯率在一步内近似恒定，适合简化平面轨迹预测，不替代三维惯导机械编排。OneNote 特别要求核实零转率极限和 yaw 角范围。应用前统一 ENU/NED 轴序、正转方向、弧度/度和航向来源。

## CTRV 的离散算例

在水平平面取航向 ψ 从 x 指向 y 为正，速度大小 v、角速度 ω 近似恒定。转弯时积分速度的 x/y 分量。角速度趋近零时，用直行极限，避免除零。

```math
\begin{aligned}\Delta x&=\frac{v}{\omega}[\sin(\psi+\omega\Delta t)-\sin\psi]\\\Delta y&=\frac{v}{\omega}[\cos\psi-\cos(\psi+\omega\Delta t)]\\(\Delta x,\Delta y)_{\omega\to0}&=v\Delta t(\cos\psi,\sin\psi)\end{aligned}
```

例如 v=10 m/s、ψ=0、Δt=1 s 时，零转率应得到 (10,0) m。若程序给的是北起顺时针航向，应先转换到本例的轴定义。用直线与左右转各一组数据核对方向，再分析 Outage A、B；对各区段分别报告末端漂移和恢复至指定误差阈值所需的时间。

## OneNote 来源

- **PPP equations.docx** → 「Dead reckoning 处理」「CTRV运动学模型」「Dataset2:MI8_210602_track1_k.21o」
- **Multi-sensors.docx** → 「IMU原理」
