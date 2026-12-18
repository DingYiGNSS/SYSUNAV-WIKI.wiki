# 2.4　从 STEC 到 VTEC 建图：SH、nonSH 与 POLY

[实时产品与电离层](Real-Time-Products-and-Ionosphere) · [2.1 PPP-IC 电离层约束定位](Ionosphere-Constraints-and-Estimation) · [2.2 M_GIM 的 CCL 与 VTEC 建图](M-GIM-CCL-and-VTEC) · [2.3 PPP-AR 与 STEC 提取](PPP-AR-and-STEC-Estimation) · **2.4 VTEC 建图（SH、nonSH 与 POLY）**

上一节最后算出了一条 GPS 视线的 STEC，约为 34.016 TECU。按卫星高度角换算，得到 VTEC 为 20 TECU。到这里我只知道了**一个穿刺点、一个时刻**的 VTEC。假如我想画一张整点的电离层图，格网正好落在两个穿刺点之间，这个格点应该填多少？

我把建图拆成两次计算。第一次，把所有穿刺点的经纬度和时间代进去，利用观测值解出一组系数。第二次，系数保持不变，把坐标换成待求格点的经纬度，逐点算出 VTEC。两次计算用的是同一条公式，第一次未知的是系数，第二次未知的是格点值。

我在 M_GIM 里看到的三个入口分别是 `Main_SH.m`、`Main_nonSH.m` 和 `Main_POLY.m`。为了弄清这三条分支的区别，我先固定一条视线，看它们各自在设计矩阵中写了什么，再用同一批数据各画一张图。

| 模型 | 我用什么描述空间变化 | 本文的一个配置 | 每个时段的系数 |
|---|---|---|---:|
| SH | 用球面上的纬度函数和经度正余弦项描述全球分布 | 最高次数与阶数均为 15 | 256 |
| nonSH | 按 M_GIM 区域出图函数改变纬度自变量，单独限制经度项 | $`K=6,\ M=4`$ | 43 |
| POLY | 以一个区域中心为原点，拟合纬差、经差及其乘积 | $`K=6,\ M=4`$ | 35 |

## 1　从上一节的一条 STEC 算起

### （一）穿刺点的位置和对应的 VTEC

沿用 2.3 的固定解。这里的 $`\check I_1`$ 已经恢复到物理电离层延迟，接收机和卫星的 DCB 均已处理。以 GPS L1 为例，频率用 Hz，延迟用 m，电子总含量用 TECU。

```math
a_1=\frac{40.3\times10^{16}}{f_1^2}
  \simeq 0.16237245\ {\rm m/TECU},\qquad
S=\frac{\check I_1}{a_1}
  \simeq\frac{5.523265}{0.16237245}
  \simeq34.016026\ {\rm TECU}.
```

以下用 $`S`$ 表示 STEC，$`V`$ 表示 VTEC。取地球半径 $`R=6371`$ km，单层高度 $`H=450`$ km。卫星在测站处的高度角为 $`E`$，天顶距为 $`z=90^\circ-E`$，视线与穿刺点当地径向的夹角为 $`z'`$。从地心到这条视线的垂直距离只有一个，分别由测站和穿刺点计算，就有

```math
R\sin z=(R+H)\sin z',
\qquad
F=\cos z'=\sqrt{1-\left(\frac{R\cos E}{R+H}\right)^2}.
```

这里的 $`F`$ 是从斜向转到垂向的因子。有些程序把倒数叫作 mapping function，记作 $`M_F=1/F`$。我把转换方向也写出来，免得同一个符号在两个程序里用反。

```math
V=FS,\qquad S=M_F V.
```

代入 $`E=30^\circ`$，得到 $`F=0.587958`$，于是 $`V=20.000`$ TECU。上一节 $`\check I_1`$ 的条件方差为 $`0.036`$ m²。如果暂时忽略壳高和 DCB 的不确定度，那么

```math
\sigma_V=F\frac{\sqrt{0.036}}{a_1}\simeq0.687\ {\rm TECU}.
```

这个 20 TECU 应该放在哪里？我沿着测站指向卫星的方向走到穿刺点（IPP）。在球形地球近似下，测站与 IPP 对应的地心夹角为 $`\psi=z-z'`$。设测站球面纬度和东经为 $`\varphi_r,\lambda_r`$，方位角 $`A`$ 从北向东量，则

```math
\begin{aligned}
\varphi_p&=\arcsin(\sin\varphi_r\cos\psi+
                  \cos\varphi_r\sin\psi\cos A),\\
\lambda_p&=\lambda_r+\mathrm{atan2}
\left(\sin A\sin\psi\cos\varphi_r,\,
\cos\psi-\sin\varphi_r\sin\varphi_p\right).
\end{aligned}
```

为了把位置也算出来，我给上一节的视线补一组示例几何。设站在 $`53.987754^\circ{\rm N},30^\circ{\rm E}`$，卫星在正北方。此时 $`\psi\simeq6.012246^\circ`$，IPP 恰好在 $`60^\circ{\rm N},30^\circ{\rm E}`$。如果把这条记录画在接收机位置上，纬度就错了约 6°。实际处理中我也可以直接求接收机至卫星射线和薄壳的交点，再按模型的坐标定义计算纬度。

### （二）同一条观测的两种写法

把某个时段内待估的地图系数排成列向量 $`\mathbf c`$。给定时间和 IPP 坐标，就能计算一行已知数 $`\mathbf h_i`$。先不指定用哪种模型，我希望它满足

```math
V_i=\mathbf h_i\mathbf c.
```

因此上一条观测既可以写成斜向方程，也可以写成垂向方程。

```math
\begin{aligned}
34.016026 &= \frac{1}{0.587958}\mathbf h_i\mathbf c+\epsilon_{S,i},\\
20.000000 &\simeq \mathbf h_i\mathbf c+\epsilon_{V,i}.
\end{aligned}
```

第二行是第一行两边同时乘 $`F_i`$。连误差也一起乘了，所以 $`\sigma_{V,i}^2=F_i^2\sigma_{S,i}^2`$。拿各自的标准差去除，两行完全一样。若保留了不同卫星或历元间的相关性，令 $`D_F=\mathrm{diag}(F_i)`$，则 $`Q_V=D_FQ_SD_F^{\mathsf T}`$。我在后面的算例里分别按这两种方式求解，作为第一项数值检查。

### （三）从 CCL 或含偏差的 PPP 状态接入

如果拿到的是 2.2 的平滑码差，或者 2.3 中仍带 DCB 的电离层状态，直接乘 $`F`$ 会把硬件偏差也画进电离层图。我沿用前两节的符号，取 $`P_4=P_1-P_2`$，$`D_r,D^s`$ 都按第一码减第二码定义，已换算成米。记 $`b=a_1-a_2`$，GPS L1/L2 下约为 $`-0.105046`$ m/TECU。

```math
\begin{aligned}
\widehat P_{4,i} &= b S_i+D_r-D^s+\epsilon_i,\\
                &= D_r-D^s+\frac{b}{F_i}\mathbf h_i\mathbf c+\epsilon_i .
\end{aligned}
```

这样写，接收机与卫星 DCB 两列恰好是 $`+1,-1`$。若我想把左端化成 TECU，就要把**整行**乘 $`F_i/b`$。

```math
\frac{F_i}{b}\widehat P_{4,i}
 =\frac{F_i}{b}D_r-\frac{F_i}{b}D^s+\mathbf h_i\mathbf c+\epsilon'_i.
```

以这条视线为例，若 $`D_r-D^s=1`$ ns，对应 $`0.299792458`$ m，垂向影响为 $`-1.678`$ TECU。忽略这项会把 20 算成 18.322。把这个差归给空间模型，后面怎样调阶数都解释不清楚。

| 我手上的量 | 写入左端 | 需要保留的偏差列 |
|---|---|---|
| 已恢复物理量的 STEC | $`F_i S_i`$ | 无，地图列为 $`\mathbf h_i`$ |
| 平滑 $`P_1-P_2`$ | $`\widehat P_{4,i}`$ | $`+1,-1`$，地图列为 $`b\mathbf h_i/F_i`$ |
| 含两端 DCB 的 PPP 状态 | $`(1-\gamma)\check{\bar I}_1`$，其中 $`\gamma=f_1^2/f_2^2`$ | 与上一行相同，噪声按 PPP 状态传播 |
| 仅剩接收机 DCB 的 PPP 状态 | $`(1-\gamma)\check I'_1`$ | 仅留接收机列，地图列不变 |

这里只拿到星间差分 STEC 时，还得对两颗星各算一行斜向方程，再相减。两个 IPP 的映射因子通常不同，单独给差分量乘一个 $`F`$ 无法恢复绝对 VTEC。

## 2　SH 的逐项展开

### （一）经度方向的变化

我先沿一条纬圈走一周。走到 $`180^\circ`$ 和 $`-180^\circ`$ 时，实际在同一个地方。用正弦、余弦描述经度变化，这两个端点自然相接。我把一个时段的 VTEC 暂时写成

```math
V(\varphi,s)=a_0(\varphi)+
 a_1(\varphi)\cos s+b_1(\varphi)\sin s+
 a_2(\varphi)\cos 2s+b_2(\varphi)\sin 2s+\cdots .
```

这里 $`a_m(\varphi),b_m(\varphi)`$ 只是这一步的纬度函数，与前面的频率换算常数分开使用。$`m=1`$ 绕一圈变化一个周期，$`m=2`$ 变化两个周期。余弦和正弦同时出现，是为了让峰值出现在任意经度。例如 $`3\cos s+4\sin s=5\cos(s-53.13^\circ)`$。

M_GIM 公开出图函数把东经 $`\lambda`$ 换成日固经度

```math
s=\lambda+(t_{\rm UT}-12)\frac{\pi}{12},
```

其中时间按小时计，经度用弧度。东经 30° 在 UT 12 时对应 $`s=30^\circ`$，到 UT 14 时就变成了 $`60^\circ`$。从 UT 12 时到 14 时，若想保持同一个 $`s`$，地理经度要向西移 30°。这样写，跟随太阳移动的那部分日变化可以用较平稳的系数表示。实际电离层还会随时间演化，所以仍要分时段估计系数。

### （二）纬度方向的变化

接下来我要确定一件事，同一个经度周期在赤道和高纬度各有多大幅度。以 $`m=1`$ 为例，走到极点时所有经线交于一点，经度项的幅度应该变成零。球谐函数用缔合勒让德函数来表达这种纬度变化。

记 $`\varphi`$ 为纬度，$`\theta=\pi/2-\varphi`$ 为余纬。标准 SH 取 $`x=\sin\varphi=\cos\theta`$。原笔记里的 $`\widetilde P_{nm}(\cos\beta)`$ 如果沿用在这里，$`\beta`$ 就得表示余纬。第 3 节的 `nonSH` 另有具体的代码约定。

我按 MATLAB 默认 `legendre(n,x)` 和 M_GIM 的归一化方式展开，保留 $`(-1)^m`$。

```math
\begin{aligned}
P_n(x)&=\frac{1}{2^n n!}\frac{d^n}{dx^n}(x^2-1)^n,\\
P_n^m(x)&=(-1)^m(1-x^2)^{m/2}\frac{d^mP_n(x)}{dx^m},\\
\bar P_{nm}(x)&=
\sqrt{(2-\delta_{m0})(2n+1)\frac{(n-m)!}{(n+m)!}}\ P_n^m(x).
\end{aligned}
```

其中 $`\delta_{m0}`$ 仅在 $`m=0`$ 时为 1。拿 $`n=1,m=1`$ 代进去，$`P_1(x)=x`$，求一次导数得到 1，再乘 $`-\sqrt{1-x^2}`$ 和归一化因子 $`\sqrt3`$，于是

```math
\bar P_{11}(\sin\varphi)=-\sqrt3\cos\varphi .
```

这就解释了为什么第一组经度项在两极消失。再推到二次，设 $`q=\sqrt{1-x^2}`$，得到下面六个函数。

| $`n`$ | $`m=0`$ | $`m=1`$ | $`m=2`$ |
|---:|---|---|---|
| 0 | $`1`$ | | |
| 1 | $`\sqrt3 x`$ | $`-\sqrt3 q`$ | |
| 2 | $`\frac{\sqrt5}{2}(3x^2-1)`$ | $`-\sqrt{15}\,xq`$ | $`\frac{\sqrt{15}}2q^2`$ |

若另一套程序去掉了 $`(-1)^m`$，所有奇数 $`m`$ 对应的列都会反号。自己从头估计时，相应系数也会反号。拿别人现成的系数出图时，这个差异就不能省略。

### （三）从零次到四次

把刚才两个方向的函数乘在一起。对固定 $`n`$，$`m`$ 从 0 到 $`n`$。为了逐项展开时少写一些重复的正余弦，我记

```math
T_{n0}=\bar P_{n0}(x)A_{n0},\qquad
T_{nm}=\bar P_{nm}(x)(A_{nm}\cos ms+B_{nm}\sin ms),\quad m>0.
```

那么原笔记里从 $`n=0`$ 到 $`n=4`$ 的每一组贡献可以依次写成

```math
\begin{aligned}
V_0&=T_{00},\\
V_1&=T_{10}+T_{11},\\
V_2&=T_{20}+T_{21}+T_{22},\\
V_3&=T_{30}+T_{31}+T_{32}+T_{33},\\
V_4&=T_{40}+T_{41}+T_{42}+T_{43}+T_{44}.
\end{aligned}
```

我把所有项累加起来，才得到截到四次的图 $`V^{(4)}=V_0+V_1+V_2+V_3+V_4`$。例如二次这一组单独展开为

```math
\begin{aligned}
V_2={}&\frac{\sqrt5}{2}(3x^2-1)A_{20}\\
&-\sqrt{15}\,xq(A_{21}\cos s+B_{21}\sin s)\\
&+\frac{\sqrt{15}}2q^2(A_{22}\cos2s+B_{22}\sin2s).
\end{aligned}
```

$`T_{20}`$ 只有一项，$`T_{21},T_{22}`$ 各有两项。所以二次这一组增加 5 列，和前两组合起来共有 9 列。$`B_{n0}`$ 永远乘 $`\sin0=0`$，把它也放进去只会多出一列零。

| 次数 $`n`$ | 本组新增系数，按矩阵列顺序 | 新增 | 累计 |
|---:|---|---:|---:|
| 0 | $`A_{00}`$ | 1 | 1 |
| 1 | $`A_{10},A_{11},B_{11}`$ | 3 | 4 |
| 2 | $`A_{20},A_{21},B_{21},A_{22},B_{22}`$ | 5 | 9 |
| 3 | $`A_{30},A_{31},B_{31},A_{32},B_{32},A_{33},B_{33}`$ | 7 | 16 |
| 4 | $`A_{40},A_{41},B_{41},A_{42},B_{42},A_{43},B_{43},A_{44},B_{44}`$ | 9 | 25 |

推广到最高次数 $`K`$，完整 SH 为

```math
V_{\rm SH}(\varphi,s)=
\sum_{n=0}^{K}\sum_{m=0}^{n}T_{nm}(\sin\varphi,s),
\qquad p=\sum_{n=0}^K(2n+1)=(K+1)^2.
```

**全球图经常用 SH。** 在已有的 GIM 产品比较中，CODE、ESA 和 WHU 都有使用 15 次球谐展开的方案，一组完整系数有 256 个。全球分布的 IPP 能采样不同纬度和经度，球谐函数又在完整球面上正交，因而适合表示全球平滑的长波变化。实际站网有海洋空白，离散加权后的列仍会相关。JPL 也有球面三角网方案，IGS 组合 GIM 则综合多个分析中心的结果。看到 IONEX 格网本身，无法反推它采用了哪种基函数。[产品对照见文末第 4 项](https://www.mdpi.com/2072-4292/15/20/5053)。

### （四）手算四个 IPP 和一个空白格点

先只保留 $`n=0,1`$。令 $`u_c=\sqrt3 A_{11}`$、$`u_s=\sqrt3 B_{11}`$，方便手算。

```math
V=A_{00}+\sqrt3\sin\varphi\,A_{10}
-\cos\varphi\cos s\,u_c-\cos\varphi\sin s\,u_s.
```

我单独造四个无噪声的 VTEC 值，时间均取 UT 12 时。这里用的是另一组数据，与开头的 20 TECU 分开。

| IPP | 纬度 | 东经 | VTEC / TECU | 代入后的方程 |
|---|---:|---:|---:|---|
| P1 | 0° | 0° | 22 | $`A_{00}-u_c=22`$ |
| P2 | 0° | 90° | 21 | $`A_{00}-u_s=21`$ |
| P3 | 0° | 180° | 18 | $`A_{00}+u_c=18`$ |
| P4 | 60° | 0° | 24 | $`A_{00}+1.5 A_{10}-0.5u_c=24`$ |

P1、P3 相加得到 $`A_{00}=20`$，再相减得到 $`u_c=-2`$。代入 P2 得 $`u_s=-1`$。最后一行变成 $`20+1.5 A_{10}+1=24`$，所以 $`A_{10}=2`$。

现在求 $`60^\circ{\rm N},30^\circ{\rm E}`$，这里没有观测。用刚得到的四个系数，有

```math
\widehat V=20+1.5\times2
 -0.5\cos30^\circ\times(-2)
 -0.5\sin30^\circ\times(-1)
 =24.1160\ {\rm TECU}.
```

这样就填上了第一个空白格点。换到下一个格点，我只重新计算三角函数。四条独立观测刚好解出四个未知数，没有多余观测可用于估计残差方差，这个例子只说明计算过程。

<a name="vtec-nonsh"></a>

## 3　M_GIM 的 nonSH 区域模型

### （一）同一个 IPP 的两种纬度输入

我在 2.2 里曾把 nonSH 概括为“使用非整数次数”。重新对照公开版 [Get_VTEC.m](https://github.com/zcytju/M_GIM/blob/main/Get_VTEC.m) 后，这句话需要修正。**就这个出图函数而言，两条分支都循环整数次数，调用 MATLAB 的 `legendre`。** 代码中能直接复核的区别有两处。

| 对照项 | `Get_SH` | `Get_nonSH` |
|---|---|---|
| 出图传入的 $`b`$ | 格点纬度转弧度 | 同左 |
| 勒让德函数的输入 | $`x=\sin b`$ | $`x=\cos b`$ |
| 外层循环 | $`n=0,\ldots,K`$ | $`k=0,\ldots,K`$ |
| 内层循环 | $`m=0,\ldots,n`$ | $`m=0,\ldots,\min(k,M)`$ |
| 经度 | 日固经度 $`s`$ | 同左 |

因此我在本节用下面这条式子对应它的区域出图分支，沿用上一节的 $`T`$ 和归一化方式。

```math
V_{\rm nonSH}(\varphi,s)=
\sum_{k=0}^{K}\sum_{m=0}^{\min(k,M)}
 T_{km}(\cos\varphi,s).
```

这里传进去的是真实的格点纬度。若传入余纬，$`\cos\theta=\sin\varphi`$，第一处差别就消失了。我把纬度为 60°、经度为 30°、UT 12 时的点代入两条分支。先把次数和阶数都放到 2，暂时不截掉任何列。

| 系数列 | SH 的行元素 | nonSH 的行元素 |
|---|---:|---:|
| $`A_{00}`$ | 1.000000 | 1.000000 |
| $`A_{10}`$ | 1.500000 | 0.866025 |
| $`A_{11}`$ | −0.750000 | −1.299038 |
| $`B_{11}`$ | −0.433013 | −0.750000 |
| $`A_{20}`$ | 1.397542 | −0.279508 |
| $`A_{21}`$ | −1.452369 | −1.452369 |
| $`B_{21}`$ | −0.838525 | −0.838525 |
| $`A_{22}`$ | 0.242061 | 0.726184 |
| $`B_{22}`$ | 0.419263 | 1.257788 |

我先核对第二个系数 $`A_{10}`$。SH 用 $`\sqrt3\sin60^\circ=1.5`$，nonSH 用 $`\sqrt3\cos60^\circ=0.866025`$。而 $`A_{21}`$ 和 $`B_{21}`$ 都含 $`x\sqrt{1-x^2}`$，在这个例子里交换正弦和余弦，乘积恰好不变。

再把纬度改成南纬 60°。SH 的 $`A_{10}`$ 列从 1.5 变成 −1.5，而这里的 nonSH 因为 $`\cos(-\varphi)=\cos\varphi`$，整行都不变。于是同一时刻、同一经度、南北对称的两点必然算出相同的值。**如果把这套区域写法直接扩到南北半球，新增观测也无法打破这个对称性。** 这也是我会先查看纬度输入，再决定模型适用范围的原因。

这里核对的是公开版的格网计算。我的算例在拟合和出图时都使用上表的定义。复现其他版本或读取已有 `IONC` 时，还需对照解算端实际传入的坐标。仅凭 `nonSH` 这个名字，不能认定它求过非整数特征根，也不能把它与球冠谐分析的系数直接互换。

### （二）从 49 个参数减到 43 个

第二个区别是截断。$`K`$ 限制最高次数，$`M`$ 限制经度谐波的最高阶数。以 `Main_nonSH.m` 中 $`K=6,M=4`$ 为例，我逐组数了一遍。

| $`k`$ | 保留的 $`m`$ | 完整 SH 列数 | 区域分支列数 | 删掉的系数 |
|---:|---|---:|---:|---|
| 0 | 0 | 1 | 1 | 无 |
| 1 | 0 到 1 | 3 | 3 | 无 |
| 2 | 0 到 2 | 5 | 5 | 无 |
| 3 | 0 到 3 | 7 | 7 | 无 |
| 4 | 0 到 4 | 9 | 9 | 无 |
| 5 | 0 到 4 | 11 | 9 | $`A_{55},B_{55}`$ |
| 6 | 0 到 4 | 13 | 9 | $`A_{65},B_{65},A_{66},B_{66}`$ |
| 合计 | | 49 | 43 | 共 6 列 |

一般地，前 $`M+1`$ 组共 $`(M+1)^2`$ 列，剩下 $`K-M`$ 组每组 $`2M+1`$ 列。所以当 $`0\le M\le K`$ 时，

```math
\begin{aligned}
p&=\sum_{k=0}^K [1+2\min(k,M)]\\
 &=(M+1)^2+(K-M)(2M+1)\\
 &=(K+1)^2-(K-M)(K-M+1).
\end{aligned}
```

这就是 2.2 中 43 的来源。把 $`M`$ 设回 6 只恢复了被删掉的 6 列。如果纬度输入仍是 $`\cos\varphi`$，这时虽然同为 49 列，矩阵里的数依然不同。

## 4　POLY 的区域展开

### （一）从中心值到经纬度梯度

在一个较小区域，我还可以直接描述“离中心越远，VTEC 变了多少”。选 $`(\varphi_0,s_0)`$ 为展开中心，记 $`\Delta\varphi=\varphi-\varphi_0`$、$`\Delta s=s-s_0`$。只保留常数项时，整张图只有一个值。再加入两个一阶项，就能表示南北和东西两个方向的坡度。

```math
V\simeq c_{00}+c_{10}\Delta\varphi+c_{01}\Delta s .
```

如果东西方向上的坡度也随纬度改变，我再加一项 $`c_{11}\Delta\varphi\Delta s`$。此时

```math
\frac{\partial V}{\partial s}=c_{01}+c_{11}\Delta\varphi.
```

这一项允许北边和南边有不同的东西向梯度。继续加上平方项，就能表示弯曲的剖面。[Get_VTEC_POLY.m](https://github.com/zcytju/M_GIM/blob/main/Get_VTEC_POLY.m) 对两个方向分别设上限，先循环纬差的幂 $`i`$，再循环经差的幂 $`j`$。

```math
V_{\rm POLY}(\varphi,s)=
\sum_{i=0}^{K}\sum_{j=0}^{M} c_{ij}(\Delta\varphi)^i(\Delta s)^j.
```

因此 $`K=M=2`$ 时的列顺序为

```math
\mathbf h=[
1,\ \Delta s,\ \Delta s^2,\
\Delta\varphi,\ \Delta\varphi\Delta s,\ \Delta\varphi\Delta s^2,\
\Delta\varphi^2,\ \Delta\varphi^2\Delta s,\ \Delta\varphi^2\Delta s^2].
```

如果采用总次数 $`i+j\le2`$ 的多项式，只有 6 项。M_GIM 这段循环把 $`i=2,j=2`$ 也放进去了，共 9 项。按同一规则，$`K=6,M=4`$ 时就是 $`7\times5=35`$ 项。

### （二）同一行在区域中心和边缘的取值

公开示例 `Main_POLY.m` 取中心为 60°、30°，代码用弧度差。为了让手算简单，我在算例里把两个方向的差值分别除以 20° 和 30°，记为

```math
u=\frac{\varphi-60^\circ}{20^\circ},\qquad
v=\frac{s-30^\circ}{30^\circ}.
```

如果用弧度计算，分子分母都转成弧度。以 $`\alpha=20\pi/180,\ \eta=30\pi/180`$ 记两个尺度，则 $`d_{ij}=c_{ij}\alpha^i\eta^j`$，有 $`c_{ij}\Delta\varphi^i\Delta s^j=d_{ij}u^iv^j`$。这样缩放保留了同一个拟合空间，系数数值随之改变。使用原程序输出的系数时要用原有尺度。

- 在 $`60^\circ{\rm N},30^\circ{\rm E}`$、UT 12 时，$`u=v=0`$。这一行是 $`[1,0,0,0,0,0,0,0,0]`$，中心 VTEC 就是 $`d_{00}`$。
- 在 $`50^\circ{\rm N},45^\circ{\rm E}`$、UT 12 时，$`u=-0.5,v=0.5`$。同一行变为

```math
\mathbf h=[1,\ 0.5,\ 0.25,\ -0.5,\ -0.25,\ -0.125,\ 0.25,\ 0.125,\ 0.0625].
```

如果区域跨越经度接缝，我会先把经度放到围绕中心连续的一段。比如中心在 179°，穿刺点在 −179°，相邻两点的经差应取 2°。SH 的正余弦天然周期延拓，POLY 若直接使用 −358°，高次幂会迅速放大。复现旧产品时，经度展开、日固经度和中心的定义都要与拟合时相同。

## 5　多站观测与分时段求解

### （一）原笔记中 24 905 行和 1 065 列的含义

回到 $`K=6,M=4`$ 的 nonSH 例子。一天按小时分成 24 个独立系数块，接收机和卫星 DCB 按天估计，未知数按下面的顺序排列。

```math
\mathbf x=[
\mathbf D_r^{\mathsf T},\ \mathbf D_s^{\mathsf T},\
\mathbf c_1^{\mathsf T},\ldots,\mathbf c_{24}^{\mathsf T}]^{\mathsf T}.
```

每个时段 43 个系数，全天 $`24\times43=1032`$ 个。若原笔记中的 1065 列只包括上述三类参数，那么 $`1065-1032=33`$ 就是两端 DCB 的总列数。仅凭矩阵大小不能确定其中各有多少站、多少星。多系统、多信号对时，我按实际偏差参数数目来数。

举个能对上列号的例子。假设一套信号共 3 个接收机偏差、30 个卫星偏差，某条观测来自接收机 2、卫星列表的第 7 颗，时刻为 12:15 UT。按从 1 开始的 MATLAB 索引，

| 内容 | 列号 | 使用米制 $`P_4`$ 观测时填入的值 |
|---|---:|---|
| 接收机 2 | 2 | $`+1`$ |
| 卫星列表第 7 颗 | 10 | $`-1`$ |
| 第 13 块，12 时至 13 时 | 550 至 592 | $`b\mathbf h_i/F_i`$ 的 43 个数 |
| 其余 | 其余 1020 列 | 0 |

第 13 块第一列为 $`33+12\times43+1=550`$。如果系数单独存放在 `IONC` 里，去掉前 33 列，切片正好是 `IONC(517:559)`。若从已改正的 STEC 直接建图，DCB 列全部省去。原矩阵中的 24 905 只是该矩阵实际堆入的行数，不能据此认定是全天所有站的独立观测数。

### （二）按站累加 N、U 和 L

我把第 $`r`$ 站的观测方程写成 $`\mathbf y_r=A_r\mathbf x+\boldsymbol\epsilon_r`$。每个站的列号按同一套全网索引排列。若站间误差可视作独立，目标函数能按站相加。

```math
\begin{aligned}
J(\mathbf x)
 &=\sum_r(\mathbf y_r-A_r\mathbf x)^{\mathsf T}P_r(\mathbf y_r-A_r\mathbf x)\\
 &=L-2\mathbf x^{\mathsf T}U+\mathbf x^{\mathsf T}N\mathbf x,\\
N&=\sum_r A_r^{\mathsf T}P_r A_r,\quad
U=\sum_r A_r^{\mathsf T}P_r\mathbf y_r,\quad
L=\sum_r\mathbf y_r^{\mathsf T}P_r\mathbf y_r .
\end{aligned}
```

这就是原笔记中接收机循环内三个累加式的来源。$`N`$ 是 $`1065\times1065`$，$`U`$ 是 $`1065\times1`$，$`L`$ 是标量。一个站处理完就可以释放该站的 $`A_r`$。如果 $`P_r=I`$，程序直接写 `A'*A` 即可。当相对权均取 1 时，乘标量 1 与乘单位阵等效。各行权不同或存在相关性时，我再显式加权或预白化。

### （三）卫星 DCB 的基准

所有接收机和卫星 DCB 同时加一个常数，$`D_r-D^s`$ 不变。因此在一个连通的站星网内，每套独立偏差基准至少缺一个条件。我用 $`C\mathbf x=\mathbf w`$ 记卫星 DCB 的和约束。上面的单系统示例中，$`C`$ 只在第 4 至第 33 列填 1，其余位置为 0。

若对参与解算的卫星直接定义零和基准，就令 $`w=0`$。若要保持外部全星座零和基准，且缺失卫星有同一基准的已知偏差，则 $`w=-\sum_{\rm missing}D^s`$。多个独立信号组或不连通子网还要检查各自的秩亏。

我把严格基准与带权约束分开写。要求严格满足时，用拉格朗日乘子解

```math
\begin{bmatrix}N&C^{\mathsf T}\\ C&0\end{bmatrix}
\begin{bmatrix}\hat{\mathbf x}\\\boldsymbol\mu\end{bmatrix}
=\begin{bmatrix}U\\\mathbf w\end{bmatrix}.
```

若把约束当作带有不确定度的独立观测，权阵为 $`P_c`$，则将下列三项在所有站累加完后加**一次**。

```math
N_c=N+C^{\mathsf T}P_cC,\qquad
U_c=U+C^{\mathsf T}P_c\mathbf w,\qquad
L_c=L+\mathbf w^{\mathsf T}P_c\mathbf w .
```

令 $`\partial J/\partial\mathbf x=0`$，得到 $`N_c\hat{\mathbf x}=U_c`$。原笔记里容易抄错的一处是右端。$`C^{\mathsf T}P_c\mathbf w`$ 是参数个数那么长的列向量，加进 $`U`$。$`\mathbf w^{\mathsf T}P_c\mathbf w`$ 只有一个数，加进 $`L`$。若没有待估 DCB，这项和约束自然也省去。

区域数据上有些列很相似，形成法矩阵会把白化设计矩阵的二范数条件数平方。小算例我直接用 QR 或 SVD 解最小二乘。大网分块累加时，我另外检查列尺度、有效秩以及每个时段的 IPP 覆盖。

## 6　同一组 STEC 的三张图

### （一）先留出一圈没有观测的区域

如果直接拿三套模型去比 CODE，最后的差异还会混入 CODE 自身的误差、时间分辨率和 DCB 基准。我先造一张知道真值的区域图，范围沿用 [Plot_nonSH.m](https://github.com/zcytju/M_GIM/blob/main/Plot_nonSH.m) 的北纬 40° 到 80°、东经 0° 到 60°。时间取 UT 12 时，$`u,v`$ 沿用第 4 节的定义。

```math
V_{\rm true}=20-3u+2v+1.5uv+
 3.6\exp\!\left[-\frac{(u-0.28)^2+(v+0.22)^2}{0.18}\right].
```

前三项形成大范围坡度，$`1.5uv`$ 让坡度随位置改变，最后一项在北纬 65.6°、东经 23.4° 附近叠加一个局部增强。我特意加上这一项，免得低阶 POLY 直接复原整张真值图。

1. 在北纬 44° 至 76°、东经 6° 至 54° 各取 8 个等间隔值，得到 64 个 IPP。最外面一圈没有观测。
2. 为每个点生成 20° 至 80° 的高度角，算出 $`F_i`$，再按 $`S_i=V_{{\rm true},i}/F_i+\epsilon_i`$ 生成 STEC。误差独立，服从标准差为 0.35 TECU 的零均值高斯分布。NumPy 随机种子为 24。这里直接模拟 IPP 和视线，未模拟真实卫星轨迹。
3. 对同一组 $`S_i`$ 分别构造三套 $`\mathbf h_i`$。按 $`A_i=\mathbf h_i/(0.35F_i)`$、$`y_i=S_i/0.35`$ 白化，解 $`\min\|A\mathbf c-\mathbf y\|^2`$。各模型不加平滑约束。
4. 经、纬度每隔 1° 计算一个格点，共 $`41\times61=2501`$ 点。其中 1617 点在 IPP 覆盖矩形内，884 点在其外。按格点等权计算 RMSE，未按地表面积加权。

第一条输入记录位于北纬 44°、东经 6°，高度角 39.8161°，$`F=0.696631`$，$`S=30.785491`$ TECU，换算出的垂向观测为 21.446133 TECU。三次解算共用这条记录，包括其权值。

### （二）用解出的系数算中心点

为了看清楚每一列的作用，这里先用二次模型。SH 保留 9 项，nonSH 先取 $`K=2,M=1`$ 保留 7 项，POLY 用 $`K=M=2`$ 保留 9 项。下表给出本次解算的系数。前两列按第 3 节的球谐列顺序，最后一列按第 4 节的多项式顺序。

| 列号 | 球谐系数 | SH | nonSH | POLY 系数 | POLY |
|---:|---|---:|---:|---|---:|
| 1 | $`A_{00}`$ | 287.6775 | −39.0426 | $`d_{00}`$ | 21.5077 |
| 2 | $`A_{10}`$ | −259.3988 | 55.1580 | $`d_{01}`$ | 1.2965 |
| 3 | $`A_{11}`$ | 68.6354 | −18.6158 | $`d_{02}`$ | −2.4992 |
| 4 | $`B_{11}`$ | −47.6517 | −14.7912 | $`d_{10}`$ | −1.8288 |
| 5 | $`A_{20}`$ | 76.2575 | −10.2152 | $`d_{11}`$ | 0.9810 |
| 6 | $`A_{21}`$ | −37.1690 | 12.5953 | $`d_{12}`$ | −1.4834 |
| 7 | $`B_{21}`$ | 6.7043 | 8.7741 | $`d_{20}`$ | −2.0547 |
| 8 | $`A_{22}`$ | 19.4776 | 未估 | $`d_{21}`$ | 0.9152 |
| 9 | $`B_{22}`$ | −14.3410 | 未估 | $`d_{22}`$ | 3.8062 |

看到 $`A_{00}=287.68`$，我会先检查是不是把 TECU 的量纲弄错了。把第 3 节中心点那一行和上表逐项相乘，再按零次、一次、二次分组，就能看到这几个大数是怎样相互抵消的。

```math
\begin{aligned}
\widehat V_{\rm SH}&=287.677504-419.940884+153.636614
 \simeq21.3732,\\
\widehat V_{\rm nonSH}&=-39.042558+83.044312-22.795095
 \simeq21.2067,\\
\widehat V_{\rm POLY}&=d_{00}\simeq21.5077.
\end{aligned}
```

SH 只用了北半球的一小片数据，许多函数在这一片看起来很接近。此时常数项不能解释为当地的平均 VTEC。三套白化矩阵的二范数条件数约为 15 965、610、21。数值取决于列尺度和截断方式。这里 POLY 已经做了坐标缩放，仅靠条件数排不出模型的精度名次。

换到北纬 50°、东经 45°，把第 4 节的 POLY 行代进去。为了看清三组纬差项的贡献，我按 $`u`$ 的次数分组。

```math
\begin{aligned}
\widehat V&=(d_{00}+0.5d_{01}+0.25d_{02})\\
 &\quad-0.5(d_{10}+0.5d_{11}+0.25d_{12})\\
 &\quad+0.25(d_{20}+0.5d_{21}+0.25d_{22})\\
 &\simeq21.5312+0.8545-0.1614
 =22.2243\ {\rm TECU}.
\end{aligned}
```

### （三）区域内部、局部峰值与边界

我先按每个位置分别看预测值，随后把观测覆盖区内外分开统计。下面五个点取自同一份格网输出。

| 格点（北纬，东经） | 真值 | SH | nonSH | POLY |
|---|---:|---:|---:|---:|
| 60°，30°，区域中心 | 21.780 | 21.373 | 21.207 | 21.508 |
| 66°，24°，局部增强附近 | 22.194 | 20.616 | 20.302 | 20.335 |
| 50°，45°，覆盖区内 | 22.132 | 21.425 | 22.158 | 22.224 |
| 80°，60°，东北角 | 20.500 | 17.276 | 16.458 | 20.641 |
| 40°，0°，西南角 | 22.500 | 21.251 | 22.163 | 22.842 |

上表单位均为 TECU。中心点三套结果最多相差约 0.30 TECU，到了东北角，最大差异扩大到 4.18 TECU。还有一种情况更容易漏看。局部增强附近，三套结果彼此相差只有约 0.31 TECU，却都比真值低了 1.58 至 1.89 TECU。三个低阶模型都把这处峰值削平了。

| 模型 | IPP 拟合 RMSE | 区内格点 RMSE | 区外格点 RMSE |
|---|---:|---:|---:|
| SH，9 项 | 0.558 | **0.502** | 0.948 |
| nonSH，7 项 | 0.658 | 0.555 | 0.797 |
| POLY，9 项 | 0.636 | 0.541 | **0.745** |

第一列用带噪声的垂向观测作参照，后两列用已知的格网真值作参照，均以 TECU 表示。在这三套配置下，SH 的区内 RMSE 最小，POLY 在这圈外推区的 RMSE 最小。这个顺序只适用于这组模拟数据、覆盖范围和模型设置。

### （四）将纬度输入和截断分开比较

上一组 SH 与 nonSH 一次改动了两个条件，无法分辨结果从哪里来。我又固定 $`K=2`$，各补算了一组。表中每个数都是 1617 个区内格点的 RMSE，单位为 TECU。

| 勒让德自变量 | $`M=1`$，7 列 | $`M=2`$，9 列 |
|---|---:|---:|
| $`\sin\varphi`$ | 0.563 | 0.502 |
| $`\cos\varphi`$ | 0.555 | 0.391 |

沿第一行比较，只恢复 $`A_{22},B_{22}`$，RMSE 从 0.563 降到 0.502。沿右列比较，列数、经度阶数和权值都相同，只替换纬度输入并重新估计系数，RMSE 从 0.502 变成 0.391。此时区域分支的结果反而更好。若拿第一张表就判断某一种模型一定更准，会把参数设置的影响也算到模型头上。

## 7　从 IONC 输出 VTEC、RMS 和 DIFFTEC

### （一）格点值和时间标签

设每块 $`p`$ 个系数，第 $`j`$ 块在 `IONC` 中对应 $`p(j-1)+1`$ 到 $`pj`$。我在每个目标时刻重新算日固经度，取出该块系数，按纬度从北到南、经度从西到东遍历格点。

```math
\widehat V_g(t)=\mathbf h(\varphi_g,s_g(t))\hat{\mathbf c}_j.
```

`Get_VTEC.m` 使用 `figt=2880/fig` 和 `UT=ep*30/3600`，按一天 2880 个 30 秒历元换算。`fig=24` 对应 0、1、…、23 时，`fig=12` 对应 0、2、…、22 时，取各块起点。若实际采样率改为 1 Hz，我会直接从观测时间戳算 UT，保留地图的时标定义。

公开的区域绘图示例取纬度间隔 2.5°、经度间隔 5°。含两端点，一张图有 $`17\times13=221`$ 个格点，24 张图共 5304 行。每行依次保存时间、纬度、经度、VTEC 和 RMS。将同一套系数改成 1° 输出，格点数会增加，IPP 和模型能够分辨的细节没有随之增加。

### （二）从残差到格点形式精度

我把后验残差写成 $`\mathbf e=\mathbf y-A\hat{\mathbf x}`$。无约束或已经消去严格基准的自由参数系统中，由 $`N\hat{\mathbf x}=U`$ 可得

```math
\begin{aligned}
\Omega&=\mathbf e^{\mathsf T}P\mathbf e\\
 &=L-2\hat{\mathbf x}^{\mathsf T}U+
      \hat{\mathbf x}^{\mathsf T}N\hat{\mathbf x}\\
 &=L-\hat{\mathbf x}^{\mathsf T}U,\qquad
 m_0=\sqrt{\Omega/f}.
\end{aligned}
```

这就是原笔记中的 `V=L-R'*U`，其中 `R` 是解向量，`V` 是标量残差平方和。若采用独立软约束，按增广系统使用 $`L_c,U_c`$。若用非零右端的严格约束并保留全部原参数，可以直接计算原观测残差平方和，避免误套最后一行。

以相对权和满秩自由参数系统为例，$`f`$ 等于独立标量观测数减有效未知数。若 24 905 行都是有效的独立标量观测，1065 个参数仅有一条独立硬基准消除秩亏，$`f=24905-(1065-1)=23841`$。若权阵已经是可信的观测协方差的逆，传播时可直接用已知噪声尺度，避免再乘一遍方差因子。

从全网解的协方差中取出第 $`j`$ 块系数的协方差 $`\Sigma_{cc,j}`$，格点的形式标准差为

```math
\sigma_g=\sqrt{\mathbf h_g\Sigma_{cc,j}\mathbf h_g^{\mathsf T}}.
```

我在这里特别区分法矩阵和协方差。假设已经处理好基准，其他参数记为 $`d`$，法矩阵按 $`d,c`$ 分块。若 $`N_{dd}`$ 可逆，相对权下有

```math
\Sigma_{cc}=m_0^2
\left(N_{cc}-N_{cd}N_{dd}^{-1}N_{dc}\right)^{-1}.
```

所以先把全网系统求逆再切块，与单独取 $`N_{cc}`$ 求逆通常不同。公开出图函数对输入 `N` 的时段子块取 `inv` 或 `pinv`，同时在 RMS 表达式末尾乘了 10。要解释这个字段，我得回查传入 `NN` 时保留了什么信息，以及写文件时的单位缩放。仅看变量名或这个倍数无法断定第五列已经是 TECU 标准差。上面的理论传播和本章算例都直接用 TECU，不另乘 10。

在算例中心点，按给定观测噪声传播，SH 的形式标准差约为 0.083 TECU，而它与真值相差约 0.407 TECU。未建模的局部峰值会影响预测，单靠系数协方差无法反映这部分偏差。

### （三）与外部 GIM 和留出站比较

我在输出 `DIFFTEC` 前先把时间、纬度、经度、单位和缺测标志对齐。如果分辨率不同，就把参考产品插值到同一时刻、同一坐标。相同的行数不能保证两个文件逐行对应。

```math
\Delta V_g=\widehat V_g-V_{{\rm ref},g},\qquad
{\rm Bias}=\frac1n\sum_g\Delta V_g,\qquad
{\rm RMSE}=\sqrt{\frac1n\sum_g(\Delta V_g)^2}.
```

公开 `Plot_nonSH.m` 会把负 VTEC 改为 0.05 再计算差值。我会先保留原值，分别记录负值数量和位置，尤其留意站网边缘。为了和旧图对照，可以另存一份经过相同处理的结果。

如果最后的目的还是 2.1 的 PPP-IC，我更关心地图在未参与建模的测站上能否还原斜向延迟。每次留出一整站，重新估计其余站的地图系数，再按留出站每条视线自己的 IPP、高度角和时间计算

```math
\widehat S_i=\frac{\widehat V(\varphi_{p,i},s_i)}{F_i},\qquad
\widehat I_{1,i}=a_1\widehat S_i .
```

留出站的参考 STEC 也要与地图采用一致的 DCB 基准。若接收机 DCB 未知，可以用独立时段标定，或明确只评价消去常偏后的变化量。把同一站同一弧段随机分到拟合组与验证组，容易高估空间预测能力。

回到开头那条 30° 高度角的 GPS 视线。若格点 VTEC 误差为 1 TECU，仅映射到这条视线，就对应 $`1/0.587958=1.701`$ TECU 的 STEC 误差，折合 L1 延迟约 0.276 m。这样，地图上相差的 1 TECU 就和 PPP-IC 中一条约束能给多大的权联系起来了。

## 8　复算记录与出处

下面保留我复算第 6 节用的最小 Python 例子，依赖 NumPy 和 SciPy。每行输出模型、两个截断参数、中心格点 VTEC、区内 RMSE 和区外 RMSE。将 `pred` 的每一行按北到南、每一列按西到东排开，就得到相应模型的二维图。

```python
import numpy as np
from scipy.special import lpmv
from math import factorial

def basis(lat, lon, method, K, M, ut=12.0):
    phi, s = np.broadcast_arrays(np.radians(lat), np.radians(np.asarray(lon)+15*(ut-12)))
    if method == 'POLY':
        u, v = (phi-np.radians(60))/np.radians(20), (s-np.radians(30))/np.radians(30)
        return np.stack([u**i*v**j for i in range(K+1) for j in range(M+1)],axis=-1)
    assert method in ('SH','nonSH') and 0<=M<=K
    x = np.sin(phi) if method=='SH' else np.cos(phi)
    cols = []
    for n in range(K+1):
        for m in range(min(n,M)+1):
            norm = np.sqrt((2-(m==0))*(2*n+1)*factorial(n-m)/factorial(n+m))
            p = norm*lpmv(m,n,x)
            cols.append(p*np.cos(m*s))
            if m: cols.append(p*np.sin(m*s))
    return np.stack(cols,axis=-1)

def field(lat,lon):
    u, v = (np.asarray(lat)-60)/20, (np.asarray(lon)-30)/30
    return 20-3*u+2*v+1.5*u*v + 3.6*np.exp(-((u-.28)**2+(v+.22)**2)/.18)

def mapping(e):
    return np.sqrt(1-(6371./6821*np.cos(np.radians(e)))**2)

b,l=np.meshgrid(np.linspace(44,76,8),np.linspace(6,54,8),indexing='ij')
b,l=b.ravel(),l.ravel()
rng=np.random.default_rng(24)
e=rng.uniform(20,80,len(l))
f=mapping(e)
sigma=.35
stec=field(b,l)/f+rng.normal(0,sigma,len(f))

lat,lon=np.meshgrid(np.arange(80,39,-1),np.arange(61),indexing="ij")
truth=field(lat,lon)
inside=(lat>=44)&(lat<=76)&(lon>=6)&(lon<=54)
cases=[("SH",2,2),("nonSH",2,1),("POLY",2,2),("SH",2,1),("nonSH",2,2)]
for method,K,M in cases:
    H=basis(b,l,method,K,M)
    c=np.linalg.lstsq(H/(sigma*f[:,None]),stec/sigma,rcond=None)[0]
    pred=basis(lat,lon,method,K,M)@c
    err=pred-truth
    rms=lambda d: np.sqrt(np.mean(d**2))
    print(method,K,M,pred[20,30],rms(err[inside]),rms(err[~inside]))
```

| 文件或文献 | 本节据此核对的内容 |
|---|---|
| [Zhou、Yang、Li、Balz，2023，GPS Solutions](https://doi.org/10.1007/s10291-022-01370-9) 与 [M_GIM 公开仓库](https://github.com/zcytju/M_GIM) | 软件背景、双频 CCL 和多系统建图流程 |
| [Main_SH.m](https://github.com/zcytju/M_GIM/blob/main/Main_SH.m) · [Main_nonSH.m](https://github.com/zcytju/M_GIM/blob/main/Main_nonSH.m) · [Main_POLY.m](https://github.com/zcytju/M_GIM/blob/main/Main_POLY.m) | 三个入口的示例参数与中心坐标 |
| [Get_VTEC.m](https://github.com/zcytju/M_GIM/blob/main/Get_VTEC.m) · [Get_VTEC_POLY.m](https://github.com/zcytju/M_GIM/blob/main/Get_VTEC_POLY.m) · [Plot_nonSH.m](https://github.com/zcytju/M_GIM/blob/main/Plot_nonSH.m) | 纬度函数、列顺序、时间分组、区域格网与差值输出 |
| [16 年 GIM 产品比较，第 2.1 节](https://www.mdpi.com/2072-4292/15/20/5053) | CODE、ESA、JPL、WHU 等中心采用的建模方法及其差异 |
| [MATLAB 的 legendre 定义](https://www.mathworks.com/help/matlab/ref/legendre.html) | 默认缔合勒让德函数的符号和归一化 |

这份记录对应我核对时的公开 MATLAB 出图函数。数值试验独立实现了上述空间基函数，未运行 M_GIM 全套 RINEX 处理。实际工程以所用版本的解算端、出图端和数据单位为准。

[上一节 · 2.3 PPP-AR 与 STEC 提取](PPP-AR-and-STEC-Estimation) · [返回 2.1 · PPP-IC 电离层约束定位](Ionosphere-Constraints-and-Estimation)
