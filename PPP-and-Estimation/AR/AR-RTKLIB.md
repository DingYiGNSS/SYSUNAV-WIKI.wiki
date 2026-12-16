# RTKLIB 源码与复现实验

[AR 学习路线](AR)

把数学步骤映射到 RTKLIB 的 lambda.c，用 Python 枚举复现主算例。

<a name="chapter-11"></a>

## 11　RTKLIB 源码学习与参考资料

### 11.1 建议学习顺序

先实现二维暴力 ILS（完整枚举），再实现固定 $`C`$ 下的条件搜索与节点计数，验证两者返回候选相同；再实现 LDL 分解、Gauss 变换和置换，复现主算例 $`Z=PGP`$；最后加入动态 m-best 搜索和 Ratio Test。这比直接从完整 C 源码开始更容易理解。

### 11.2 RTKLIB 中的主要函数

阅读 [RTKLIB lambda.c](https://github.com/tomojitakasu/RTKLIB/blob/master/src/lambda.c)。该文件的说明明确区分：Reduction 使用 LAMBDA 思想，Search 使用 MLAMBDA 思想。以下为源码功能的教学性归纳，而非逐字复制源码。

| 函数 | 数学对应 | 重点关注 |
| --- | --- | --- |
| `LD()` | $`Q=L^{\mathsf T}DL`$ | 正定检查；由后向前的分解 |
| `gauss()` | $`\mu=\mathrm{round}(L_{ij}),\quad Z\leftarrow ZG`$ | 对 $`L`$ 与 $`Z`$ 做相同列变换 |
| `perm()` | 相邻参数置换 | $`\delta`$、$`\eta`$、$`\lambda`$；同步更新 $`L`$、$`D`$、$`Z`$ |
| `reduction()` | 反复 IGT 和置换 | 置换后重新检查；数值容差 |
| `search()` | 条件搜索 | 条件均值、距离累加、回溯、动态 $`C`$ |
| `lambda()` | 总入口 | 输入 $`\hat a`$、$`Q`$、$`n`$、$`m`$；输出原空间 $`F`$、$`s`$ |

接口（示意）：`lambda(n, m, a, Q, F, s)`。例如 `lambda(10,2,a,Q,F,s)` 表示 10 个模糊度，返回 2 个完整整数向量。$`F`$ 为 $`n\times m`$，按列存储；$`s`$ 为各候选的距离平方。函数成功返回不等于 Ratio Test 已通过，验收在调用方处理。

`search()` 中常见变量：`zb` 为条件浮点值，`z` 为当前试探整数，`dist` 为已用距离，`newdist` 为加入本层后的距离，`maxdist` 为上界，`step` 为由近及远的整数枚举步长，`S` 缓存条件估计中受后续整数影响的耦合项。条件浮点均值使用加号，与[第 6 章](AR-LAMBDA-Reduction)的推导一致。

### 11.3 用主算例读懂 `gauss()` 和 `perm()`

接着[二维主算例](AR-LAMBDA-Example#chapter-08)的第一次置换往下算。此时 $`L`$ 的第 2 行第 1 列是 10，$`D`$ 的对角元素为 (0.04, 1)，$`Z`$ 的两列分别是 (0, 1) 和 (1, 0)。下面的数对从上到下表示一列的两个元素。

#### 第一步 · 整数 Gauss 变换

$`L`$ 中的 10 取最近整数得到 $`\mu=10`$。把 $`L`$ 和 $`Z`$ 各自的第 1 列减去 10 倍的第 2 列。第 2 列原样保留。

| 矩阵 | 原第 1 列 | 第 2 列 | 更新后的第 1 列 |
| --- | --- | --- | --- |
| $`L`$ | (1, 10) | (0, 1) | $`(1,10)-10\times(0,1)=(1,0)`$ |
| $`Z`$ | (0, 1) | (1, 0) | $`(0,1)-10\times(1,0)=(-10,1)`$ |

$`L`$ 变成单位矩阵，$`D`$ 仍为 (0.04, 1)。RTKLIB 的最近整数规则是 `floor(x + 0.5)`。用 Python 对照源码时，要留意内置 `round()` 在半整数处取偶数。

#### 第二步 · 交换相邻参数

搜索从最后一个参数开始，此时第一层方差仍是 1。由于 $`L`$ 的非对角元素已经为 0，置换后的第一层方差 $`\delta=0.04+0^2\times 1=0.04`$，比原来的 1 小，因此执行置换。

| 量 | 置换前 | 置换后 |
| --- | --- | --- |
| $`Z`$ 的第 1 列 | (−10, 1) | (1, 0) |
| $`Z`$ 的第 2 列 | (1, 0) | (−10, 1) |
| $`D`$ 的对角元素 | (0.04, 1) | (1, 0.04) |
| 第一层搜索使用的方差 | 1 | 0.04 |

此时 $`L`$ 仍是单位矩阵。最终先搜索的参数是 $`z_2=a_2-10a_1`$。一般情况下，`perm()` 还会更新 $`L`$ 里与这两列耦合的元素，更新公式见[第 7 章](AR-LAMBDA-Reduction#chapter-07)。

### 11.4 可运行 Python 教学实验：验证 160、43、7、4

以下代码使用固定 $`C=4`$，并枚举出该范围内全部整数向量。它不是完整 RTKLIB 或 MLAMBDA，而是将固定上界的计数口径写成一个可以复现的教学实验。使用 numpy 即可运行。

```python
import numpy as np
from math import floor

C = 4.0
hat = np.array([2.1, 21.2])
Q = np.array([[1., 10.], [10., 100.04]])
T = np.array([[1, 0], [-10, 1]])  # T = Z.T


def R(a):
    v = np.asarray(a) - hat
    return float(v @ np.linalg.solve(Q, v))


def nearest_first(center):
    """Infinite integer sequence, in nondecreasing distance."""
    left = floor(center)
    right = left + 1
    while True:
        if center-left <= right-center:
            yield left
            left -= 1
        else:
            yield right
            right += 1


def sequential(h, q, to_original):
    # Here h[1] is the outer coordinate; h[0] the inner coordinate.
    n_outer = n_inner = 0
    out = []
    d = q[0, 0] - q[0, 1]**2 / q[1, 1]
    for b in nearest_first(h[1]):
        r0 = (b-h[1])**2/q[1, 1]
        n_outer += 1
        if r0 > C + 1e-9:
            break
        center = h[0] + q[0, 1]/q[1, 1]*(b-h[1])
        for a in nearest_first(center):
            r = r0 + (a-center)**2/d
            n_inner += 1
            if r > C + 1e-9:
                break
            orig = tuple(to_original(np.array([a, b])).tolist())
            out.append((orig, round(float(r), 8)))
    return n_outer, n_inner, sorted(out, key=lambda x: x[1])


lo = np.ceil(hat-np.sqrt(C*np.diag(Q))).astype(int)
hi = np.floor(hat+np.sqrt(C*np.diag(Q))).astype(int)
all_a = [(a,b) for a in range(lo[0],hi[0]+1)
         for b in range(lo[1],hi[1]+1)]
valid = sorted([(a,round(R(a),8)) for a in all_a if R(a)<=C+1e-9],
               key=lambda x:x[1])
print('Brute force:',len(all_a),valid)
P = np.array([[0,1],[1,0]])
Tinv = np.array([[1,0],[10,1]])
for name, h, q, back in [
    ('a2 first',hat,Q,lambda a:a),
    ('a1 first',P@hat,P@Q@P.T,lambda a:P@a),
    ('reduced',T@hat,T@Q@T.T,lambda z:Tinv@z)]:
    outer, inner, candidates = sequential(h,q,back)
    print(name, 'outer:',outer,'leaf:',inner,candidates)
    assert candidates == valid
```

输出应显示：暴力枚举 160 个完整向量；先 $`a_2`$ 时外层 41 次（含越界）、叶层 43 次；先 $`a_1`$ 时 5、7 次；约化后 2、4 次。三种条件搜索均返回相同的三个整数向量。也可尝试改变 $`C`$、交换搜索顺序，观察节点计数的变化。

### 11.5 LAMBDA 与 MLAMBDA 的联系

LAMBDA 的核心是整数可逆约化和逐层搜索；MLAMBDA 在此基础上提出更高效的分解与约化策略（例如 symmetric pivoting、greedy selection、lazy transformation）和搜索策略。两者在完整精确求解时均返回 ILS 最优解，不因算法名字不同而改变理论最优候选。

### 11.6 参考资料

* Teunissen, P. J. G. (1995). The least-squares ambiguity decorrelation adjustment: a method for fast GPS integer ambiguity estimation. *Journal of Geodesy*, 70, 65–82. [DOI](https://doi.org/10.1007/BF00863419)
* Teunissen, P. J. G., de Jonge, P. J., & Tiberius, C. C. J. M. (1997). Performance of the LAMBDA method for fast GPS ambiguity resolution. *Navigation*. [DOI](https://doi.org/10.1002/j.2161-4296.1997.tb02355.x)
* Chang, X.-W., Yang, X., & Zhou, T. (2005). MLAMBDA: a modified LAMBDA method for integer least-squares estimation. *Journal of Geodesy*, 79, 552–565. [作者资料及论文](https://www.cs.mcgill.ca/~chang/pub/ChaYZ05.pdf)
* [RTKLIB：lambda.c 源码](https://github.com/tomojitakasu/RTKLIB/blob/master/src/lambda.c)
* [New LAMBDA toolbox for mixed-integer models: estimation and evaluation (2024)](https://doi.org/10.1007/s10291-024-01738-z)

### 11.7 自查问题

| 问题 | 答案要点 |
| --- | --- |
| 为什么 IR 不一定是 ILS？ | 非对角协方差改变马氏距离度量 |
| IB 与 ILS 差别？ | IB 沿单一路径条件取整，ILS 全局搜索 |
| 为什么搜索 2 个或 5 个整数？ | $`m`$ 是完整向量输出数量，和每层整数数量不同 |
| $`C=4`$ 怎么得到？ | 本例人为设定；实际可用统计界限或动态上界 |
| 为什么条件距离是严格恒等式？ | 配方或 LDL 分解，非负项求和 |
| 为什么条件均值会改变？ | 利用相关性施加临时精确约束，等价于零噪声 KF 更新 |
| 为什么先 $`a_2`$？能反过来吗？ | 分解和参数排列决定；可以反过来，效率可能不同 |
| 为什么不必算 160 个组合？ | 条件区间和非负累计距离允许剪枝 |
| 40 个外层分支是不是 40 次完整检验？ | 最近整数试探至少 40 次，本例含边界共 43 次 |
| 为什么要求 $`\det Z=\pm1`$？ | 保证整个整数格一一对应 |
| 椭球面积不变为什么还能加速？ | 有效叶节点不变，但部分分支数减少 |
| 为什么不一定要变成圆形？ | 优化条件方差结构与搜索顺序更重要 |
| $`\mu=10`$ 如何算出来？ | 方差最小化的实数解取最近整数；实际用 $`L`$ 的系数 |
| 为什么 Gauss 后还要置换？ | IGT 本身不改变 $`D`$，置换能改善外层方差 |
| 如何构造完整 $`Z`$？ | $`Z`$ 从 $`I`$ 开始，累计乘入 $`G`$ 与 $`P`$；本例 $`Z=PGP`$ |
| 协方差整体放大后 Ratio 会改变吗？ | 不会；所有 $`R`$ 同比例缩放 |
| 正确固定是否总能改善位置？ | 理论协方差降低不保证每次实际误差降低 |

---

[AR 学习路线](AR) · [上篇 · 模糊度检验与位置更新](AR-Validation)
