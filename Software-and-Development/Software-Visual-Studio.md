# 2 Visual Studio 里的 IonoLib 工程

[软件与开发](Software-and-Development) · [1 VS Code 调试 IonoLib 与 AI 辅助开发](Software-VS-Code) · **2 Visual Studio 里的 IonoLib 工程** · [3 Git Extensions 分支合并与 KDiff3](Software-Git-Extensions)

<a name="dev-vs"></a>

## 章节目录

- [2.1 解决方案与三个项目](#dev-vs-1)
- [2.2 LIB 和 EXE 项目的创建](#dev-vs-2)
- [2.3 头文件、库目录和库名](#dev-vs-3)
- [2.4 静态库、导入库与 DLL](#dev-vs-4)
- [2.5 项目宏与最终输出路径](#dev-vs-5)
- [2.6 F5 启动配置](#dev-vs-6)
- [2.7 Visual Studio 分支合并](#dev-vs-7)

> 本篇沿用 IonoLib 原工程截图。离线练习可[下载 IonoLab.bundle](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Software-and-Development/practice/IonoLab.bundle)，在下载文件所在目录执行 `git clone -b master IonoLab.bundle IonoLab`，再打开 `IonoLab/IonoLib.sln`。

我在 Visual Studio 里最容易混在一起的三个问题是，编辑器能跳到函数定义，为什么编译时还说找不到头文件？头文件找到了，为什么链接时还说找不到函数？生成已经成功了，为什么按 F5 又说文件不存在？

我把同一个函数从声明一直跟到运行，就能把这些问题分开。这里沿用笔记里的 **Visual Studio 2022、原生 C++、x64**。菜单同时保留常用英文名，方便和旧截图对应。

<a name="dev-vs-1"></a>

## 2.1 解决方案与三个项目

![IonoLib 的解决方案和 Iono 下的两项项目引用](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Software-and-Development/assets/software/solution.png)

*图 2-1　原 IonoLib 的 Solution Explorer。Iono 下面展开的 References 正好是另外两个项目。*

| 项目 | 我从哪里读起 | 在工程中的作用 |
|---|---|---|
| `ConfigurationsController` | 配置项声明与解析函数 | 把配置文件里的内容交给主程序 |
| `GeneralUtilities` | 公共头文件及对应实现 | 各模块调用的公共例程 |
| `Iono` | `main`、命令行解析、逐历元处理 | 生成可启动的 EXE，并调用前两个项目 |

配套练习只保留 `Iono` 和 `GeneralUtilities`。我把配置读入放在 `main.cpp` 里，让一个 `keep` 函数就能演示库的引用。截图记录的是原工程，练习工程里的文件名和四颗卫星是我为复现问题做的简化。

```mermaid
flowchart TD
  A["filter.cpp"] --> B["编译为 filter.obj"]
  H["filter.h 中的声明"] --> B
  H --> C["编译为 main.obj"]
  D["main.cpp"] --> C
  B --> E["打包到 GeneralUtilities.lib"]
  E --> F["链接 Iono.exe"]
  C --> F
  F --> G["从 configs 启动"]
  K["配置文件"] --> G
```

例如，`filter.h` 只承诺有这个函数。

```cpp
bool keep(double elevDeg, bool healthy, double cutoffDeg);
```

编译 `main.cpp` 时，编译器凭这个声明就知道参数类型和返回类型。到了链接阶段，链接器才需要从目标文件或库中找到实现。即使 `filter.cpp` 里的函数改成了两个参数，只要头文件里还留着三个参数的声明，调用方也可能编译成功，最后缺少的是那个三参数版本的定义。

<a name="dev-vs-2"></a>

## 2.2 LIB 和 EXE 项目的创建

已有工程时，我直接打开 `IonoLib.sln`。如果从旧代码重建，下面这几步就能把关系恢复出来。

1. **新建解决方案。** 文件 → 新建 → 项目，搜索 `Blank Solution`，命名为 `IonoLib`。我把 `configs` 放在 `.sln` 同级，项目放在 `src` 下，便于使用相对路径。
2. **添加库项目。** 右键解决方案 → 添加 → 新建项目，选择 C++ `Static Library`，项目名 `GeneralUtilities`。已有源文件用「添加 → 现有项」加入该项目。原工程的 `ConfigurationsController` 同样处理。
3. **添加程序项目。** 右键解决方案再加一个 C++ `Empty Project`，取名 `Iono`。加入带 `main` 的 `main.cpp`。在「属性 → 常规 → 配置类型」核对它是 `Application (.exe)`。右键 Iono，设为启动项目。
4. **统一平台。** 在「生成 → 配置管理器」查看每个项目的 Debug 与 x64，并确认参与生成。工具栏显示 x64 时，仍有必要看下面每一行映射到了哪个项目平台。
5. **整理模板文件。** 若不沿用模板的 `pch.h`，我在各项目「C/C++ → 预编译头」选择「不使用预编译头」，再移除不需要的模板项。只把 `pch.cpp` 从项目移走却保留 `/Yu`，普通源文件可能报 C1010。

我不会把 `filter.cpp` 同时加入库和主程序来解决链接错误。每个实现由一个项目负责，其他项目通过头文件和库使用它。解决方案资源管理器里的「头文件」「源文件」是筛选器，真正的磁盘路径要看文件属性。

<a name="dev-vs-3"></a>

## 2.3 头文件、库目录和库名

### 头文件搜索路径

我在 Iono 项目属性中选 **C/C++ → 常规 → 附加包含目录**。练习工程用下面这一项。

```text
$(SolutionDir)src\GeneralUtilities;%(AdditionalIncludeDirectories)
```

`#include "filter.h"` 会用到这个搜索目录。如果写成 `#include "GeneralUtilities/filter.h"`，目录就应该上移一级到 `$(SolutionDir)src`。末尾的继承项保留上层属性表设置。只需要改 Iono 的时候，我不改整台电脑的全局包含路径。

![C C++ 常规页的附加包含目录](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Software-and-Development/assets/software/include.png)

*图 2-2　原笔记里的库项目属性。每个编译单元所需的搜索目录，配置在负责编译它的项目中。*

### 方法一　解决方案内的项目引用

右键 **Iono → 引用（References）→ 添加引用**，在项目列表勾选 `GeneralUtilities`。原工程还要选 `ConfigurationsController`。展开 Iono 下的引用，结果应与图 2-1 对得上。

有了项目引用，MSBuild 能确定上游库的生成顺序。原生项目中，我还会确认引用的 `Link Library Dependencies` 启用，让对应库参与链接。项目引用不保证所有自定义头文件目录都会自动传给下游，因此上一小节仍要核对。单独指定「项目依赖项」可以控制生成先后，但还要确认最终链接命令是否包含库。

### 方法二　引用现成的第三方库

如果对方只给我 `include`、`lib` 和 `bin`，就没有可勾选的库工程。假设库叫 `VendorObs`，我按下面的对应关系填写。

| Iono 的属性页 | 一种目录约定下的填写示例 | 实际解决的问题 |
|---|---|---|
| C/C++ → 常规 → 附加包含目录 | `$(SolutionDir)vendor\include` | 编译时在哪里找 `VendorObs.h` |
| 链接器 → 常规 → 附加库目录 | `$(SolutionDir)vendor\lib\$(Platform)\$(Configuration)` | 链接时到哪些目录搜索 |
| 链接器 → 输入 → 附加依赖项 | `VendorObs.lib;%(AdditionalDependencies)` | 链接时究竟打开哪个文件 |
| 使用导入库时的部署位置 | 例如把匹配的 `VendorObs.dll` 放在 `$(TargetDir)` | 启动时能否加载实际实现 |

![链接器常规页中的附加库目录](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Software-and-Development/assets/software/lib-dir.png)

*图 2-3　Additional Library Directories 填目录。这里还看得到 Link Library Dependencies。*

![链接器输入页中的附加依赖项](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Software-and-Development/assets/software/lib-input.png)

*图 2-4　Additional Dependencies 填文件名。原截图显示已有的继承值，我在它的基础上追加库名。*

手动填库路径和库名也可以自动化生成。若库有源码项目，我用项目引用管理依赖；若只有预编译文件，我就按它的实际目录和命名约定填。库目录里没有 `Debug` 子目录时，直接套用上表会导致搜索路径不存在。

<a name="dev-vs-4"></a>

## 2.4 静态库、导入库与 DLL

| 文件 | 内容 | 何时用到 | 复制程序到另一台电脑 |
|---|---|---|---|
| 静态 `.lib` | 打包的目标代码 | 链接器取出需要的部分并链接进程序 | 这一份静态库通常不用随程序分发，但其他动态依赖可能仍在 |
| 导入 `.lib` | 给链接器识别 DLL 导出符号的导入信息 | 隐式链接 DLL 时使用 | 一般分发相应 DLL，无需分发导入库 |
| `.dll` | 运行时加载的实现 | 启动时或运行中 | 检查位数、依赖链和接口版本 |
| `.pdb` | 调试符号和源码定位信息 | 下断点、查看调用栈 | 排错时需要与二进制匹配的版本 |

我在开发者终端中运行 `dumpbin /dependents .\x64\Debug\Iono.exe` 看直接依赖的 DLL。显式调用 `LoadLibrary` 加载的插件还要沿代码去找。单凭输出文件叫 `.lib`，无法判定一个程序能否单独拷走运行。

<a name="dev-vs-5"></a>

## 2.5 项目宏与最终输出路径

![输出目录和宏展开](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Software-and-Development/assets/software/outdir.png)

*图 2-5　原工程把平台与配置名拼到解决方案根目录。展开后的路径是当时电脑上的路径。*

![最终的 Iono 可执行文件路径](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Software-and-Development/assets/software/target.png)

*图 2-6　链接器的输出文件由目录、目标名和扩展名拼成。*

我把 `$(SolutionDir)` 假设为 `D:\work\IonoLab\`，平台设成 x64，配置设成 Debug。这几个量就都能算出来。

| 项目宏 | 取值或表达式 | 此时对应的位置 |
|---|---|---|
| `$(ProjectDir)` | 当前项目文件所在目录 | Iono 的目录是 `D:\work\IonoLab\src\Iono\` |
| `$(OutDir)` | `$(SolutionDir)$(Platform)\$(Configuration)\` | `D:\work\IonoLab\x64\Debug\` |
| `$(IntDir)` | `$(SolutionDir)build\$(ProjectName)\$(Platform)\$(Configuration)\` | 不同项目分开存放中间文件 |
| `$(TargetPath)` | `$(OutDir)$(TargetName)$(TargetExt)` | Iono 项目得到 `D:\work\IonoLab\x64\Debug\Iono.exe` |

我以前也在静态库属性里看到过 `$(TargetPath)`。它展开后是 `ConfigurationsController.lib`，这就解释了为什么需要把 Iono 设为启动项目。

### 运行库等构建属性

![代码生成的运行库设置](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Software-and-Development/assets/software/runtime.png)

*图 2-7　原库工程在 Release、x64 下采用 /MD。切换配置后，这一页的值可以跟着变。*

| 属性 | 我在项目里怎么检查 |
|---|---|
| 工具集、Windows SDK、C++ 标准 | 练习用 VS 2022 的 v143、Windows 10/11 SDK 与 C++17。旧项目先记录原有工具集和标准，再决定要不要升级 |
| C/C++ → 代码生成 → 运行库 | `/MDd` 与 `/MD` 分别是调试、发布的动态 CRT，`/MTd` 与 `/MT` 对应静态 CRT。参与同一次链接的对象按兼容方式编译。静态算法库一样可以用 `/MD` |
| C/C++ → 预处理器 | 比较宏定义和条件编译。Release 下若 `NDEBUG` 生效，写在 `assert(...)` 里的读文件动作可能一并消失 |
| C/C++ → 优化、调试信息格式 | 查变量时我用 Debug、`/Od` 和调试信息。Release 下变量可能被优化掉，也可能出现语句跳行 |
| 链接器 → 系统、调试 | 控制台项目通常配 `/SUBSYSTEM:CONSOLE` 和 `main`。需要源码调试时检查 `/DEBUG` 与匹配的 PDB |

<a name="dev-vs-6"></a>

## 2.6 F5 启动配置

1. 右键 Iono → 属性 → 调试。命令为 `$(TargetPath)`，命令参数为 `-input:cfg config_HLF_20241011.txt`，工作目录为 `$(SolutionDir)configs`。带空格的文件名在这里用双引号作为一个参数传入。
2. 按 `Ctrl+Shift+B`，在「输出 → 生成」定位第一条实质性错误。失败时若弹出是否运行上次成功生成的版本，我选否，避免用旧 EXE 验证新代码。
3. 在 `main` 按 F9，F5 启动。依次看 `argc`、`argv[2]`、`cutoffDeg`。用 F11 进入 `keep`，从调用堆栈返回调用者，确认库确实参与了当前计算。
4. 断点空心时，调试过程中打开「调试 → 窗口 → 模块」，看实际加载的 EXE 路径以及符号状态。静态库中的实现已经链接进 EXE，一般不会单独显示成一个已加载模块。

| 现象 | 我先查哪一处 | 验证 |
|---|---|---|
| C1083，无法打开包含文件 | 当前报错的项目、`#include` 与附加包含目录 | 查看实际编译命令的 `/I` |
| C1010，寻找预编译头时到达文件末尾 | 模板残留 `/Yu` | 统一使用正确的 PCH，或在该项目/文件禁用 |
| LNK1104，无法打开某个 lib | 文件名、库生成结果、库目录 | 查看磁盘文件与链接命令的 `/LIBPATH` |
| LNK2019 / LNK2001，无法解析外部符号 | 项目引用、源文件是否参与生成、命名空间及签名 | 比较错误中的函数类型和实际定义 |
| LNK2038 或 LNK1112 | 运行库、迭代器调试级别，或 x86/x64 混用 | 对照各项目和第三方库的编译配置 |
| 程序启动前报缺 DLL | DLL 路径、位数与间接依赖 | 从目标目录单独启动，检查依赖链 |
| 已进 main，但打不开配置 | 工作目录与参数 | 练习中传参错返回 2，读不到数值返回 3 |

<a name="dev-vs-7"></a>

## 2.7 Visual Studio 分支合并

我打开 **Git → 管理分支（Manage Branches）**，在 Git Repository 窗口找到 `origin/version-A`。从它新建并切换到 `integration/hlf`。如果已经在第一章创建了该分支，就直接切换。合并已做完时无需重复。

1. 确认当前分支为 `integration/hlf`。在来源 `origin/version-B` 上右键，选择 **Merge … into …**，确认目标名字出现在 into 后面。若当前版本不显示远端合并入口，集成终端运行 `git merge origin/version-B`，回到 Git Changes。
2. 在 Git Changes 的冲突列表中打开 `filter.cpp`，进入合并编辑器。我先读 Current 中的 `cutoffDeg`，再读 Incoming 中的 `healthy`。在 Result 编辑为 `return healthy && elevDeg >= cutoffDeg;`。
3. 选择 **Accept Merge**，查看剩余冲突。若冲突在 `.vcxproj`，我还会展开 Solution Explorer 看新源文件、引用和属性是否都在。只合并 `.vcxproj.filters` 可能只改变显示分组。
4. 保存后对 Debug、x64 重新生成。用 15° 与 10° 分别运行，第一组得到 E03、E04，第二组得到 G01、E03、E04。把临时调试参数还原，再在 Git Changes 检查暂存内容并提交合并。

若这次还改了公共头文件，我会再生成一次 Release。调试通过只说明其中一套配置可用。合回主分支和推送的过程放在下一章。

## 相关资料

[Microsoft 的静态库与项目引用示例](https://learn.microsoft.com/en-us/cpp/build/walkthrough-creating-and-using-a-static-library-cpp?view=msvc-170) · [调试属性](https://learn.microsoft.com/en-us/cpp/build/reference/debugging-prop-pages?view=msvc-170) · [运行库选择](https://learn.microsoft.com/en-us/cpp/build/reference/md-mt-ld-use-run-time-library?view=msvc-170) · [管理 Git 分支](https://learn.microsoft.com/en-us/visualstudio/version-control/git-manage-repository?view=vs-2022) · [Visual Studio 冲突处理](https://learn.microsoft.com/en-us/visualstudio/version-control/git-resolve-conflicts?view=vs-2022)


---

[返回软件与开发](Software-and-Development) · [上一篇 1 VS Code 调试 IonoLib 与 AI 辅助开发](Software-VS-Code) · [下一篇 3 Git Extensions 分支合并与 KDiff3](Software-Git-Extensions)
